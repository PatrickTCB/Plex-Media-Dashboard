import curlify
import json
import requests

def stringToFile(fileName, contentsRaw):
    contents = str(contentsRaw)
    with open(fileName, "w+") as output_file:
        output_file.write(contents)
        output_file.close()

def fileToString(fileName) -> str:
    fileContents = ""
    with open(fileName, 'r') as myfile:
        fileContents = myfile.read()
    return str(fileContents)

def webget(url, headers={}, params={}, printMe=False, ignoreErrors=False, session=None) -> requests.Response:
    if printMe:
        print("Trying: {}".format(url))
    if session == None:
        s = requests.Session()
    else:
        s = session
    for k in headers.keys():
        s.headers[k] = headers[k]
    
    if params == {}:
        result = s.get(url)
    else:
        result = s.get(url, params=params)
    if printMe:
        print(str(result.text))
    if result.status_code > 199 and result.status_code < 300:
        return result
    else:
        if ignoreErrors:
            return requests.Response()
        print("Error when retrieving info from {}".format(url))
        print("Status: " + str(result.status_code))
        responseName = "error-{}{}.json".format(result.status_code, str(url.replace("https:", "")).replace("/", "."))
        try:
            responseDict = json.loads(result.text)
            responseDict["path"] = url
            responseDict["responseHeaders"] = dict(result.headers)
            try:
                import curlify
                requestSent = result.request
                responseDict["curl"] = curlify.to_curl(requestSent)
            except:
                print("Couldn't add curl version of request to error dict\nInstall curlify if you want that to work.")
            stringToFile(responseName, json.dumps(responseDict, default=str))
        except:
            output = {}
            output["headers"] = dict(result.headers)
            output["text"] = result.text
            try:
                import curlify
                requestSent = result.request
                output["curl"] = curlify.to_curl(requestSent)
            except:
                print("Couldn't add curl version of request to error dict\nInstall curlify if you want that to work.")
            stringToFile(responseName, json.dumps(output, default=str))
        print("Error response saved to {}".format(responseName))
        return requests.Response()