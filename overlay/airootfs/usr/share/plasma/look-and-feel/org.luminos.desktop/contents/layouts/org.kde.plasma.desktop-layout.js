// LuminOS default layout: menu bar on top, floating centered dock on the bottom.

// ---- Wallpaper ----
var desktops = desktopsForActivity(currentActivity());
for (var i = 0; i < desktops.length; i++) {
    var d = desktops[i];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "file:///usr/share/wallpapers/LuminOS/");
}

// ---- Top bar, like a Mac's: logo · App name (bold) · File Edit View … ........ Wi-Fi · sound · battery · Fri Dec 12  9:41 AM
var top = new Panel;
top.location = "top";
top.height = Math.round(gridUnit * 1.4);
top.floating = false;

var logo = top.addWidget("org.kde.plasma.kickoff");
logo.currentConfigGroup = ["General"];
logo.writeConfig("icon", "/usr/share/pixmaps/luminos-logo.svg");

top.addWidget("org.luminos.appname");           // the active app's name, bold
top.addWidget("org.kde.plasma.appmenu");        // its menus
top.addWidget("org.kde.plasma.panelspacer");

// status icons: only Wi-Fi, sound and battery (everything else lives in Settings), no overflow arrow
var tray = top.addWidget("org.kde.plasma.systemtray");
var trayId = tray.readConfig("SystrayContainmentId");
var items = ["org.kde.plasma.networkmanagement", "org.kde.plasma.volume", "org.kde.plasma.battery"];
if (trayId) {
    var st = desktopById(trayId);
    st.currentConfigGroup = ["General"];
    st.writeConfig("extraItems", items);
    st.writeConfig("knownItems", items);
    st.writeConfig("shownItems", items);
    st.writeConfig("showAllItems", "false");
    st.writeConfig("iconSpacing", "2");
}
top.addWidget("org.luminos.menuclock");          // Fri Dec 12  9:41 AM

// ---- Dock ----
var dock = new Panel;
dock.location = "bottom";
dock.height = Math.round(gridUnit * 3.4);
dock.floating = true;
dock.alignment = "center";
dock.lengthMode = "fit";
dock.hiding = "dodgewindows";

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
    "applications:org.kde.dolphin.desktop",
    "applications:firefox.desktop",
    "applications:lumin-store.desktop",
    "applications:lumix.desktop", "applications:lumin-phone.desktop",
    "applications:org.kde.gwenview.desktop",
    "applications:org.kde.kate.desktop",
    "applications:lumin-settings.desktop"
].join(","));
tasks.writeConfig("indicateAudioStreams", "true");
tasks.writeConfig("showOnlyCurrentDesktop", "false");

dock.addWidget("org.kde.plasma.marginsseparator");
dock.addWidget("org.kde.plasma.trash");
