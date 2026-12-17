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

// Battery as its own widget so it can show the percentage, like a Mac ("87%"). Hover shows the time left.
var batt = top.addWidget("org.kde.plasma.battery");
batt.currentConfigGroup = ["General"];
batt.writeConfig("showPercentage", "true");

// status icons: Wi-Fi, sound, battery and notifications only; luminos-layout trims the tray to these
var tray = top.addWidget("org.kde.plasma.systemtray");
// A Mac shows only Wi-Fi, sound, battery and notifications. Everything else stays out of the bar.
tray.currentConfigGroup = ["General"];
tray.writeConfig("extraItems", "org.kde.plasma.networkmanagement,org.kde.plasma.volume,org.kde.plasma.bluetooth,org.kde.plasma.notifications");
tray.writeConfig("knownItems", "org.kde.plasma.networkmanagement,org.kde.plasma.volume,org.kde.plasma.bluetooth,org.kde.plasma.notifications");
tray.writeConfig("hiddenItems", "");
tray.writeConfig("shownItems", "");
tray.writeConfig("showAllItems", "false");
// Stock digital clock (the custom clock plasmoid did not render in build 32): "Thu Dec 17  3:38 PM"
var clock = top.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", "true");
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "ddd MMM d");
clock.writeConfig("use24hFormat", "1");
clock.writeConfig("showSeconds", "Never");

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
