import requests
import urllib.parse

route_url = "https://graphhopper.com/api/1/route?"
key = "0d9dfd9c-db29-483c-9fc6-ed0ab005830d"  # Reemplaza con tu clave de Graphhopper


def geocoding(location, key):
    geocode_url = "https://graphhopper.com/api/1/geocode?"
    url = geocode_url + urllib.parse.urlencode({"q": location, "limit": "1", "key": key})

    replydata = requests.get(url)
    json_data = replydata.json()
    json_status = replydata.status_code

    if json_status == 200:
        lat = json_data["hits"][0]["point"]["lat"]
        lng = json_data["hits"][0]["point"]["lng"]
        name = json_data["hits"][0]["name"]
        value = json_data["hits"][0]["osm_value"]

        if "country" in json_data["hits"][0]:
            country = json_data["hits"][0]["country"]
        else:
            country = ""

        if "state" in json_data["hits"][0]:
            state = json_data["hits"][0]["state"]
        else:
            state = ""

        if len(state) != 0 and len(country) != 0:
            new_loc = name + ", " + state + ", " + country
        elif len(state) != 0:
            new_loc = name + ", " + country
        else:
            new_loc = name

        print("Geocoding API URL for " + new_loc + " (Location Type: " + value + ")\n" + url)
    elif json_status == 400:
        print("=================================================")
        print("Status: " + str(json_status) + " - Bad request. Check your API key and location.")
        print("=================================================")
        lat = "null"
        lng = "null"
        new_loc = location
    elif json_status == 401:
        print("=================================================")
        print("Status: " + str(json_status) + " - Unauthorized. Invalid API key.")
        print("=================================================")
        lat = "null"
        lng = "null"
        new_loc = location
    else:
        print("=================================================")
        print("Status: " + str(json_status) + " - Unknown error.")
        print("=================================================")
        lat = "null"
        lng = "null"
        new_loc = location

    return json_status, lat, lng, new_loc


def routing(orig, dest, vehicle):
    # orig y dest son tuplas: (status, lat, lng, new_loc)
    url = route_url + urllib.parse.urlencode([
        ("key", key),
        ("vehicle", vehicle),
        ("point", f"{orig[1]},{orig[2]}"),
        ("point", f"{dest[1]},{dest[2]}")
    ])

    replydata = requests.get(url)
    json_data = replydata.json()
    json_status = replydata.status_code

    print("Routing API Status: " + str(json_status))
    print("Routing API URL:\n" + url)

    if json_status == 200:
        print("=================================================")
        print("Directions from " + orig[3] + " to " + dest[3] + " by " + vehicle)
        print("=================================================")
        print("Distance Traveled: " + str(round(json_data["paths"][0]["distance"] / 1000, 1)) + " km / "
              + str(round(json_data["paths"][0]["distance"] / 1609.34, 1)) + " miles")
        print("Trip Duration: " + str(json_data["paths"][0]["time"] // 3600000) + ":"
              + str((json_data["paths"][0]["time"] % 3600000) // 60000).zfill(2) + ":"
              + str((json_data["paths"][0]["time"] % 60000) // 1000).zfill(2))
        print("=================================================")
        for each in json_data["paths"][0]["instructions"]:
            print(each["text"] + " ( " + str(round(each["distance"] / 1000, 1)) + " km / "
                  + str(round(each["distance"] / 1609.34, 1)) + " miles )")
        print("=================================================")
    elif json_status == 400:
        print("Error 400: " + str(json_data.get("message", "Bad request")))
    elif json_status == 401:
        print("Error 401: Invalid API key.")
    else:
        print("Error " + str(json_status) + ": " + str(json_data.get("message", "Unknown error")))

    return json_status


while True:
    print("+++++++++++++++++++++++++++++++++++++++++++++")
    print("Vehicle profiles available on Graphhopper:")
    print("+++++++++++++++++++++++++++++++++++++++++++++")
    print("car, bike, foot")
    print("+++++++++++++++++++++++++++++++++++++++++++++")
    profile = input("Enter a vehicle profile from the list above: ")
    if profile == "q" or profile == "quit":
        break

    loc1 = input("Starting Location: ")
    if loc1 == "quit" or loc1 == "q":
        break
    orig = geocoding(loc1, key)
    print(orig)

    loc2 = input("Destination: ")
    if loc2 == "quit" or loc2 == "q":
        break
    dest = geocoding(loc2, key)
    print(dest)

    routing(orig, dest, profile)