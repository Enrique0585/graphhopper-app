import requests
import urllib.parse

route_url = "https://graphhopper.com/api/1/route?"
key = "0d9dfd9c-db29-483c-9fc6-ed0ab005830d"  # Reemplaza con tu clave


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

        country = json_data["hits"][0].get("country", "")
        state = json_data["hits"][0].get("state", "")

        if state and country:
            new_loc = f"{name}, {state}, {country}"
        elif state:
            new_loc = f"{name}, {country}"
        else:
            new_loc = name

        print(f"Geocoding API URL for {new_loc} (Location Type: {value})\n{url}")
    elif json_status == 400:
        print(f"Status: {json_status} - Bad request. Check API key and location.")
        lat = lng = "null"
        new_loc = location
    elif json_status == 401:
        print(f"Status: {json_status} - Unauthorized. Invalid API key.")
        lat = lng = "null"
        new_loc = location
    else:
        print(f"Status: {json_status} - Unknown error.")
        lat = lng = "null"
        new_loc = location

    return json_status, lat, lng, new_loc


def routing(orig, dest, vehicle, key):
    url = route_url + urllib.parse.urlencode([
        ("key", key),
        ("vehicle", vehicle),
        ("point", f"{orig[1]},{orig[2]}"),
        ("point", f"{dest[1]},{dest[2]}")
    ])

    replydata = requests.get(url)
    json_data = replydata.json()
    json_status = replydata.status_code

    print(f"Routing API Status: {json_status}")
    print(f"Routing API URL:\n{url}")

    if json_status == 200:
        path = json_data["paths"][0]
        print("=================================================")
        print(f"Directions from {orig[3]} to {dest[3]} by {vehicle}")
        print("=================================================")
        print(f"Distance Traveled: {round(path['distance']/1000,1)} km / {round(path['distance']/1609.34,1)} miles")
        print(f"Trip Duration: {path['time']//3600000}:{(path['time']%3600000)//60000:02d}:{(path['time']%60000)//1000:02d}")
        print("=================================================")
        for each in path["instructions"]:
            print(f"{each['text']} ( {round(each['distance']/1000,1)} km / {round(each['distance']/1609.34,1)} miles )")
        print("=================================================")
    elif json_status == 400:
        print(f"Error 400: {json_data.get('message', 'Bad request')}")
    elif json_status == 401:
        print("Error 401: Invalid API key.")
    else:
        print(f"Error {json_status}: {json_data.get('message', 'Unknown error')}")

    return json_status


while True:
    print("+++++++++++++++++++++++++++++++++++++++++++++")
    print("Vehicle profiles available on Graphhopper:")
    print("+++++++++++++++++++++++++++++++++++++++++++++")
    print("car, bike, foot")
    print("+++++++++++++++++++++++++++++++++++++++++++++")
    profile = input("Enter a vehicle profile from the list above: ")
    if profile in ("q", "quit"):
        break

    loc1 = input("Starting Location: ")
    if loc1 in ("q", "quit"):
        break
    orig = geocoding(loc1, key)
    print(orig)

    loc2 = input("Destination: ")
    if loc2 in ("q", "quit"):
        break
    dest = geocoding(loc2, key)
    print(dest)

    routing(orig, dest, profile, key)