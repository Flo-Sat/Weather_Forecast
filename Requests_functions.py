from dotenv import dotenv_values
import time
from datetime import datetime, timedelta, timezone
import requests
import pandas as pd


def query_forecast(config):
    weather_url = config["API_KEY_FORECAST"]
    response = requests.get(weather_url)
    response.json()

    forecast = response.json()["hourly"]
    print(forecast.keys())
    time=forecast["time"]
    temp=forecast["temperature_2m"]
    rain=forecast["rain"]
    return(pd.DataFrame({   
        "time": time,
        "temp": temp,
        "rain": rain
        }).set_index("time"))

def to_utc_str(dt):
    """RFC3339 UTC timestamp ('...Z'). Naive datetimes are assumed to be UTC."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def construct_url (root, first, last, parameter):
    return f"{root}&parameterId={parameter}&datetime={to_utc_str(first)}/{to_utc_str(last)}"


def query_station(config):
    timestamp = datetime.now().isoformat(timespec="seconds")
    api_url =f"{config["API_KEY_STATION_KOLDING"]}&datetime={timestamp}%2B02:00/.."
    response = requests.get(api_url)
    return(process_station(response))


def ranges(start, end, step=timedelta(days=7)):
    """Yield (chunk_start, chunk_end) tuples covering [start, end]."""
    current = start
    while current < end:
        chunk_end = min(current + step, end)
        yield current, chunk_end
        current = chunk_end


def fetch_station_range(config, start, end):
    """Query every parameter of the station between start and end, one column per parameter."""
    parameter_ids = config["PARAMETERS"].split(", ")
    responses = [
        process_station(requests.get(construct_url(
            config["API_KEY_STATION_KOLDING"], start, end, parameter)))
        for parameter in parameter_ids]
    return pd.concat(responses, axis=1)


def process_station(response):
    rows_dict = {}
    for feature in response.json()["features"]:
        properties = feature["properties"]
        rows_dict.setdefault(properties["observed"], {})[properties["parameterId"]] = properties["value"]
    return pd.DataFrame.from_dict(rows_dict, orient="index")
