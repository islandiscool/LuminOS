/*
 * LuminOS "Assemble" splash.
 * Every login the desktop builds itself: the wallpaper flies in as jigsaw pieces that
 * snap together, then the menu bar and the dock slot into place piece by piece.
 * Shown by Plasma's ksplash while the real desktop loads underneath.
 */
import QtQuick
import QtQuick.Shapes
import QtQuick.Effects
import QtMultimedia
import org.kde.kirigami as Kirigami

Rectangle {
    id: root
    color: "#05060f"

    property int stage            // set by ksplash; the animation runs on its own clock
    property bool go: false
    Component.onCompleted: { go = true; startupSound.play() }

    // Puzzle snaps + the "LU-MIN-O-S!" xylophone chime, timed to this animation.
    MediaPlayer {
        id: startupSound
        source: "file:///usr/share/sounds/luminos/stereo/desktop-login.oga"
        audioOutput: AudioOutput { volume: 0.8 }
    }

    readonly property url wallpaper: "file:///usr/share/wallpapers/LuminOS/contents/images/3840x2160.jpg"
    readonly property int cols: 8
    readonly property int rows: 5
    readonly property real cw: width / cols
    readonly property real ch: height / rows
    readonly property real cell: Math.min(cw, ch)
    readonly property real m: cell * 0.28    // room around each piece for its tabs
    readonly property real k: cell * 0.21    // tab size
    readonly property real ui: Math.max(1, height / 1080)  // scale for the bar + dock

    // +1 / -1 tab direction for each shared edge, fixed so neighbours always interlock.
    function hSign(r, c) { return ((r * 31 + c * 17 + 3) % 3 === 0) ? -1 : 1 }
    function vSign(r, c) { return ((r * 13 + c * 29 + 1) % 2 === 0) ? 1 : -1 }

    function edge(x0, y0, x1, y1, s) {
        if (s === 0) return " L " + x1 + " " + y1
        var dx = x1 - x0, dy = y1 - y0, len = Math.sqrt(dx * dx + dy * dy)
        var ux = dx / len, uy = dy / len, nx = uy, ny = -ux     // outward normal
        function P(t, h) { return (x0 + ux * len * t + nx * h * k * s) + " " + (y0 + uy * len * t + ny * h * k * s) }
        return " L " + P(0.38, 0) +
               " C " + P(0.41, 0.55) + " " + P(0.29, 1.0) + " " + P(0.5, 1.0) +
               " C " + P(0.71, 1.0) + " " + P(0.59, 0.55) + " " + P(0.62, 0) +
               " L " + x1 + " " + y1
    }

    function piecePath(r, c) {
        var top    = r === 0        ? 0 : -hSign(r - 1, c)
        var bottom = r === rows - 1 ? 0 :  hSign(r, c)
        var left   = c === 0        ? 0 : -vSign(r, c - 1)
        var right  = c === cols - 1 ? 0 :  vSign(r, c)
        var x0 = m, y0 = m, x1 = m + cw, y1 = m + ch
        return "M " + x0 + " " + y0 +
               edge(x0, y0, x1, y0, top) +
               edge(x1, y0, x1, y1, right) +
               edge(x1, y1, x0, y1, bottom) +
               edge(x0, y1, x0, y0, left) + " Z"
    }

    // ---------------------------------------------------------------- puzzle wallpaper
    Repeater {
        model: root.cols * root.rows
        delegate: Item {
            id: piece
            required property int index
            readonly property int col: index % root.cols
            readonly property int row: Math.floor(index / root.cols)
            readonly property string svg: root.piecePath(row, col)
            readonly property real dist: Math.hypot(col - (root.cols - 1) / 2, row - (root.rows - 1) / 2)
                                         / Math.hypot((root.cols - 1) / 2, (root.rows - 1) / 2)

            x: col * root.cw - root.m
            y: row * root.ch - root.m
            width: root.cw + 2 * root.m
            height: root.ch + 2 * root.m
            z: 10 - dist
            opacity: 0
            scale: 0.55
            rotation: (Math.random() - 0.5) * 70

            // Fly in from scattered spots, centre pieces first.
            property real flyX: (Math.random() - 0.5) * root.width * 0.8 + (col - (root.cols - 1) / 2) * root.cw * 1.6
            property real flyY: (Math.random() - 0.5) * root.height * 0.6 + (row - (root.rows - 1) / 2) * root.ch * 1.6
            transform: Translate { id: fly; x: piece.flyX; y: piece.flyY }

            Item {
                id: art
                anchors.fill: parent
                visible: false
                layer.enabled: true
                Image {
                    x: root.m - piece.col * root.cw
                    y: root.m - piece.row * root.ch
                    width: root.width
                    height: root.height
                    source: root.wallpaper
                    sourceSize.width: root.width
                    fillMode: Image.PreserveAspectCrop
                    smooth: true
                }
            }
            Shape {
                id: mask
                anchors.fill: parent
                visible: false
                layer.enabled: true
                layer.smooth: true
                preferredRendererType: Shape.CurveRenderer
                ShapePath { fillColor: "white"; strokeColor: "transparent"; PathSvg { path: piece.svg } }
            }
            MultiEffect {
                anchors.fill: parent
                source: art
                maskEnabled: true
                maskSource: mask
                maskThresholdMin: 0.5
                maskSpreadAtMin: 1.0
            }
            Shape {   // glassy edge that glows while the piece is loose, then fades as it locks in
                id: rim
                anchors.fill: parent
                preferredRendererType: Shape.CurveRenderer
                ShapePath {
                    fillColor: "transparent"
                    strokeColor: Qt.rgba(1, 1, 1, 0.55)
                    strokeWidth: Math.max(1, root.cell * 0.012)
                    PathSvg { path: piece.svg }
                }
            }

            SequentialAnimation {
                running: root.go
                PauseAnimation { duration: 120 + piece.dist * 850 + Math.random() * 160 }
                ParallelAnimation {
                    NumberAnimation { target: piece; property: "opacity"; to: 1; duration: 260 }
                    NumberAnimation { target: piece; property: "scale"; to: 1; duration: 620; easing.type: Easing.OutBack; easing.overshoot: 1.4 }
                    NumberAnimation { target: piece; property: "rotation"; to: 0; duration: 620; easing.type: Easing.OutCubic }
                    NumberAnimation { target: fly; property: "x"; to: 0; duration: 620; easing.type: Easing.OutCubic }
                    NumberAnimation { target: fly; property: "y"; to: 0; duration: 620; easing.type: Easing.OutCubic }
                }
                NumberAnimation { target: rim; property: "opacity"; to: 0; duration: 380; easing.type: Easing.InQuad }
            }
        }
    }

    // Seamless wallpaper fades over the finished puzzle so no seams remain.
    Image {
        id: wholeWall
        anchors.fill: parent
        source: root.wallpaper
        sourceSize.width: root.width
        fillMode: Image.PreserveAspectCrop
        opacity: 0
        z: 20
        SequentialAnimation on scale {
            running: root.go
            PauseAnimation { duration: 1500 }
            NumberAnimation { from: 1.0; to: 1.012; duration: 140; easing.type: Easing.OutQuad }   // tiny "click" as it locks
            NumberAnimation { to: 1.0; duration: 260; easing.type: Easing.OutBack }
        }
    }
    // (opacity fade timed separately so it begins once the pieces are down)
    SequentialAnimation {
        running: root.go
        PauseAnimation { duration: 1300 }
        NumberAnimation { target: wholeWall; property: "opacity"; from: 0; to: 1; duration: 300 }
    }

    // ---------------------------------------------------------------- menu bar
    Item {
        id: bar
        z: 30
        width: parent.width
        height: Math.round(30 * root.ui)
        y: -height
        Rectangle {
            anchors.fill: parent
            color: Qt.rgba(0.97, 0.97, 0.99, 0.78)
            Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 1; color: Qt.rgba(0, 0, 0, 0.08) }
        }
        SequentialAnimation on y {
            running: root.go
            PauseAnimation { duration: 1350 }
            NumberAnimation { to: 0; duration: 420; easing.type: Easing.OutBack; easing.overshoot: 1.2 }
        }

        Row {
            id: leftItems
            x: Math.round(14 * root.ui)
            anchors.verticalCenter: parent.verticalCenter
            spacing: Math.round(18 * root.ui)
            Repeater {
                model: ["", "LuminOS", "File", "Edit", "View", "Window", "Help"]
                delegate: Item {
                    required property int index
                    required property string modelData
                    width: index === 0 ? Math.round(18 * root.ui) : label.implicitWidth
                    height: bar.height
                    opacity: 0
                    transform: Translate { id: drop; y: -bar.height }
                    Image {
                        visible: index === 0
                        anchors.centerIn: parent
                        width: Math.round(18 * root.ui); height: width
                        source: "file:///usr/share/pixmaps/luminos-logo.svg"
                        sourceSize: Qt.size(width * 2, height * 2)
                    }
                    Text {
                        id: label
                        visible: index > 0
                        anchors.verticalCenter: parent.verticalCenter
                        text: modelData
                        font.family: "Inter"
                        font.pixelSize: Math.round(13 * root.ui)
                        font.weight: index === 1 ? Font.Bold : Font.Medium
                        color: "#1c1c22"
                    }
                    SequentialAnimation {
                        running: root.go
                        PauseAnimation { duration: 1550 + index * 70 }
                        ParallelAnimation {
                            NumberAnimation { target: parent; property: "opacity"; to: 1; duration: 200 }
                            NumberAnimation { target: drop; property: "y"; to: 0; duration: 360; easing.type: Easing.OutBack; easing.overshoot: 2.0 }
                        }
                    }
                }
            }
        }

        Row {
            anchors.right: parent.right
            anchors.rightMargin: Math.round(14 * root.ui)
            anchors.verticalCenter: parent.verticalCenter
            spacing: Math.round(14 * root.ui)
            Repeater {
                model: ["network-wireless", "bluetooth-active", "audio-volume-high", "battery-full", "clock"]
                delegate: Item {
                    required property int index
                    required property string modelData
                    width: modelData === "clock" ? clockText.implicitWidth : Math.round(16 * root.ui)
                    height: bar.height
                    opacity: 0
                    transform: Translate { id: slide; x: 40 * root.ui }
                    Kirigami.Icon {
                        visible: modelData !== "clock"
                        anchors.centerIn: parent
                        width: Math.round(16 * root.ui); height: width
                        source: modelData
                        color: "#1c1c22"
                        isMask: true
                    }
                    Text {
                        id: clockText
                        visible: modelData === "clock"
                        anchors.verticalCenter: parent.verticalCenter
                        text: Qt.formatDateTime(new Date(), "ddd MMM d  h:mm AP")
                        font.family: "Inter"
                        font.pixelSize: Math.round(13 * root.ui)
                        font.weight: Font.Medium
                        color: "#1c1c22"
                    }
                    SequentialAnimation {
                        running: root.go
                        PauseAnimation { duration: 1600 + (4 - index) * 70 }
                        ParallelAnimation {
                            NumberAnimation { target: parent; property: "opacity"; to: 1; duration: 200 }
                            NumberAnimation { target: slide; property: "x"; to: 0; duration: 380; easing.type: Easing.OutBack }
                        }
                    }
                }
            }
        }
    }

    // ---------------------------------------------------------------- dock
    Item {
        id: dock
        z: 30
        readonly property real icon: Math.round(48 * root.ui)
        readonly property real pad: Math.round(9 * root.ui)
        width: dockRow.width + pad * 2
        height: icon + pad * 2
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.height + 20
        property real targetY: root.height - height - Math.round(10 * root.ui)

        Rectangle {
            id: dockGlass
            anchors.fill: parent
            radius: Math.round(20 * root.ui)
            color: Qt.rgba(1, 1, 1, 0.30)
            border.color: Qt.rgba(1, 1, 1, 0.45)
            border.width: 1
            transformOrigin: Item.Bottom
            scale: 0.6
        }
        SequentialAnimation {
            running: root.go
            PauseAnimation { duration: 1700 }
            ParallelAnimation {
                NumberAnimation { target: dock; property: "y"; to: dock.targetY; duration: 480; easing.type: Easing.OutBack; easing.overshoot: 1.3 }
                NumberAnimation { target: dockGlass; property: "scale"; to: 1; duration: 520; easing.type: Easing.OutBack }
            }
        }

        Row {
            id: dockRow
            anchors.centerIn: parent
            spacing: Math.round(10 * root.ui)
            Repeater {
                model: ["system-file-manager", "firefox", "plasmadiscover", "utilities-terminal",
                        "accessories-text-editor", "preferences-system", "|", "user-trash"]
                delegate: Item {
                    required property int index
                    required property string modelData
                    width: modelData === "|" ? 1 : dock.icon
                    height: dock.icon
                    Rectangle {
                        visible: modelData === "|"
                        anchors.centerIn: parent
                        width: 1; height: parent.height * 0.7
                        color: Qt.rgba(1, 1, 1, 0.5)
                    }
                    Kirigami.Icon {
                        id: appIcon
                        visible: modelData !== "|"
                        anchors.fill: parent
                        source: modelData
                        scale: 0
                        transform: Translate { id: hop; y: 30 * root.ui }
                    }
                    SequentialAnimation {
                        running: root.go
                        PauseAnimation { duration: 1950 + index * 85 }
                        ParallelAnimation {
                            NumberAnimation { target: appIcon; property: "scale"; to: 1; duration: 420; easing.type: Easing.OutBack; easing.overshoot: 2.2 }
                            NumberAnimation { target: hop; property: "y"; to: 0; duration: 420; easing.type: Easing.OutBack; easing.overshoot: 1.8 }
                        }
                    }
                }
            }
        }
    }

    // ---------------------------------------------------------------- finishing light sweep
    Rectangle {
        id: sheen
        z: 40
        width: root.width * 0.35
        height: root.height * 1.6
        y: -root.height * 0.3
        x: -width * 1.5
        rotation: 18
        opacity: 0.0
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0.0; color: Qt.rgba(1, 1, 1, 0) }
            GradientStop { position: 0.5; color: Qt.rgba(1, 1, 1, 0.16) }
            GradientStop { position: 1.0; color: Qt.rgba(1, 1, 1, 0) }
        }
        SequentialAnimation {
            running: root.go
            PauseAnimation { duration: 2650 }
            PropertyAction { target: sheen; property: "opacity"; value: 1 }
            NumberAnimation { target: sheen; property: "x"; to: root.width * 1.2; duration: 750; easing.type: Easing.InOutQuad }
            PropertyAction { target: sheen; property: "opacity"; value: 0 }
        }
    }
}
