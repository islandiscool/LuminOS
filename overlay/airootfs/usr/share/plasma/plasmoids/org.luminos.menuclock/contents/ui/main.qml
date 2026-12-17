// "Fri Dec 12  9:41 AM" on one line, like a Mac's menu bar. Click: the Dashboard (clock, calendar, weather).
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as P5

PlasmoidItem {
    id: root
    preferredRepresentation: compactRepresentation
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground

    compactRepresentation: MouseArea {
        id: area
        property var now: new Date()
        Layout.minimumWidth: label.implicitWidth + 12
        Layout.preferredWidth: label.implicitWidth + 12
        Layout.fillHeight: true
        Timer { interval: 1000; running: true; repeat: true; onTriggered: area.now = new Date() }
        P5.DataSource { id: run; engine: "executable"; onNewData: function (src, data) { run.disconnectSource(src) } }
        onClicked: run.connectSource("lumin-app dash")
        Text {
            id: label
            anchors.centerIn: parent
            text: Qt.formatDateTime(area.now, "ddd MMM d") + "   " + Qt.formatDateTime(area.now, "h:mm AP")
            color: Kirigami.Theme.textColor
            font.family: "Inter"
            font.pixelSize: 13
            font.weight: Font.Medium
        }
    }
}
