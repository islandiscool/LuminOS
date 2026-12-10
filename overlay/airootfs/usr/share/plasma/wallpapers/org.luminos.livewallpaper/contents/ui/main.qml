/*
 * LuminOS Live Wallpaper: paste any link.
 *  - a video file (.mp4 .webm .mkv .mov) plays looped, muted by default
 *  - a YouTube link is turned into a looping, muted, chrome-free embed
 *  - anything else (a web page, a shader toy, a weather site, an HTML file) is shown live
 */
import QtQuick
import QtWebEngine
import QtMultimedia
import org.kde.plasma.plasmoid

WallpaperItem {
    id: root

    readonly property string link: (root.configuration.Url || "").trim()
    readonly property bool muted: root.configuration.Muted
    readonly property bool isVideo: /\.(mp4|webm|mkv|mov|m4v|ogv)(\?.*)?$/i.test(link)
    readonly property bool isImage: /\.(jpe?g|png|webp|gif|avif)(\?.*)?$/i.test(link)
    readonly property string youtubeId: {
        const m = link.match(/(?:youtube\.com\/(?:watch\?v=|embed\/|shorts\/)|youtu\.be\/)([A-Za-z0-9_-]{6,})/)
        return m ? m[1] : ""
    }
    readonly property string pageUrl: youtubeId
        ? "https://www.youtube.com/embed/" + youtubeId + "?autoplay=1&mute=" + (muted ? 1 : 0) + "&loop=1&playlist=" + youtubeId + "&controls=0&modestbranding=1&playsinline=1"
        : link

    Rectangle { anchors.fill: parent; color: "#05060f" }

    Image {
        anchors.fill: parent
        visible: root.isImage
        source: root.isImage ? root.link : ""
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
        cache: false
    }

    Video {
        id: video
        anchors.fill: parent
        visible: root.isVideo
        source: root.isVideo ? root.link : ""
        fillMode: VideoOutput.PreserveAspectCrop
        loops: MediaPlayer.Infinite
        muted: root.muted
        autoPlay: true
    }

    Loader {
        anchors.fill: parent
        active: !root.isVideo && !root.isImage && root.link.length > 0
        sourceComponent: WebEngineView {
            url: root.pageUrl
            zoomFactor: root.configuration.Zoom
            backgroundColor: "#05060f"
            audioMuted: root.muted
            settings.playbackRequiresUserGesture: false
            settings.showScrollBars: false
            settings.javascriptCanOpenWindows: false
            onNewWindowRequested: function(request) { request.action = WebEngineNewWindowRequest.IgnoreRequest }
            onFeaturePermissionRequested: function(origin, feature) { grantFeaturePermission(origin, feature, false) }
            profile: WebEngineProfile { offTheRecord: true; httpUserAgent: "Mozilla/5.0 (X11; Linux x86_64) LuminOS LiveWallpaper" }
        }
    }
}
