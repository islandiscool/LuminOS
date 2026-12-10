/*
 * Lumin Fold: what a foldable phone does when it opens and closes, for PCs.
 *  - Every screen arrangement (laptop alone, laptop + monitor, both screens of a dual-screen laptop,
 *    keyboard docked over the lower screen, lid closed on a dock) gets its own remembered window layout.
 *  - When the arrangement changes, windows on screens that went away glide onto the remaining screen
 *    in a tidy grid. When the arrangement comes back, every window returns to exactly where it was.
 *  - With two or more screens, the extra screen becomes a Today page of widgets (like the two-page home).
 *  - Meta+Shift+S puts your last two windows side by side (Split View); they stay paired across folds.
 */
const memory = {};        // arrangement signature -> { windowId: {out, g} }
let current = signature();
let moving = false;
const recent = [];        // most recently activated windows, newest first

function signature() { return workspace.screens.map(o => o.name + ":" + o.geometry.width + "x" + o.geometry.height).sort().join("+"); }
function managed(w) { return w && w.normalWindow && !w.skipTaskbar && !w.minimized; }
function id(w) { return w.internalId.toString(); }
function outByName(n) { return workspace.screens.find(o => o.name === n); }
function remember(w) {
    if (moving || !managed(w)) return;
    (memory[current] = memory[current] || {})[id(w)] = {
        out: w.output.name,
        g: { x: w.frameGeometry.x, y: w.frameGeometry.y, width: w.frameGeometry.width, height: w.frameGeometry.height }
    };
}
function rememberAll() { workspace.windowList().forEach(remember); }
function watch(w) {
    w.frameGeometryChanged.connect(() => remember(w));
    w.outputChanged.connect(() => remember(w));
}

function rearrange() {
    const next = signature();
    if (next === current) return;
    rememberAll();                       // save the layout we are leaving
    moving = true;
    const saved = memory[next];
    const stranded = [];
    workspace.windowList().filter(managed).forEach(w => {
        const s = saved && saved[id(w)];
        const o = s && outByName(s.out);
        if (o) { workspace.sendClientToScreen(w, o); w.frameGeometry = s.g; }     // reopening: put it back exactly
        else if (!workspace.screens.includes(w.output)) stranded.push(w);       // its screen went away
    });
    if (stranded.length) {               // closing: glide stranded windows onto the main screen in a tidy grid
        const main = workspace.activeScreen || workspace.screens[0];
        const area = workspace.clientArea(KWin.MaximizeArea, main, workspace.currentDesktop);
        const n = stranded.length, cols = Math.ceil(Math.sqrt(n)), rows = Math.ceil(n / cols), gap = 14;
        const cw = (area.width - gap * (cols + 1)) / cols, ch = (area.height - gap * (rows + 1)) / rows;
        stranded.forEach((w, i) => {
            workspace.sendClientToScreen(w, main);
            const c = i % cols, r = Math.floor(i / cols);
            const width = Math.min(w.frameGeometry.width, cw), height = Math.min(w.frameGeometry.height, ch);
            w.frameGeometry = { x: area.x + gap + c * (cw + gap) + (cw - width) / 2, y: area.y + gap + r * (ch + gap) + (ch - height) / 2, width: width, height: height };
        });
    }
    moving = false;
    current = next;
    rememberAll();
    if (workspace.screens.length > 1) todayPage();
}

function todayPage() {
    // Give the second screen a Today page of widgets the first time it appears (Plasma keeps it after that).
    callDBus("org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell", "evaluateScript",
        "const ds = desktops(); if (ds.length > 1) { const d = ds[1]; if (d.widgets().length === 0) {" +
        " d.addWidget('org.kde.plasma.digitalclock', 40, 40, 360, 180);" +
        " d.addWidget('org.kde.plasma.calendar', 40, 240, 360, 320);" +
        " d.addWidget('org.kde.plasma.mediacontroller', 420, 40, 360, 160);" +
        " d.addWidget('org.kde.plasma.systemmonitor', 420, 220, 360, 260); } }");
}

function splitView() {
    const pair = recent.filter(managed).slice(0, 2);
    if (pair.length < 2) return;
    const area = workspace.clientArea(KWin.MaximizeArea, pair[0].output, workspace.currentDesktop), gap = 10;
    const half = (area.width - gap * 3) / 2;
    workspace.sendClientToScreen(pair[1], pair[0].output);
    pair[1].frameGeometry = { x: area.x + gap, y: area.y + gap, width: half, height: area.height - gap * 2 };
    pair[0].frameGeometry = { x: area.x + gap * 2 + half, y: area.y + gap, width: half, height: area.height - gap * 2 };
}

workspace.windowList().forEach(watch);
workspace.windowAdded.connect(w => { watch(w); remember(w); });
workspace.windowActivated.connect(w => { if (!w) return; const i = recent.indexOf(w); if (i >= 0) recent.splice(i, 1); recent.unshift(w); if (recent.length > 8) recent.pop(); });
workspace.screensChanged.connect(rearrange);
registerShortcut("LuminFoldSplitView", "Lumin Fold: Split View (last two windows side by side)", "Meta+Shift+S", splitView);
rememberAll();
