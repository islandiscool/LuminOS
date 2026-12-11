// Lumin Unfold: the screen as it was a moment ago, split at the hinge into two panes of frosted glass.
// They swing open toward you, the frost and shade clear, and the picture settles into focus — then this
// window closes onto the real desktop underneath, which looks exactly the same.
import QtQuick
import QtQuick.Window
import QtQuick.Effects

Window {
    id: w
    visibility: Window.FullScreen
    flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
    color: "black"
    title: "Lumin Unfold"
    property real p: 0
    // arguments: ... <screenshot.png> [--test]   (--test: hold still so frames can be checked)
    property bool test: Qt.application.arguments.indexOf("--test") >= 0
    property string shot: { var a = Qt.application.arguments; for (var i = a.length - 1; i > 0; i--) if (a[i].indexOf("--") !== 0 && a[i].slice(-4) === ".png") return a[i]; return ""; }

    NumberAnimation on p { id: anim; running: false; from: 0; to: 1; duration: 1150; easing.type: Easing.OutCubic
        onFinished: closer.start() }
    Timer { id: closer; interval: 60; onTriggered: Qt.quit() }
    Component.onCompleted: if (!test) starter.start()
    Timer { id: starter; interval: 30; onTriggered: anim.start() }

    Image { id: src; source: w.shot ? "file://" + w.shot : ""; visible: false; asynchronous: false; cache: false; smooth: true }

    Repeater {
        model: 2
        delegate: Item {
            id: pane
            required property int index
            readonly property bool isRight: index === 1
            x: isRight ? w.width / 2 : 0
            width: w.width / 2; height: w.height
            clip: true
            transform: Rotation {
                origin.x: pane.isRight ? 0 : pane.width
                origin.y: pane.height / 2
                axis { x: 0; y: 1; z: 0 }
                angle: (pane.isRight ? -1 : 1) * 66 * (1 - w.p)
            }
            Item {
                x: pane.isRight ? -w.width / 2 : 0
                width: w.width; height: w.height
                scale: 1.07 - 0.07 * w.p
                MultiEffect {
                    anchors.fill: parent
                    source: src
                    blurEnabled: true
                    blurMax: 64
                    blur: Math.pow(1 - w.p, 1.2)
                    brightness: -0.35 * (1 - w.p)
                    saturation: -0.2 * (1 - w.p)
                }
            }
            Rectangle {   // light falls off toward the hinge while folded
                anchors.fill: parent
                opacity: 0.55 * (1 - w.p)
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0.0; color: pane.isRight ? "#cc000000" : "#22000000" }
                    GradientStop { position: 1.0; color: pane.isRight ? "#22000000" : "#cc000000" }
                }
            }
            Rectangle { anchors.fill: parent; color: "white"; opacity: 0.10 * Math.sin(Math.PI * Math.min(1, w.p * 1.6)) }
        }
    }
}
