import requests

API_BASE_URL = "http://localhost:8000/api"

def get_events():
    response = requests.get(f"{API_BASE_URL}/events/", timeout=5)
    response.raise_for_status()
    return response.json().get("events", [])

def get_live_earthquakes():
    response = requests.get(f"{API_BASE_URL}/earthquakes/live/", timeout=15)
    response.raise_for_status()
    return response.json().get("earthquakes", [])