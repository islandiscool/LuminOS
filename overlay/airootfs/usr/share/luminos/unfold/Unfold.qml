// Lumin Unfold: what you see as the lid opens or closes.
// Opening: the screen as you left it rises out of the dark, tipped back like the lid, soft and dim,
// and settles flat and sharp in front of you, then this window closes onto the real desktop underneath.
// Closing (--close): the same thing in reverse, quicker; the window then stays black while the PC sleeps.
import QtQuick
import QtQuick.Window
import QtQuick.Effects

Window {
    id: w
    visibility: Window.FullScreen
    flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
    color: "black"
    title: "Lumin Unfold"
    // arguments: ... <screenshot.png> [--close] [--test=<0..1>]   (--test: hold one moment still, for checking)
    readonly property var args: Qt.application.arguments
    readonly property bool closing: args.indexOf("--close") >= 0
    readonly property real test: { for (var i = 0; i < args.length; i++) if (args[i].indexOf("--test=") === 0) return parseFloat(args[i].slice(7)); return -1; }
    readonly property string shot: { for (var i = args.length - 1; i > 0; i--) if (args[i].indexOf("--") !== 0 && args[i].slice(-4) === ".png") return args[i]; return ""; }
    // p: 0 = lid shut (dark), 1 = open and flat
    property real p: test >= 0 ? test : (closing ? 1 : 0)

    NumberAnimation on p { id: anim; running: false; to: w.closing ? 0 : 1
        duration: w.closing ? 650 : 1250
        easing.type: w.closing ? Easing.InCubic : Easing.OutQuart
        onFinished: if (!w.closing) closer.start() }
    Timer { id: closer; interval: 50; onTriggered: Qt.quit() }
    Timer { id: starter; interval: 30; onTriggered: anim.start() }
    Component.onCompleted: if (test < 0) starter.start()

    Image { id: src; source: w.shot ? "file://" + w.shot : ""; visible: false; asynchronous: false; cache: false; smooth: true }

    Item {
        id: lid
        anchors.fill: parent
        // tipped back about the bottom edge (the hinge), like a lid half open, and a little smaller
        transform: [
            Rotation { origin.x: w.width / 2; origin.y: w.height; axis { x: 1; y: 0; z: 0 }
                       angle: -58 * Math.pow(1 - w.p, 1.3) },
            Scale { origin.x: w.width / 2; origin.y: w.height; xScale: 0.9 + 0.1 * w.p; yScale: xScale }
        ]
        opacity: Math.min(1, w.p * 2.2)
        MultiEffect {
            anchors.fill: parent
            source: src
            blurEnabled: true
            blurMax: 48
            blur: Math.pow(1 - w.p, 1.6)
            brightness: -0.55 * Math.pow(1 - w.p, 1.4)
            saturation: -0.3 * (1 - w.p)
        }
        // a soft sheen that runs down the glass as it comes up
        Rectangle {
            anchors.fill: parent
            opacity: 0.14 * Math.sin(Math.PI * Math.min(1, w.p * 1.25))
            gradient: Gradient {
                GradientStop { position: Math.max(0, 1.1 - w.p * 1.4) - 0.25; color: "#00ffffff" }
                GradientStop { position: Math.max(0, 1.1 - w.p * 1.4); color: "#ffffffff" }
                GradientStop { position: Math.max(0, 1.1 - w.p * 1.4) + 0.25; color: "#00ffffff" }
            }
        }
    }
}
