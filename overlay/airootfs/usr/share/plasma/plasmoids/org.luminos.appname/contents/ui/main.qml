// The active app's name in bold, the way a Mac's menu bar starts ("Files  File  Edit  View …").
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager

PlasmoidItem {
    id: root
    preferredRepresentation: compactRepresentation
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground

    compactRepresentation: Item {
        id: box
        property string name: "LuminOS"
        Layout.minimumWidth: label.implicitWidth + 8
        Layout.preferredWidth: label.implicitWidth + 8
        Layout.fillHeight: true
        TaskManager.TasksModel {
            id: tasks
            filterByVirtualDesktop: true
            filterByActivity: true
            onActiveTaskChanged: box.refresh()
            onDataChanged: box.refresh()
            onCountChanged: box.refresh()
        }
        function refresh() {
            var i = tasks.activeTask, n = ""
            if (i && i.valid) n = String(tasks.data(i, TaskManager.AbstractTasksModel.AppName) || tasks.data(i, Qt.DisplayRole) || "")
            box.name = n.length ? n : "LuminOS"
        }
        Component.onCompleted: refresh()
        Text {
            id: label
            anchors.centerIn: parent
            text: box.name
            color: Kirigami.Theme.textColor
            font.family: "Inter"
            font.pixelSize: 13
            font.weight: Font.Bold
        }
    }
}
