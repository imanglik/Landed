import io
import time

import numpy as np
import pandas as pd
import requests

HEADERS = {"User-Agent": "landed-portfolio-project"}
GAZETTEER_URL = (
    "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/"
    "2023_Gazetteer/2023_gaz_tracts_{state}.txt"
)
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
BBOX = "38.79,-77.18,39.00,-76.90"  # south, west, north, east: DC and Arlington
RADIUS_METERS = 800  # about a 10-minute walk
MAX_ATTEMPTS = 5
NEIGHBORHOOD_FILTER = '["place"~"^(neighbourhood|suburb|quarter)$"]'

CATEGORIES = {
    "nightlife": '["amenity"~"^(bar|pub|nightclub)$"]',
    "restaurants": '["amenity"~"^(restaurant|cafe)$"]',
    "grocery": '["shop"="supermarket"]',
    "metro": '["railway"="station"]["station"="subway"]',
}


def load_tract_centers(states):
    """Get the latitude and longitude of the middle of every tract."""
    frames = []
    for state in states:
        response = requests.get(GAZETTEER_URL.format(state=state), headers=HEADERS, timeout=60)
        response.raise_for_status()
        frame = pd.read_csv(io.StringIO(response.text), sep="\t", dtype={"GEOID": str})
        frame.columns = frame.columns.str.strip()
        frames.append(frame[["GEOID", "INTPTLAT", "INTPTLONG"]])
    centers = pd.concat(frames, ignore_index=True)
    return centers.rename(columns={"GEOID": "geoid", "INTPTLAT": "lat", "INTPTLONG": "lon"})


def run_query(query):
    """Send a query to OpenStreetMap, retrying if the server is busy."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = requests.post(
                OVERPASS_URL, data={"data": query}, headers=HEADERS, timeout=120
            )
            response.raise_for_status()
            return response.json()["elements"]
        except (requests.RequestException, ValueError) as error:
            if attempt == MAX_ATTEMPTS:
                raise SystemExit(f"OpenStreetMap is still busy after {MAX_ATTEMPTS} tries: {error}")
            wait = 15 * attempt
            print(f"  OpenStreetMap is busy, retrying in {wait} seconds...")
            time.sleep(wait)


def fetch_places(tag_filter):
    """Ask OpenStreetMap for every place matching a tag. Returns lat/lon pairs."""
    query = f"[out:json][timeout:90];nwr{tag_filter}({BBOX});out center;"
    points = []
    for element in run_query(query):
        location = element if "lat" in element else element.get("center")
        if location:
            points.append((location["lat"], location["lon"]))
    return np.array(points).reshape(-1, 2)


def fetch_neighborhood_labels():
    """Get the name and location of every neighborhood OpenStreetMap knows about."""
    query = f"[out:json][timeout:90];node{NEIGHBORHOOD_FILTER}({BBOX});out;"
    labels = [
        {"neighborhood": element["tags"]["name"], "lat": element["lat"], "lon": element["lon"]}
        for element in run_query(query)
        if element.get("tags", {}).get("name")
    ]
    return pd.DataFrame(labels, columns=["neighborhood", "lat", "lon"])


def distances_in_meters(tracts, points):
    """Distance from every tract center to every point (rows are tracts)."""
    lat1 = np.radians(tracts["lat"].to_numpy())[:, None]
    lon1 = np.radians(tracts["lon"].to_numpy())[:, None]
    lat2 = np.radians(points[:, 0])[None, :]
    lon2 = np.radians(points[:, 1])[None, :]
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371000 * np.arcsin(np.sqrt(a))


def count_nearby(tracts, points):
    """For each tract, count the places within RADIUS_METERS of its center."""
    if len(points) == 0:
        return np.zeros(len(tracts), dtype=int)
    return (distances_in_meters(tracts, points) <= RADIUS_METERS).sum(axis=1)


def nearest_neighborhood(tracts, labels):
    """For each tract, find the name of the closest neighborhood label."""
    if labels.empty:
        return ["Unknown"] * len(tracts)
    distances = distances_in_meters(tracts, labels[["lat", "lon"]].to_numpy())
    return labels["neighborhood"].to_numpy()[distances.argmin(axis=1)]


def main():
    tracts = pd.read_csv("data/tracts.csv", dtype={"state": str, "county": str, "tract": str})
    tracts["geoid"] = (
        tracts["state"].str.zfill(2) + tracts["county"].str.zfill(3) + tracts["tract"].str.zfill(6)
    )

    centers = load_tract_centers(sorted(tracts["state"].str.zfill(2).unique()))
    tracts = tracts.merge(centers, on="geoid", how="left")
    missing = tracts["lat"].isna().sum()
    if missing:
        print(f"Warning: {missing} tracts had no location and were dropped")
        tracts = tracts.dropna(subset=["lat"])

    for name, tag_filter in CATEGORIES.items():
        points = fetch_places(tag_filter)
        tracts[name] = count_nearby(tracts, points)
        print(f"{name}: found {len(points)} places")

    labels = fetch_neighborhood_labels()
    tracts["neighborhood"] = nearest_neighborhood(tracts, labels)
    print(f"neighborhoods: found {len(labels)} names")

    tracts.to_csv("data/areas.csv", index=False)
    print(f"Saved {len(tracts)} areas to data/areas.csv")


if __name__ == "__main__":
    main()