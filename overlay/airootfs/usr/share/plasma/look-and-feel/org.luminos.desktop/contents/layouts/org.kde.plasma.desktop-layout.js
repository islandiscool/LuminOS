// LuminOS default layout: menu bar on top, floating centered dock on the bottom.

// ---- Wallpaper ----
var desktops = desktopsForActivity(currentActivity());
for (var i = 0; i < desktops.length; i++) {
    var d = desktops[i];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "file:///usr/share/wallpapers/LuminOS/");
}

// ---- Top bar: logo menu | app menus (File Edit View...) ... tray | clock ----
var top = new Panel;
top.location = "top";
top.height = Math.round(gridUnit * 1.6);
top.floating = false;

var logo = top.addWidget("org.kde.plasma.kickoff");
logo.currentConfigGroup = ["General"];
logo.writeConfig("icon", "/usr/share/pixmaps/luminos-logo.svg");

top.addWidget("org.kde.plasma.appmenu");      // global menu bar
top.addWidget("org.kde.plasma.panelspacer");

var tray = top.addWidget("org.kde.plasma.systemtray");  // Wi-Fi, Bluetooth, sound, battery = Control Center
var clock = top.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", "true");
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "ddd MMM d");
clock.writeConfig("dateDisplayFormat", "BesideTime");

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
