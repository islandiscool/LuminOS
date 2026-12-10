import QtQuick
import QtQuick.Layouts
import QtWebEngine
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation
    Plasmoid.backgroundHints: Plasmoid.configuration.Glass
        ? PlasmaCore.Types.DefaultBackground | PlasmaCore.Types.ConfigurableBackground
        : PlasmaCore.Types.NoBackground

    fullRepresentation: Item {
        Layout.preferredWidth: Kirigami.Units.gridUnit * 20
        Layout.preferredHeight: Kirigami.Units.gridUnit * 14
        Layout.minimumWidth: Kirigami.Units.gridUnit * 6
        Layout.minimumHeight: Kirigami.Units.gridUnit * 4

        WebEngineView {
            id: web
            anchors.fill: parent
            url: Plasmoid.configuration.Url
            zoomFactor: Plasmoid.configuration.Zoom
            backgroundColor: "transparent"
            settings.showScrollBars: false
            onNewWindowRequested: function(request) { Qt.openUrlExternally(request.requestedUrl) }
            onFeaturePermissionRequested: function(origin, feature) { grantFeaturePermission(origin, feature, false) }
            profile: WebEngineProfile { storageName: "luminos-webwidget"; offTheRecord: false }
        }
        Timer {
            interval: Math.max(1, Plasmoid.configuration.RefreshMinutes) * 60000
            running: Plasmoid.configuration.RefreshMinutes > 0
            repeat: true
            onTriggered: web.reload()
        }
    }
}
