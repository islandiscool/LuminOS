// Lumin Unfold: what you see as the lid opens or closes.
// The LuminOS laptop from the trailer, drawn in 3D. Opening: the closed laptop in the dark, its lid rises,
// the screen (your desktop as you left it) comes into focus, the camera moves in until the screen fills the
// display, and it hands over to the real desktop. Closing (--close) is the same film played backwards, ending
// on the closed laptop, which stays up while the PC sleeps.
// Geometry, timing and easing are the trailer's ("Open it — and you're right back"), on a 1920x1080 stage.
// arguments: ... <screenshot.png> [--close] [--test=<seconds>]   (--test: hold one moment still, for checking)
import QtQuick
import QtQuick.Window
import QtQuick.Effects

Window {
    id: w
    visibility: Window.FullScreen
    flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
    color: "black"
    title: "Lumin Unfold"
    readonly property var args: Qt.application.arguments
    readonly property bool closing: args.indexOf("--close") >= 0
    readonly property real test: { for (var i = 0; i < args.length; i++) if (args[i].indexOf("--test=") === 0) return parseFloat(args[i].slice(7)); return -1; }
    readonly property string shot: { for (var i = args.length - 1; i > 0; i--) if (args[i].indexOf("--") !== 0 && args[i].slice(-4) === ".png") return args[i]; return ""; }

    // ---- the opening, in seconds (closing plays it backwards) ----
    readonly property real tLid: 0.4      // closed, sleep light breathing
    readonly property real tOpen: 3.4     // lid up and the screen in focus (3 s, ease in-out)
    readonly property real tPush: 3.8     // camera moves in (2 s, ease in-out)
    readonly property real tEnd: 5.9      // the last half second dissolves into the desktop itself
    property real clock: test >= 0 ? test : 0
    readonly property real t: test >= 0 ? test : (closing ? tEnd - clock : clock)

    NumberAnimation on clock { id: anim; running: false; from: 0; to: w.tEnd; duration: w.tEnd * 1000
        onFinished: if (!w.closing) Qt.quit() }
    Timer { id: starter; interval: 30; onTriggered: anim.start() }
    Component.onCompleted: if (test < 0) starter.start()

    // ---- the trailer's helpers ----
    function cl(x) { return Math.max(0, Math.min(1, x)) }
    function sg(x, a, b) { return cl((x - a) / (b - a)) }
    function io(x) { return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2 }
    function lerp(a, b, p) { return a + (b - a) * p }

    readonly property real o: io(sg(t, tLid, tOpen))                 // 0 closed … 1 open
    readonly property real z: 0.25 * io(sg(t, tPush, tPush + 2))       // camera: 0 = the trailer's framing, .25 = moved in
    readonly property real f: 1 - o
    readonly property real ang: lerp(-97, 4, o)                        // lid angle (rotateX, degrees)
    readonly property real dissolve: sg(t, tEnd - 0.5, tEnd)

    // ---- CSS-style 3D: 4x4 matrices (row-major arrays), perspective 2600px from (50%, 28%) ----
    function mul(a, b) { var r = []; for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        var s = 0; for (var k = 0; k < 4; k++) s += a[i * 4 + k] * b[k * 4 + j]; r.push(s) } return r }
    function mt(x, y) { return [1,0,0,x, 0,1,0,y, 0,0,1,0, 0,0,0,1] }
    function ms(s) { return [s,0,0,0, 0,s,0,0, 0,0,1,0, 0,0,0,1] }   // CSS scale(): x and y only
    function mrx(d) { var a = d * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return [1,0,0,0, 0,c,-s,0, 0,s,c,0, 0,0,0,1] }
    function mry(d) { var a = d * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return [c,0,s,0, 0,1,0,0, -s,0,c,0, 0,0,0,1] }
    function chain(list) { var m = list[0]; for (var i = 1; i < list.length; i++) m = mul(m, list[i]); return m }
    readonly property var persp: chain([mt(960, 302.4), [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,-1/2600,1], mt(-960, -302.4)])
    readonly property var world: chain([persp, mt(960, 560), mt(0, lerp(-80, 177, z)), ms(lerp(.8, 1.64, z)), mrx(lerp(6, 0, z)), mt(-960, -560)])
    readonly property var mBase: chain([world, mt(270, 830), mt(690, 0), mrx(81), mt(-690, 0)])
    readonly property var mLid: chain([world, mt(340, 40), mt(620, 790), mrx(ang), mt(-620, -790)])
    readonly property var mBack: chain([mLid, mt(620, 395), mry(180), mt(-620, -395)])
    readonly property var mShadow: mul(world, mt(200, 820))
    // flatten to the screen (z dropped, w kept for the perspective divide), as Qt Quick's own 3D rotation does
    function qm(m) { return Qt.matrix4x4(m[0],m[1],m[2],m[3], m[4],m[5],m[6],m[7], 0,0,0,0, m[12],m[13],m[14],m[15]) }
    // which side of the lid faces us: the winding of its corners on screen
    function facing(m, wd, ht) {
        function pr(x, y) { var X = m[0]*x + m[1]*y + m[3], Y = m[4]*x + m[5]*y + m[7], W = m[12]*x + m[13]*y + m[15]; return [X / W, Y / W] }
        var p = [pr(0, 0), pr(wd, 0), pr(wd, ht), pr(0, ht)], a = 0
        for (var i = 0; i < 4; i++) { var q = p[(i + 1) % 4]; a += p[i][0] * q[1] - q[0] * p[i][1] }
        return a > 0
    }
    readonly property bool frontFacing: facing(mLid, 1240, 790)

    Image { id: src; source: w.shot ? "file://" + w.shot : ""; visible: false; asynchronous: false; cache: false; smooth: true }

    // the 1920x1080 stage, scaled to fill the screen
    Item {
        id: stage
        width: 1920; height: 1080
        transform: Scale { xScale: w.width / 1920; yScale: w.height / 1080 }

        // background: radial-gradient(ellipse at 50% 70%, #2a1f63 0%, #0b0820 55%, #020108 85%)
        Canvas {
            anchors.fill: parent
            onPaint: {
                var c = getContext("2d"), rx = 960 * Math.SQRT2, ry = 756 * Math.SQRT2
                c.save(); c.scale(1, ry / rx)
                var g = c.createRadialGradient(960, 756 * rx / ry, 0, 960, 756 * rx / ry, rx)
                g.addColorStop(0, "#2a1f63"); g.addColorStop(.55, "#0b0820"); g.addColorStop(.85, "#020108"); g.addColorStop(1, "#020108")
                c.fillStyle = g; c.fillRect(0, 0, 1920, 1080 * rx / ry); c.restore()
            }
        }

        Rectangle {   // shadow under the laptop
            x: 0; y: 0; width: 1520; height: 160; radius: 80
            transform: Matrix4x4 { matrix: w.qm(w.mShadow) }
            gradient: null; color: "transparent"
            Rectangle { anchors.fill: parent; radius: 80; color: "#000000"; opacity: .6; layer.enabled: true
                layer.effect: MultiEffect { blurEnabled: true; blurMax: 64; blur: 1 } }
        }

        Rectangle {   // the base: aluminium, keyboard well, trackpad
            width: 1380; height: 900
            transform: Matrix4x4 { matrix: w.qm(w.mBase) }
            bottomLeftRadius: 46; bottomRightRadius: 46
            gradient: Gradient {
                GradientStop { position: 0; color: "#cfd0d8" }
                GradientStop { position: .6; color: "#a9abb6" }
                GradientStop { position: 1; color: "#8e909c" }
            }
            Rectangle { width: parent.width; height: 2; color: "#b3ffffff" }
            Rectangle { x: 130; y: 80; width: 1120; height: 420; radius: 14; color: "#1d1e24"; opacity: .85
                Grid { anchors.fill: parent; columns: 14; rows: 6
                    Repeater { model: 84; Rectangle { width: 80; height: 70; color: "transparent"
                        Rectangle { width: 1; height: parent.height; color: "#0fffffff" }
                        Rectangle { width: parent.width; height: 1; color: "#0fffffff" } } } } }
            Rectangle { x: 470; y: 560; width: 440; height: 280; radius: 18; color: "#14000000"; border.color: "#26000000"; border.width: 1 }
        }

        // the lid, seen from behind while it's shut
        Rectangle {
            visible: !w.frontFacing
            width: 1240; height: 790
            transform: Matrix4x4 { matrix: w.qm(w.mBack) }
            topLeftRadius: 34; topRightRadius: 34; bottomLeftRadius: 10; bottomRightRadius: 10
            gradient: Gradient { orientation: Gradient.Horizontal
                GradientStop { position: 0; color: "#d9dae1" }
                GradientStop { position: 1; color: "#a3a5b0" } }
            Image { anchors.centerIn: parent; width: 140; height: 140; opacity: .55; source: "file:///usr/share/luminos/unfold/mark-light.svg"; sourceSize: Qt.size(280, 280) }
        }

        // the lid, screen side
        Rectangle {
            visible: w.frontFacing
            width: 1240; height: 790
            transform: Matrix4x4 { matrix: w.qm(w.mLid) }
            topLeftRadius: 34; topRightRadius: 34; bottomLeftRadius: 10; bottomRightRadius: 10
            color: "#0b0b0f"; border.color: "#3a3b44"; border.width: 2
            Item {
                id: screen
                x: 30; y: 30; width: 1180; height: 740; clip: true
                Rectangle { anchors.fill: parent; color: "black" }
                Item {   // your desktop, as the trailer's screen: blurred, dimmed and sunk while the lid is low
                    width: 1920; height: 1080
                    transform: [ Translate { y: w.f * 120 }, Scale { xScale: 1180 / 1920 * (1 + w.f * .10); yScale: xScale } ]
                    Image {
                        anchors.fill: parent; source: src.source; cache: false; smooth: true
                        layer.enabled: true
                        layer.effect: MultiEffect {
                            blurEnabled: true; blurMax: 40; blur: Math.min(1, Math.pow(w.f, 1.3) * 26 / 40)
                            saturation: .4 * w.f
                        }
                    }
                    Rectangle { anchors.fill: parent; color: "black"; opacity: .82 * Math.pow(w.f, .8) }
                }
                Rectangle {   // hinge shade
                    anchors.fill: parent; opacity: Math.pow(w.f, .6)
                    gradient: Gradient { GradientStop { position: 0.3; color: "#00000000" } GradientStop { position: 1; color: "#f2000000" } }
                }
                Rectangle {   // glare
                    anchors.fill: parent; rotation: 0
                    gradient: Gradient { orientation: Gradient.Horizontal
                        GradientStop { position: 0; color: "#1affffff" } GradientStop { position: .4; color: "#00ffffff" } }
                }
            }
            Rectangle { x: 614; y: 12; width: 12; height: 12; radius: 6; color: "#1d1e2a" }
        }

        // sleep light, while the lid is shut
        Rectangle {
            x: 955; y: 880; width: 10; height: 10; radius: 5; color: "white"
            visible: w.t < w.tLid + 0.05
            opacity: .4 + .6 * Math.abs(Math.sin(w.clock * 2.2))
            layer.enabled: true
            layer.effect: MultiEffect { shadowEnabled: true; shadowColor: "#b9afff"; shadowBlur: 1; shadowHorizontalOffset: 0; shadowVerticalOffset: 0 }
        }
    }

    // the hand-over: the desktop itself, flat and full screen
    Image { anchors.fill: parent; source: src.source; opacity: w.dissolve; visible: opacity > 0; smooth: true; cache: false }
}
