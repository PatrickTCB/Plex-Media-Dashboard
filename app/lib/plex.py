import requests
import urllib.parse
import xmltodict
from lib import tmdb

# Callsheet link: callsheet://open/tv/65798/season/8/episode/7
# TMDB link: https://www.themoviedb.org/tv/65798
# Plex link: https://plex.example.net/web/index.html#!/server/1234/details?key=%2Flibrary%2Fmetadata%2F20243

def getMachineIdentifier(plexhost, plextoken) -> str:
    machineResult = requests.get("{}/identity/?X-Plex-Token={}".format(plexhost, plextoken))
    plexDict = xmltodict.parse(machineResult.text)
    return plexDict["MediaContainer"]["@machineIdentifier"]

def links(track, tmid, mediatype, host, token) -> dict:
    serverid = getMachineIdentifier(host, token)
    linkDict = {}
    if "@parentKey" in track.keys():
        linkDict["plex"] = "https://app.plex.tv/web/index.html#!/server/{}/details?key={}&context=source%3Acontent.library~2~7".format(serverid, urllib.parse.quote_plus(track["@parentKey"]))
    else:
        linkDict["plex"] = "https://app.plex.tv/web/index.html#!/server/{}/details?key={}&context=source%3Acontent.library~2~7".format(serverid, urllib.parse.quote_plus(track["@key"]))
    if tmid not in ["", "none"]:
        if mediatype == "tv":
            linkDict["Callsheet"] = "callsheet://open/tv/{}/season/{}/episode/{}".format(tmid, track["@parentIndex"], track["@index"])
        if mediatype == "movie":
            linkDict["Callsheet"] = "callsheet://open/movie/{}".format(tmid)
        if mediatype in ["movie", "tv"]:
            linkDict["The Movie Database"] = "https://www.themoviedb.org/{}/{}".format(mediatype, tmid)
    return linkDict

def isMyPC(track, myuserid):
    mypc = False
    if track["Player"]["@userID"] == myuserid:
        mypc = True
    return mypc

def status(plexhost, plextoken):
    plexAddress = "{}/status/sessions?X-Plex-Token={}".format(plexhost, plextoken) 
    r = requests.get(plexAddress)
    plexInfo = {}
    if r.status_code == 200:
        plexInfo = xmltodict.parse(r.text)
    else:
        plexInfo["status"] = r.status_code
        plexInfo["info"] = r.text
        plexInfo["host"] = plexhost
    return plexInfo

def audio(track, myuserid, host, token) -> dict:
    if track["Player"]["@state"] == "playing" and isMyPC(track, myuserid):
        trackInfo = {
            "icon": "🎵",
            "symbol": ":music.note:",
            "artist": track.get("@grandparentTitle", ""),
            "album": track.get("@parentTitle", ""),
            "song": track.get("@title", ""),
            "links": links(track=track, tmid="", mediatype="music", host=host, token=token)
        }
        if track["@librarySectionTitle"] == "Audio Book":
            trackInfo["icon"] = "📖"
            trackInfo["symbol"] = ":books.vertical.fill:"
        return trackInfo
    else:
        return {}

def video(track, myuserid, host, token, tmdbtoken):
    if track["Player"]["@state"] == "playing" and isMyPC(track, myuserid):
        trackInfo = {
            "icon": "📺",
            "symbol": ":video.fill:",
            "name": "unknown"
        }
        if track["@librarySectionTitle"] == "Movies":
            trackInfo["icon"] = "🎥"
            trackInfo["symbol"] = ":film.fill:"
            trackInfo["name"] = track["@title"]
            trackInfo["mediatype"] = "movie"
            tmdbID = tmdb.id(ratingKey=track["@ratingKey"], query=track["@title"], mediaType="movie", apiKey=tmdbtoken)
            trackInfo["tmdb"] = tmdbID
            trackInfo["links"] = links(track=track, tmid=tmdbID, mediatype="movie", host=host, token=token)
        elif track["@librarySectionTitle"] == "TV Shows":
            trackInfo["name"] = track["@grandparentTitle"]
            trackInfo["mediatype"] = "tv"
            trackInfo["symbol"] = ":tv.fill:"
            trackInfo["episodeName"] = track["@title"]
            trackInfo["seasonName"] = track["@parentTitle"]
            trackInfo["episodeNumber"] = track["@parentIndex"]
            tmdbID = tmdb.id(ratingKey=track["@ratingKey"], query=track["@grandparentTitle"], mediaType="tv", apiKey=tmdbtoken)
            trackInfo["tmdb"] = tmdbID
            trackInfo["links"] = links(track=track, tmid=tmdbID, mediatype="tv", host=host, token=token)
        return trackInfo
    else:
        return {}