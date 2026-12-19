import os

import pandas as pd
import requests

YEAR = 2023
VARIABLES = {
    "B25064_001E": "median_rent",
    "B19013_001E": "median_income",
    "B01002_001E": "median_age",
}
AREAS = [
    {"state": "11", "county": "001", "label": "Washington, DC"},
    {"state": "51", "county": "013", "label": "Arlington, VA"},
]


def fetch_area(area):
    api_key = os.environ.get("CENSUS_API_KEY")
    if not api_key:
        raise SystemExit("Set the CENSUS_API_KEY environment variable first.")

    url = f"https://api.census.gov/data/{YEAR}/acs/acs5"
    params = {
        "get": "NAME," + ",".join(VARIABLES),
        "for": "tract:*",
        "in": f"state:{area['state']} county:{area['county']}",
        "key": api_key,
    }
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    rows = response.json()
    df = pd.DataFrame(rows[1:], columns=rows[0])
    df["area"] = area["label"]
    return df


def main():
    df = pd.concat([fetch_area(a) for a in AREAS], ignore_index=True)
    df = df.rename(columns=VARIABLES)
    for col in VARIABLES.values():
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df.loc[df[col] < 0, col] = None  # the Census uses negative codes for missing data
    df = df.dropna(subset=["median_rent"])

    os.makedirs("data", exist_ok=True)
    df.to_csv("data/tracts.csv", index=False)
    print(f"Saved {len(df)} tracts to data/tracts.csv")


if __name__ == "__main__":
    main()