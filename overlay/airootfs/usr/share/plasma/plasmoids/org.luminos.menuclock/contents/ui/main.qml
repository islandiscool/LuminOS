// "Fri Dec 12  9:41 AM" on one line, like a Mac's menu bar. Click: the Dashboard (clock, calendar, weather).
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as P5

PlasmoidItem {
    id: root
    preferredRepresentation: compactRepresentation
    property date now: new Date()
    Timer { interval: 1000; running: true; repeat: true; triggeredOnStart: true
        onTriggered: root.now = new Date() }
    P5.DataSource { id: run; engine: "executable"; onNewData: (src) => disconnectSource(src) }

    compactRepresentation: MouseArea {
        Layout.minimumWidth: label.implicitWidth + Kirigami.Units.largeSpacing
        Layout.preferredWidth: Layout.minimumWidth
        Layout.fillHeight: true
        onClicked: run.connectSource("lumin-app dash")
        Text {
            id: label
            anchors.centerIn: parent
            text: Qt.formatDate(root.now, "ddd MMM d") + " " + Qt.formatTime(root.now, Qt.locale().timeFormat(Locale.ShortFormat))
            color: Kirigami.Theme.textColor
            font.family: "Inter"; font.pixelSize: 13; font.weight: Font.Medium
            font.features: { "tnum": 1 }
            renderType: Text.NativeRendering
        }
    }
}
