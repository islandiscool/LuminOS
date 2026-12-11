/*
    Lumin Unfold — plays when the lid opens (and on demand: luminos-unfold).
    The screen is split at the hinge into two panes of frosted glass. They swing
    open from an angle, the frost and shade clear, and the desktop settles into
    focus with a slight scale, so it feels like the picture was there all along
    and the lid opened onto it.
*/
import QtQuick
import Qt5Compat.GraphicalEffects
import org.kde.kwin as KWinComponents

KWinComponents.SceneEffect {
    id: effect
    property real p: 0          // 0 = folded, 1 = open
    property int duration: 1100

    function play() {
        anim.stop(); effect.p = 0; effect.visible = true; anim.start();
    }

    NumberAnimation {
        id: anim
        target: effect; property: "p"; from: 0; to: 1
        duration: effect.duration; easing.type: Easing.OutCubic
        onFinished: effect.visible = false
    }

    KWinComponents.ShortcutHandler {
        name: "LuminOS Unfold"
        text: "Play the Lumin Unfold animation"
        onActivated: effect.play()
    }

    delegate: Item {
        id: root
        readonly property var output: KWinComponents.SceneView.screen
        Rectangle { anchors.fill: parent; color: "black" }

        // What is on screen right now: wallpaper and windows, in place.
        Item {
            id: scene
            width: root.width; height: root.height
            visible: false
            KWinComponents.DesktopBackground {
                anchors.fill: parent
                activity: KWinComponents.Workspace.currentActivity
                desktop: KWinComponents.Workspace.currentDesktop
                outputName: root.output.name
            }
            Repeater {
                model: KWinComponents.WindowFilterModel {
                    activity: KWinComponents.Workspace.currentActivity
                    desktop: KWinComponents.Workspace.currentDesktop
                    screenName: root.output.name
                    windowModel: KWinComponents.WindowModel {}
                    minimizedWindows: false
                }
                delegate: KWinComponents.WindowThumbnail {
                    required property var window
                    wId: window.internalId
                    x: window.x - root.output.geometry.x
                    y: window.y - root.output.geometry.y
                    width: window.width; height: window.height
                }
            }
        }

        // Two panes hinged at the centre.
        Repeater {
            model: 2
            delegate: Item {
                id: pane
                required property int index
                readonly property bool right: index === 1
                x: right ? root.width / 2 : 0
                width: root.width / 2; height: root.height
                clip: true
                transform: Rotation {
                    origin.x: pane.right ? 0 : pane.width
                    origin.y: pane.height / 2
                    axis { x: 0; y: 1; z: 0 }
                    angle: (pane.right ? -1 : 1) * 62 * (1 - effect.p)
                    distanceToPlane: root.width * 0.9
                }
                Item {
                    x: pane.right ? -root.width / 2 : 0
                    width: root.width; height: root.height
                    scale: 1.07 - 0.07 * effect.p
                    ShaderEffectSource { id: src; anchors.fill: parent; sourceItem: scene; live: true }
                    FastBlur {
                        anchors.fill: parent; source: src
                        radius: 72 * Math.pow(1 - effect.p, 1.4)
                        transparentBorder: false
                    }
                }
                // shade: darker toward the hinge while folded, like light falling off a page
                Rectangle {
                    anchors.fill: parent
                    opacity: 0.6 * (1 - effect.p)
                    gradient: Gradient {
                        orientation: Gradient.Horizontal
                        GradientStop { position: 0.0; color: pane.right ? "#000000" : "#33000000" }
                        GradientStop { position: 1.0; color: pane.right ? "#33000000" : "#000000" }
                    }
                }
                // frosted sheen
                Rectangle {
                    anchors.fill: parent
                    color: "white"
                    opacity: 0.10 * Math.sin(Math.PI * Math.min(1, effect.p * 1.6))
                }
            }
        }
    }
}
