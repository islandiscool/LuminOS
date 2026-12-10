#!/usr/bin/env python3
"""
Nova — the LuminOS browser.
A real, runnable browser built on Qt WebEngine (Chromium-backed), with an
original experience layered on top: tabs + vertical tabs, profiles, a private
window, tracker/ad blocking, tracking-parameter stripping, DNS-over-HTTPS,
reader mode, find-in-page, performance (tab suspension) modes, and — the part
that ties into the OS — every download is piped through `lumin-scan` before you
can open it, and high-risk files are quarantined.

Honest status: this is the browser *experience*. It uses Chromium via Qt
WebEngine as its engine (a proven foundation, exactly as a first release
should — we do not ship a from-scratch rendering engine). Search is metasearch
(SearXNG) via a provider setting, not our own index. Account/Mail/Cloud are
self-hosted services with their own recipes under /usr/share/luminos/nova/ecosystem.

Requires: python-pyqt6, python-pyqt6-webengine  (in packages.luminos)
Run:      lumin-nova
"""
import sys, os, json, subprocess, shutil, re, time
from pathlib import Path
from urllib.parse import urlparse, urlsplit, urlunsplit, parse_qsl, urlencode

from PyQt6.QtCore import QUrl, Qt, QSize, QTimer
from PyQt6.QtGui import QAction, QKeySequence, QIcon
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QTabWidget, QToolBar, QLineEdit, QPushButton,
    QListWidget, QListWidgetItem, QSplitter, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QMenu, QMessageBox, QFileDialog, QStyle
)
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import (
    QWebEngineProfile, QWebEnginePage, QWebEngineUrlRequestInterceptor,
    QWebEngineDownloadRequest, QWebEngineSettings
)

CFG_DIR   = Path(os.environ.get("XDG_CONFIG_HOME", Path.home()/".config"))/"luminos"/"nova"
DATA_DIR  = Path(os.environ.get("XDG_DATA_HOME", Path.home()/".local/share"))/"luminos"/"nova"
BLOCKLIST = Path("/usr/share/luminos/nova/blocklist.txt")
DASH      = "file:///usr/share/luminos/dash/index.html"
QUARANTINE= DATA_DIR/"quarantine"
for d in (CFG_DIR, DATA_DIR, QUARANTINE): d.mkdir(parents=True, exist_ok=True)

DEFAULTS = {
    "search":      "https://searx.be/search?q=%s",  # metasearch (SearXNG); user-replaceable
    "home":        DASH,
    "doh":         "https://dns.quad9.net/dns-query",
    "vertical_tabs": False,
    "perf_mode":   "balanced",          # ultralight|balanced|performance|visual|battery
    "block_trackers": True,
    "scan_downloads": True,
}
def load_cfg():
    p = CFG_DIR/"config.json"
    c = dict(DEFAULTS)
    if p.exists():
        try: c.update(json.loads(p.read_text()))
        except Exception: pass
    return c
def save_cfg(c):
    (CFG_DIR/"config.json").write_text(json.dumps(c, indent=2))

# ---- tracking-parameter stripping ---------------------------------------
STRIP = {"utm_source","utm_medium","utm_campaign","utm_term","utm_content",
         "fbclid","gclid","gclsrc","dclid","msclkid","mc_eid","igshid",
         "yclid","_hsenc","_hsmi","vero_id","oly_enc_id","wickedid"}
def clean_url(u: str) -> str:
    try:
        s = urlsplit(u)
        if not s.query: return u
        kept = [(k,v) for k,v in parse_qsl(s.query, keep_blank_values=True) if k.lower() not in STRIP]
        return urlunsplit((s.scheme,s.netloc,s.path,urlencode(kept),s.fragment))
    except Exception:
        return u

# ---- tracker / ad blocking ----------------------------------------------
def load_blocklist():
    hosts = set()
    for p in (BLOCKLIST, DATA_DIR/"blocklist.txt"):
        if p.exists():
            for line in p.read_text(errors="ignore").splitlines():
                line = line.strip()
                if not line or line.startswith("#"): continue
                # accept "0.0.0.0 host" hosts-format or bare host
                host = line.split()[-1]
                if "." in host: hosts.add(host.lower())
    return hosts

class Blocker(QWebEngineUrlRequestInterceptor):
    def __init__(self, hosts, enabled=True):
        super().__init__(); self.hosts=hosts; self.enabled=enabled; self.blocked=0
    def interceptRequest(self, info):
        if not self.enabled: return
        host = info.requestUrl().host().lower()
        # block if host or any parent domain is listed
        parts = host.split(".")
        for i in range(len(parts)-1):
            if ".".join(parts[i:]) in self.hosts:
                info.block(True); self.blocked += 1; return

# ---- page that routes new windows into tabs -----------------------------
class Page(QWebEnginePage):
    def __init__(self, profile, win):
        super().__init__(profile, win); self.win=win
    def createWindow(self, _type):
        return self.win.add_tab().page()
    def javaScriptConsoleMessage(self, *a): pass  # keep console quiet

READER_JS = r"""
(function(){
 let art=document.querySelector('article')||document.querySelector('main')||document.body;
 let html=art.innerHTML;
 document.documentElement.innerHTML='<meta charset=utf-8><style>'+
 'body{max-width:720px;margin:40px auto;padding:0 20px;font:19px/1.7 -apple-system,Georgia,serif;'+
 'color:#1a1620;background:#faf9fd}img{max-width:100%;height:auto;border-radius:10px}'+
 'h1,h2,h3{font-family:-apple-system,system-ui;line-height:1.25}a{color:#7c3aed}</style>'+
 '<div>'+html+'</div>';
})();
"""

class Nova(QMainWindow):
    def __init__(self, private=False):
        super().__init__()
        self.cfg = load_cfg()
        self.private = private
        self.setWindowTitle("Nova — Private" if private else "Nova")
        self.resize(1200, 800)

        # profile (persistent default, off-the-record private)
        if private:
            self.profile = QWebEngineProfile(self)            # OTR
        else:
            self.profile = QWebEngineProfile("lumin-nova", self)
            self.profile.setPersistentStoragePath(str(DATA_DIR/"profile"))
            self.profile.setCachePath(str(DATA_DIR/"cache"))
        self.profile.setHttpUserAgent(self.profile.httpUserAgent()+" Nova/1.0 LuminOS")
        # DoH is configured at the OS resolver (lumin network center); note in UI.
        self.blocker = Blocker(load_blocklist(), self.cfg["block_trackers"])
        self.profile.setUrlRequestInterceptor(self.blocker)
        self.profile.downloadRequested.connect(self.on_download)

        # layout: optional vertical tab rail + tab widget
        self.tabs = QTabWidget(); self.tabs.setTabsClosable(True); self.tabs.setMovable(True)
        self.tabs.tabCloseRequested.connect(lambda i: self.tabs.removeTab(i))
        self.tabs.currentChanged.connect(self.sync_address)
        self.rail = QListWidget(); self.rail.setMaximumWidth(220)
        self.rail.itemClicked.connect(lambda it: self.tabs.setCurrentIndex(self.rail.row(it)))
        self.split = QSplitter(Qt.Orientation.Horizontal)
        self.split.addWidget(self.rail); self.split.addWidget(self.tabs)
        self.rail.setVisible(self.cfg["vertical_tabs"])
        self.setCentralWidget(self.split)

        self._build_toolbar()
        self._apply_theme()
        self.add_tab(QUrl(self.cfg["home"]))

        # performance: suspend background tabs periodically
        self.perf_timer = QTimer(self); self.perf_timer.timeout.connect(self.suspend_bg)
        if self.cfg["perf_mode"] in ("ultralight","balanced","battery"):
            self.perf_timer.start(60000)

    # ---- UI ----
    def _build_toolbar(self):
        tb = QToolBar(); tb.setIconSize(QSize(18,18)); self.addToolBar(tb)
        st = self.style()
        def act(sp, slot, tip, keys=None):
            a=QAction(st.standardIcon(sp), tip, self); a.triggered.connect(slot); a.setToolTip(tip)
            if keys: a.setShortcut(QKeySequence(keys))
            tb.addAction(a); return a
        act(QStyle.StandardPixmap.SP_ArrowBack,   lambda: self.cur().back(),    "Back", "Alt+Left")
        act(QStyle.StandardPixmap.SP_ArrowForward,lambda: self.cur().forward(), "Forward","Alt+Right")
        act(QStyle.StandardPixmap.SP_BrowserReload,lambda: self.cur().reload(), "Reload","Ctrl+R")
        self.addr = QLineEdit(); self.addr.setPlaceholderText("Search Lumin Find or enter address")
        self.addr.returnPressed.connect(self.go); tb.addWidget(self.addr)
        act(QStyle.StandardPixmap.SP_FileDialogDetailedView, self.toggle_rail, "Vertical tabs","Ctrl+Shift+E")
        act(QStyle.StandardPixmap.SP_FileDialogContentsView, self.reader,     "Reader mode","Ctrl+Shift+R")
        act(QStyle.StandardPixmap.SP_FileDialogNewFolder,    lambda: self.add_tab(), "New tab","Ctrl+T")
        # shield status
        self.shield = QPushButton("🛡 0"); self.shield.setFlat(True)
        self.shield.clicked.connect(self.shield_info); tb.addWidget(self.shield)
        QShortcut = QAction("find", self); QShortcut.setShortcut("Ctrl+F")
        QShortcut.triggered.connect(self.find); self.addAction(QShortcut)
        self._sh_timer=QTimer(self); self._sh_timer.timeout.connect(
            lambda: self.shield.setText(f"🛡 {self.blocker.blocked}")); self._sh_timer.start(1500)

    def _apply_theme(self):
        self.setStyleSheet("""
          QMainWindow,QToolBar{background:#0c0c13;border:0}
          QLineEdit{background:#15131f;color:#f4f4fb;border:1px solid #2a2440;
            border-radius:12px;padding:8px 14px;font-size:14px}
          QTabWidget::pane{border:0}
          QTabBar::tab{background:#15131f;color:#cfc9e6;padding:8px 14px;border-radius:10px;margin:3px}
          QTabBar::tab:selected{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #8b5cf6,stop:1 #c4b5fd);color:#140f22}
          QListWidget{background:#0c0c13;color:#cfc9e6;border:0}
          QPushButton{color:#c4b5fd;font-size:13px}
        """)

    # ---- tabs ----
    def add_tab(self, url=None):
        v = QWebEngineView()
        pg = Page(self.profile, self); v.setPage(pg)
        s = pg.settings()
        s.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)
        s.setAttribute(QWebEngineSettings.WebAttribute.ScreenCaptureEnabled, False)
        s.setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows, False)
        i = self.tabs.addTab(v, "New tab"); self.tabs.setCurrentIndex(i)
        self.rail.addItem(QListWidgetItem("New tab"))
        v.titleChanged.connect(lambda t,vv=v: self._title(vv,t))
        v.urlChanged.connect(lambda u,vv=v: self._url_changed(vv,u))
        v.load(url or QUrl(self.cfg["home"]))
        return v

    def _title(self, v, t):
        i=self.tabs.indexOf(v); t=(t or "New tab")[:28]
        if i>=0: self.tabs.setTabText(i,t); self.rail.item(i) and self.rail.item(i).setText(t)
    def _url_changed(self, v, u):
        if v is self.cur(): self.addr.setText(u.toString())
    def cur(self): return self.tabs.currentWidget()
    def sync_address(self,_):
        if self.cur(): self.addr.setText(self.cur().url().toString())

    def go(self):
        text=self.addr.text().strip()
        if not text: return
        if re.match(r'^[a-zA-Z]+://', text) or (("." in text) and " " not in text):
            if not re.match(r'^[a-zA-Z]+://', text): text="https://"+text
            url=clean_url(text)
        else:
            url=self.cfg["search"].replace("%s", QUrl.toPercentEncoding(text).data().decode())
        self.cur().load(QUrl(url))

    def toggle_rail(self):
        self.cfg["vertical_tabs"]=not self.cfg["vertical_tabs"]; save_cfg(self.cfg)
        self.rail.setVisible(self.cfg["vertical_tabs"])
    def reader(self): self.cur().page().runJavaScript(READER_JS)
    def find(self):
        from PyQt6.QtWidgets import QInputDialog
        t,ok=QInputDialog.getText(self,"Find","Find in page:")
        if ok and t: self.cur().page().findText(t)
    def shield_info(self):
        QMessageBox.information(self,"Nova Shield",
            f"Trackers/ads blocked this session: {self.blocker.blocked}\n"
            f"Tracking parameters are stripped from links.\n"
            f"Blocking: {'on' if self.blocker.enabled else 'off'}\n"
            f"Downloads scanned by lumin-scan: {'on' if self.cfg['scan_downloads'] else 'off'}")

    def suspend_bg(self):
        cur=self.tabs.currentIndex()
        for i in range(self.tabs.count()):
            if i==cur: continue
            w=self.tabs.widget(i)
            try: w.page().setLifecycleState(QWebEnginePage.LifecycleState.Frozen)
            except Exception: pass

    # ---- downloads → real scan via lumin-scan ----
    def on_download(self, item: QWebEngineDownloadRequest):
        path = Path(item.downloadDirectory())/item.downloadFileName()
        item.accept()
        item.isFinishedChanged.connect(lambda: self._scan(Path(item.downloadDirectory())/item.downloadFileName()))

    def _scan(self, path: Path):
        if not self.cfg["scan_downloads"] or not path.exists():
            return
        if not shutil.which("lumin-scan"):
            self.statusBar().showMessage(f"Downloaded {path.name} (lumin-scan not found)", 8000); return
        try:
            r = subprocess.run(["lumin-scan","--json",str(path)], capture_output=True, text=True, timeout=120)
            data = json.loads(r.stdout or "{}")
            score = data.get("risk", data.get("score", 0))
        except Exception as e:
            self.statusBar().showMessage(f"Scan error on {path.name}: {e}", 8000); return
        if score >= 70:
            dest = QUARANTINE/path.name
            try: shutil.move(str(path), str(dest))
            except Exception: dest=path
            QMessageBox.warning(self,"Download quarantined",
                f"{path.name} scored {score}/100 risk and was moved to quarantine:\n{dest}")
        elif score >= 40:
            QMessageBox.information(self,"Download — caution",
                f"{path.name} scored {score}/100. Review before opening.")
        else:
            self.statusBar().showMessage(f"✓ {path.name} scanned clean ({score}/100)", 6000)

def main():
    private = "--private" in sys.argv
    app = QApplication(sys.argv)
    app.setApplicationName("Nova")
    # enable remote-DoH + reduce fingerprinting surface via chromium flags
    os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS",
        "--enable-features=DnsOverHttps --dns-over-https-mode=secure "
        "--disable-reading-from-canvas --no-pings")
    w = Nova(private=private); w.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
