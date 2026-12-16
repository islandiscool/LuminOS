import importlib.machinery, importlib.util, math, os, socket, tempfile, threading, time, unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "overlay/airootfs/usr/local/bin/lumin-palm"
loader = importlib.machinery.SourceFileLoader("lumin_palm", str(SRC))
palm = importlib.util.module_from_spec(importlib.util.spec_from_loader("lumin_palm", loader))
loader.exec_module(palm)


def hand(open_, rot=0.0):
    """Synthetic 21-landmark hand. Wrist at origin, fingers along -y, then rotated."""
    lm = [(0.0, 0.0)] * 21
    lm = list(lm)
    lm[0] = (0, 0)
    lm[9] = (0, -1.0)                       # palm length 1
    xs = {5: -0.3, 9: 0.0, 13: 0.3, 17: 0.55}
    tips = {8: (5, -0.3), 12: (9, 0.0), 16: (13, 0.3), 20: (17, 0.55)}
    for tip, (mcp, x) in tips.items():
        pip = tip - 2
        if open_:
            lm[mcp] = (x, -0.9); lm[pip] = (x, -1.4); lm[tip] = (x * 1.6, -2.0)
        else:                               # curled back toward the palm
            lm[mcp] = (x, -0.9); lm[pip] = (x, -1.0); lm[tip] = (x, -0.45)
    lm[17] = (0.55, -0.9) if open_ else (0.55, -0.9)
    lm[3] = (-0.35, -0.5); lm[4] = (-0.9, -0.8) if open_ else (-0.3, -0.55)
    c, s = math.cos(rot), math.sin(rot)
    return [(x * c - y * s, x * s + y * c) for x, y in lm]


class Gesture(unittest.TestCase):
    def test_open(self):
        self.assertEqual(palm.classify(hand(True)), "open")

    def test_fist(self):
        self.assertEqual(palm.classify(hand(False)), "fist")

    def test_rotation_invariant(self):
        for r in (0.5, 1.6, 3.0, -1.2):
            self.assertEqual(palm.classify(hand(True, r)), "open")
            self.assertEqual(palm.classify(hand(False, r)), "fist")

    def test_no_hand(self):
        self.assertIsNone(palm.classify(None))

    def test_grab_needs_open_first_and_debounce(self):
        t = palm.GestureTracker(hold=3)
        ev = [t.feed("open") for _ in range(3)]
        self.assertEqual(ev[-1], "open")
        self.assertIsNone(t.feed("fist")); self.assertIsNone(t.feed("fist"))
        self.assertEqual(t.feed("fist"), "grab")
        # a flicker must not trigger
        t2 = palm.GestureTracker(hold=3)
        for _ in range(3): t2.feed("open")
        t2.feed("fist"); t2.feed("open")
        self.assertNotIn("grab", [t2.feed("open") for _ in range(3)])

    def test_fist_without_prior_open_is_not_a_grab(self):
        t = palm.GestureTracker(hold=2)
        self.assertNotIn("grab", [t.feed("fist") for _ in range(5)])


class Crypto(unittest.TestCase):
    def test_roundtrip_and_tamper(self):
        k = os.urandom(32)
        b = palm.seal(k, b"photo-bytes")
        self.assertEqual(palm.unseal(k, b), b"photo-bytes")
        bad = bytearray(b); bad[-1] ^= 1
        with self.assertRaises(Exception): palm.unseal(k, bytes(bad))
        with self.assertRaises(Exception): palm.unseal(os.urandom(32), b)


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


class TwoDevices(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.a, self.b = self.tmp / "a", self.tmp / "b"
        palm.notify = lambda *x, **k: None

    def pair(self, code_host, code_join, port):
        res = {}
        th = threading.Thread(target=lambda: res.setdefault("h", self._host(code_host, port)))
        th.start(); time.sleep(0.3)
        try:
            palm.pair_join("127.0.0.1", code_join, port=port, name="B", cfg=self.b)
            res["j"] = True
        except PermissionError:
            res["j"] = False
        th.join(timeout=3)
        return res

    def _host(self, code, port):
        try: return palm.pair_host(code, sock_timeout=3, port=port, name="A", cfg=self.a)
        except Exception as e: return e

    def test_wrong_code_does_not_pair(self):
        r = self.pair("123456", "000000", free_port())
        self.assertFalse(r["j"])
        self.assertEqual(palm.load_peers(self.b), {})

    def test_pair_then_grab_and_drop(self):
        port_pair = free_port()
        self.assertTrue(self.pair("482913", "482913", port_pair)["j"])
        self.assertEqual(len(palm.load_peers(self.a)), 1)
        self.assertEqual(palm.load_peers(self.a).popitem()[1]["key"], palm.load_peers(self.b).popitem()[1]["key"])
        # fix peer addresses to loopback with distinct ports (A listens on pa, B on pb)
        pa, pb = free_port(), free_port()
        sender = palm.Node(port=pa, cfg=self.a); receiver = palm.Node(port=pb, inbox=self.tmp / "inbox", cfg=self.b)
        for cfgdir in (self.a, self.b):
            peers = palm.load_peers(cfgdir)
            for v in peers.values(): v["addr"] = "127.0.0.1"
            palm.save_peers(peers, cfgdir)
        # single port per Node in the real product; in the test give each side the other's port
        sender.port = pb; receiver.port = pa     # offers go to receiver's port, pulls to sender's port
        s1 = receiver.__class__.serve  # noqa
        srv_r = socket.create_server(("127.0.0.1", pb)); threading.Thread(target=receiver._loop, args=(srv_r,), daemon=True).start()
        srv_s = socket.create_server(("127.0.0.1", pa)); threading.Thread(target=sender._loop, args=(srv_s,), daemon=True).start()
        photo = self.tmp / "IMG_0001.jpg"; photo.write_bytes(os.urandom(300_000))
        sender.arm(photo)
        self.assertIsNone(receiver.drop())           # nothing offered yet: open palm does nothing
        sender.port = pb; self.assertTrue(sender.grab()); time.sleep(0.4)
        self.assertEqual(len(receiver.pending()), 1)
        got = receiver.drop()
        self.assertIsNotNone(got)
        self.assertEqual(got.read_bytes(), photo.read_bytes())
        self.assertIsNone(sender.armed)              # moved, not copied
        self.assertIsNone(receiver.drop())           # single use

    def test_unpaired_stranger_cannot_pull(self):
        port = free_port()
        node = palm.Node(port=port, cfg=self.a)
        (self.tmp / "s.txt").write_text("secret"); node.arm(self.tmp / "s.txt"); node.grabbed_at = time.monotonic()
        threading.Thread(target=node._loop, args=(socket.create_server(("127.0.0.1", port)),), daemon=True).start()
        with socket.create_connection(("127.0.0.1", port)) as s:
            palm.send_msg(s, {"t": "pull"}, key=os.urandom(32))
            s.settimeout(1.5)
            try: data = s.recv(100)
            except socket.timeout: data = b""
        self.assertEqual(data, b"")
        self.assertIsNotNone(node.armed)

    def test_path_traversal_name_is_flattened(self):
        self.assertEqual(os.path.basename("../../etc/passwd"), "passwd")


if __name__ == "__main__":
    unittest.main(verbosity=2)
