// The active app's name in bold, the way a Mac's menu bar starts ("Files  File  Edit  View …").
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager

PlasmoidItem {
    id: root
    preferredRepresentation: compactRepresentation
    TaskManager.TasksModel {
        id: tasks
        filterByScreen: false; filterByVirtualDesktop: true; filterByActivity: true
        groupMode: TaskManager.TasksModel.GroupDisabled
    }
    property string name: "LuminOS"
    function refresh() {
        var i = tasks.activeTask, n = ""
        if (i && i.valid) n = tasks.data(i, TaskManager.AbstractTasksModel.AppName) || tasks.data(i, Qt.DisplayRole) || ""
        name = n.length ? n : "LuminOS"
    }
    Connections { target: tasks
        function onActiveTaskChanged() { root.refresh() }
        function onDataChanged() { root.refresh() }
        function onCountChanged() { root.refresh() } }
    Component.onCompleted: refresh()

    compactRepresentation: Item {
        Layout.minimumWidth: label.implicitWidth + Kirigami.Units.smallSpacing * 2
        Layout.preferredWidth: Layout.minimumWidth
        Layout.fillHeight: true
        Text {
            id: label
            anchors.centerIn: parent
            text: root.name
            color: Kirigami.Theme.textColor
            font.family: "Inter"; font.pixelSize: 13; font.weight: Font.Bold
            elide: Text.ElideRight
            renderType: Text.NativeRendering
        }
    }
}
