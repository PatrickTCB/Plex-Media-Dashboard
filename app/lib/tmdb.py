import json
import requests
import urllib.parse
from lib import db

def websearch(query, mediaType, apiKey) -> dict:
    headers = {
        "Authorization": "Bearer {}".format(apiKey)
    }
    url = "https://api.themoviedb.org/3/search/{}?query={}".format(mediaType, urllib.parse.quote_plus(query))
    r = requests.get(url, headers=headers)
    if r.status_code == 200:
        return r.json()
    else:
        return {}

def id(ratingKey, query, mediaType, apiKey) -> str:
    dbName = "/db/tmdb.db"
    tableName = "KeyExchange"
    tableColumns = ["PlexRatingKey", "tmdbID"]
    possibleTitleKeys = ["name", "original_name", "title", "original_title"]
    db.create(dbname=dbName, useExisting=True)
    db.table(dbname=dbName, tableName=tableName, tableColumns=tableColumns)
    q = "SELECT * FROM {tableName} WHERE tmdbID = ? LIMIT 1".format(tableName=tableName)
    t = (ratingKey,)
    r = db.select(dbname=dbName, query=q, datatuple=t, tableName=tableName)
    if len(r) > 0:
        return r[0]["tmdbID"]
    else:
        print("{} wasn't in the DB yet. Trying to fetch it from TMDB.".format(ratingKey))
        wr = websearch(query=query, mediaType=mediaType, apiKey=apiKey)
        resultID = "none"
        if "results" in wr.keys():
            #print("{}".format(json.dumps(wr)))
            if len(wr["results"]) > 1:
                for result in wr["results"]:
                    for titleKey in possibleTitleKeys:
                        if titleKey in result.keys():
                            if result[titleKey] == query:
                                resultID =  result["id"]
                                break
                    if resultID != "none":
                        break
            else:
                result = wr["results"][0]
                resultID = result["id"]
        q = "INSERT INTO {tableName} VALUES(?,?)".format(tableName=tableName)
        t = (ratingKey,resultID)
        db.insert(dbname=dbName, query=q, datatuple=t, tableName=tableName)
        print("Adding {} into the DB for {}".format(resultID, ratingKey))
        return resultID