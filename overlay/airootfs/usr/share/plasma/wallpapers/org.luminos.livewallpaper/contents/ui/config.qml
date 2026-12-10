import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    id: page
    property alias cfg_Url: urlField.text
    property alias cfg_Muted: mutedBox.checked
    property alias cfg_Zoom: zoom.value

    QQC2.TextField {
        id: urlField
        Kirigami.FormData.label: "Link:"
        Layout.fillWidth: true
        Layout.minimumWidth: Kirigami.Units.gridUnit * 24
        placeholderText: "Paste a web page, video or YouTube link"
    }
    QQC2.Label {
        Layout.maximumWidth: Kirigami.Units.gridUnit * 24
        wrapMode: Text.WordWrap
        opacity: 0.7
        text: "Works with web pages, .mp4/.webm videos, YouTube links, images and local files (file:///…). Pages cannot open pop-ups or ask for your camera, microphone or location."
    }
    QQC2.CheckBox { id: mutedBox; Kirigami.FormData.label: "Sound:"; text: "Mute the wallpaper" }
    QQC2.SpinBox {
        id: zoomBox
        Kirigami.FormData.label: "Page zoom (%):"
        from: 25; to: 300; stepSize: 5
        value: Math.round(zoom.value * 100)
        onValueModified: zoom.value = value / 100
    }
    QtObject { id: zoom; property real value: 1.0 }
}
