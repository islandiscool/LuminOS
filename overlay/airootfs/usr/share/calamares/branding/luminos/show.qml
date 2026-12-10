import QtQuick 2.0
import calamares.slideshow 1.0
Presentation {
    id: presentation
    Timer { interval: 5000; running: true; repeat: true; onTriggered: presentation.goToNextSlide() }
    Slide { Text { anchors.centerIn: parent; text: "Welcome to LuminOS"; font.pixelSize: 36; color: "#ffffff" } }
    Slide { Text { anchors.centerIn: parent; text: "Lumix — your assistant, built in"; font.pixelSize: 30; color: "#cfd3ef" } }
    Slide { Text { anchors.centerIn: parent; text: "Private & secure by default"; font.pixelSize: 30; color: "#cfd3ef" } }
}
