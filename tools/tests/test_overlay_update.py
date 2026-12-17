import importlib.machinery, importlib.util, io, os, tarfile, tempfile, unittest, hashlib
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "overlay/airootfs/usr/local/bin/luminos-overlay-update"
tmp = tempfile.mkdtemp(); os.environ["LUMINOS_ROOT"] = tmp
ld = importlib.machinery.SourceFileLoader("ou", str(SRC))
ou = importlib.util.module_from_spec(importlib.util.spec_from_loader("ou", ld)); ld.exec_module(ou)


def make_tar(files, path):
    with tarfile.open(path, "w:gz") as tf:
        for name, data, mode in files:
            ti = tarfile.TarInfo(name); ti.size = len(data); ti.mode = mode
            tf.addfile(ti, io.BytesIO(data))
        return tf


class T(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp()); ou.ROOT = self.root
        self.tar = self.root / "o.tgz"

    def test_installs_allowed_files_with_modes(self):
        make_tar([("usr/local/bin/lumin-x", b"#!/bin/sh\n", 0o755), ("usr/share/luminos/a.txt", b"hi", 0o644),
                  ("etc/luminos/overlay-version", b"7\n", 0o644)], self.tar)
        w, s = ou.apply(self.tar)
        self.assertEqual((w, s), (3, 0))
        self.assertTrue(os.access(self.root / "usr/local/bin/lumin-x", os.X_OK))
        self.assertEqual((self.root / "usr/share/luminos/a.txt").read_text(), "hi")

    def test_blocks_dangerous_paths(self):
        bad = [("etc/shadow", b"x", 0o600), ("etc/passwd", b"x", 0o644), ("etc/fstab", b"x", 0o644),
               ("etc/pam.d/sddm", b"x", 0o644), ("etc/default/grub", b"x", 0o644), ("etc/hosts", b"x", 0o644),
               ("etc/sudoers.d/liveuser", b"x", 0o440), ("etc/sddm.conf.d/luminos.conf", b"[Autologin]", 0o644),
               ("usr/bin/sudo", b"x", 0o755), ("../evil", b"x", 0o644), ("usr/local/bin/../../../../evil", b"x", 0o644),
               ("/abs/evil", b"x", 0o644), ("etc/luminos/security.conf", b"usb=allow", 0o644),
               ("etc/systemd/system/getty@tty1.service.d/autologin.conf", b"x", 0o644),
               ("etc/systemd/system/multi-user.target.wants/luminos-live-setup.service", b"x", 0o644)]
        make_tar(bad + [("usr/share/luminos/ok", b"1", 0o644)], self.tar)
        w, s = ou.apply(self.tar)
        self.assertEqual(w, 1); self.assertEqual(s, len(bad))
        self.assertFalse((self.root / "etc/shadow").exists())

    def test_shadow_in_asset_name_is_fine(self):
        make_tar([("usr/share/luminos/ui/shadow.css", b"a{}", 0o644)], self.tar)
        self.assertEqual(ou.apply(self.tar), (1, 0))

    def test_symlink_and_special_files(self):
        with tarfile.open(self.tar, "w:gz") as tf:
            ok = tarfile.TarInfo("etc/systemd/system/multi-user.target.wants/luminos-wifi-doctor.service")
            ok.type = tarfile.SYMTYPE; ok.linkname = "/etc/systemd/system/luminos-wifi-doctor.service"; tf.addfile(ok)
            evil = tarfile.TarInfo("usr/share/luminos/link"); evil.type = tarfile.SYMTYPE; evil.linkname = "/etc/shadow"; tf.addfile(evil)
            dev = tarfile.TarInfo("usr/share/luminos/dev"); dev.type = tarfile.CHRTYPE; tf.addfile(dev)
        w, s = ou.apply(self.tar)
        self.assertEqual((w, s), (1, 2))

    def test_checksum_mismatch_rejected(self):
        make_tar([("usr/share/luminos/a", b"1", 0o644)], self.tar)
        with self.assertRaises(ValueError): ou.verify(self.tar, "0" * 64, None)
        good = hashlib.sha256(self.tar.read_bytes()).hexdigest()
        self.assertEqual(ou.verify(self.tar, good, None), good)

    def test_signature_required_when_key_installed(self):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives import serialization as ser
        k = Ed25519PrivateKey.generate()
        (self.root / "usr/share/luminos").mkdir(parents=True)
        (self.root / "usr/share/luminos/update-pubkey.pem").write_bytes(
            k.public_key().public_bytes(ser.Encoding.PEM, ser.PublicFormat.SubjectPublicKeyInfo))
        make_tar([("usr/share/luminos/a", b"1", 0o644)], self.tar)
        with self.assertRaises(ValueError): ou.verify(self.tar, None, None)          # unsigned refused
        with self.assertRaises(Exception): ou.verify(self.tar, None, k.sign(b"other"))   # wrong signature refused
        ou.verify(self.tar, None, k.sign(self.tar.read_bytes()))                      # right one accepted

    def test_migrations_run_in_range_only(self):
        d = self.root / "usr/share/luminos/migrations"; d.mkdir(parents=True)
        for n in ("001-a.sh", "003-b.sh", "005-c.sh"): (d / n).write_text("true")
        self.assertEqual([f.name for f in ou.migrations(1, 5)], ["003-b.sh", "005-c.sh"])
        self.assertEqual(ou.migrations(5, 5), [])

    def test_version_default_zero(self):
        self.assertEqual(ou.installed_version(), 0)
        (self.root / "etc/luminos").mkdir(parents=True); (self.root / "etc/luminos/overlay-version").write_text("12\n")
        self.assertEqual(ou.installed_version(), 12)

    def test_preview_and_auto_policy(self):
        import json
        ou.BASE = "file://" + str(self.root); ou.STATE = self.root / "state"
        (self.root / "etc/luminos").mkdir(parents=True); (self.root / "etc/luminos/overlay-version").write_text("3\n")
        (self.root / "overlay-manifest.json").write_text(json.dumps({"version": 5, "notes": ["Battery %", "Fix"], "size_mb": 1.2}))
        buf = io.StringIO()
        import contextlib
        with contextlib.redirect_stdout(buf):
            rc = ou.main(["--preview"])
        pv = json.loads(buf.getvalue())
        self.assertEqual((rc, pv["installed"], pv["latest"], pv["available"], pv["notes"][0]), (0, 3, 5, True, "Battery %"))
        self.assertFalse(pv["signed_updates"])
        self.assertTrue((self.root / "state/update-available.json").exists())
        # unsigned system + --auto: must NOT install anything, only notify
        os.environ["PATH"] = "/nonexistent"
        self.assertEqual(ou.main(["--auto"]), 0)
        self.assertEqual((self.root / "etc/luminos/overlay-version").read_text().strip(), "3")


if __name__ == "__main__":
    unittest.main(verbosity=2)
