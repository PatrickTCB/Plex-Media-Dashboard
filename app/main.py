import tomllib

from lib import etc, plex

from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

def media(plexhost, plextoken, myuserid, tmdbtoken) -> dict:
    p = plex.status(plexhost=plexhost, plextoken=plextoken)
    if "status" in p.keys():
        print("Status: {}\n{}".format(p["status"], p["info"]))
        return {}
    o = {}
    mediaDict = {}
    mediahtml = []
    if p["MediaContainer"]["@size"] == "1":
        if "Track" in p["MediaContainer"].keys():
            audioInfo = plex.audio(p["MediaContainer"]["Track"], myuserid, plexhost, plextoken)
            if len(audioInfo.keys()) > 0:
                o["AudioInfo"] = [audioInfo]
        if "Video" in p["MediaContainer"].keys():
            videoInfo = plex.video(p["MediaContainer"]["Video"], myuserid, plexhost, plextoken, tmdbtoken)
            if len(videoInfo.keys()) > 0:
                o["VideoInfo"] = [videoInfo]
    else:
        if "Track" in p["MediaContainer"]:
            audioInfo = []
            if isinstance(p["MediaContainer"]["Track"], list):
                for track in p["MediaContainer"]["Track"]:
                    aInfo = plex.audio(track, myuserid, plexhost, plextoken)
                    if len(aInfo.keys()) > 0:
                        audioInfo.append(aInfo)
            else:
                track = p["MediaContainer"]["Track"]
                aInfo = plex.audio(track, myuserid, plexhost, plextoken)
                if len(aInfo.keys()) > 0:
                    audioInfo.append(aInfo)
            if len(audioInfo) > 0:
                o["AudioInfo"] = audioInfo
        if "Video" in p["MediaContainer"]:
            videoInfo = []
            if isinstance(p["MediaContainer"]["Video"], list):
                for track in p["MediaContainer"]["Video"]:
                    vInfo = plex.video(track, myuserid, plexhost, plextoken, tmdbtoken)
                    if len(vInfo.keys()) > 0:
                        videoInfo.append(vInfo)
            else:
                track = p["MediaContainer"]["Video"]
                vInfo = plex.video(track, myuserid, plexhost, plextoken, tmdbtoken)
                if len(vInfo.keys()) > 0:
                    videoInfo.append(vInfo)
            if len(videoInfo) > 0:
                o["VideoInfo"] = videoInfo
    mediaDict["icon"] = "🛋️"
    #print("{}".format(json.dumps(o)))
    if "AudioInfo" in o.keys() and "VideoInfo" not in o.keys():
        mediaDict["icon"] = o["AudioInfo"][0].get("icon", "🛋️")
    elif "AudioInfo" not in o.keys() and "VideoInfo" in o.keys():
        if len(o["VideoInfo"]) > 1:
            mediaDict["icon"] = "📼"
        else:
            mediaDict["icon"] = o["VideoInfo"][0]["icon"]
    if "AudioInfo" in o.keys():
        for track in o["AudioInfo"]:
            if len(track.keys()) > 0:
                htmlContent = "<p>{} by {} on {}<br />(<a href=\"{}\" target=\"_blank\">Plex</a>)</p>".format(track["song"], track["artist"], track["album"], track["links"]["plex"])
                mediahtml.append(htmlContent)
    if "VideoInfo" in o.keys():
        videoMediaTypes = []
        for track in o["VideoInfo"]:
            if len(track.keys()) > 0:
                videoMediaTypes.append(track["mediatype"])
                if track["mediatype"] == "tv":
                    htmlContent = "<p>{} - {}".format(track["episodeName"], track["name"])
                    for link in track["links"].keys():
                        htmlContent = "{}<br />(<a href=\"{}\" target=\"_blank\">{}</a>)".format(htmlContent, track["links"][link], link)
                    htmlContent = "{}</p>".format(htmlContent)
                    mediahtml.append(htmlContent)
                else:
                    htmlContent = "<p>{}".format(track["name"])
                    for link in track["links"].keys():
                        htmlContent = "{}<br />(<a href=\"{}\" target=\"_blank\">{}</a>)".format(htmlContent, track["links"][link], link)
                    htmlContent = "{}</p>".format(htmlContent)
                    mediahtml.append(htmlContent)
        if len(set(videoMediaTypes)) == 1:
            if videoMediaTypes[0] == "tv":
                mediaDict["icon"] = "📺"
            elif videoMediaTypes[0] == "movie":
                mediaDict["icon"] = "🎥"
    mediaDict["html"] = mediahtml
    mediaDict["status"] = o
    return mediaDict

app = FastAPI()

@app.get("/manifest.json")
def read_manifest():
    # Load configs
    confstring = etc.fileToString("conf.toml")
    conf = tomllib.loads(confstring)["site"]
    manifest = {
        "name": conf["title"],
        "icons": [
            {
            "src": "/images/icon.png",
            "type": "image/png",
            "purpose": "any"
            }
        ],
        "start_url": "/",
        "display": "standalone",
        "scope": conf["hostname"]
    }
    return manifest

@app.get("/json")
def read_json():
    # Load configs
    confstring = etc.fileToString("conf.toml")
    conf = tomllib.loads(confstring)
    now = datetime.now(tz=ZoneInfo(conf["plex"]["timezone"]))
    nowString = now.strftime("%a %d %b %H:%M")
    print("{}: Building json output for plex status".format(nowString))
    d = media(plexhost=conf["plex"]["host"], plextoken=conf["plex"]["token"], myuserid=conf["plex"]["myuserid"], tmdbtoken=conf["tmdb"]["token"])
    o = {"playing": False}
    if "status" in d:
        if len(d["status"].keys()) > 0:
            o["playing"] = True
            for k in d["status"].keys():
                o[k] = d["status"][k]
    return o

@app.get("/")
def read_root():
    # Load configs
    confstring = etc.fileToString("conf.toml")
    conf = tomllib.loads(confstring)
    now = datetime.now(tz=ZoneInfo(conf["plex"]["timezone"]))
    nowString = now.strftime("%a %d %b %H:%M")
    print("{}: Building HTML page for plex status".format(nowString))
    d = media(plexhost=conf["plex"]["host"], plextoken=conf["plex"]["token"], myuserid=conf["plex"]["myuserid"], tmdbtoken=conf["tmdb"]["token"])
    html1 = etc.fileToString("index1.html")
    html2 = etc.fileToString("index2.html")
    
    icon = d["icon"]
    header = "Plex Media Status"
    html = "{part1}<span style=\"font-size: 38px;\">{icon}</span></div><div class=\"content\"><div class=\"inner\">{mediaInfo}<button onClick=\"window.location.reload();\">Refresh Page</button>{part2}".format(part1=html1, part2=html2, icon=icon, header=header, mediaInfo="".join(d["html"]))
    print("=====")
    return HTMLResponse(content=html, status_code=200)