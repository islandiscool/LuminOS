import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_Url: urlField.text
    property int cfg_RefreshMinutes
    property real cfg_Zoom
    property alias cfg_Glass: glassBox.checked

    Kirigami.FormLayout {
        QQC2.TextField {
            id: urlField
            Kirigami.FormData.label: "Link:"
            Layout.minimumWidth: Kirigami.Units.gridUnit * 22
            placeholderText: "Any web page, dashboard, clock, feed…"
        }
        QQC2.SpinBox {
            Kirigami.FormData.label: "Zoom (%):"
            from: 25; to: 300; stepSize: 5
            value: Math.round(cfg_Zoom * 100)
            onValueModified: cfg_Zoom = value / 100
        }
        QQC2.SpinBox {
            Kirigami.FormData.label: "Refresh every (minutes, 0 = never):"
            from: 0; to: 1440
            value: cfg_RefreshMinutes
            onValueModified: cfg_RefreshMinutes = value
        }
        QQC2.CheckBox { id: glassBox; Kirigami.FormData.label: "Look:"; text: "Frosted glass background" }
    }
}
