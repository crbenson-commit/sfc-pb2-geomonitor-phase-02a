"""GeoMonitor CLI — Phase I entry point."""

import sys

import requests.exceptions
from usgs_client import fetch_earthquakes
from api_client import get_events, get_live_earthquakes
from earthquake import (
    parse_earthquake,
    filter_by_magnitude,
    filter_by_keyword,
    filter_by_time,
    sort_earthquakes,
)
from display import (
    format_significant_earthquake,
    display_earthquakes,
    display_summary,
)


def parse_args(args):
    """Parse command-line arguments into an options dict.

    Supported flags:
        --magnitude FLOAT   Minimum magnitude filter
        --keyword STRING    Filter by place keyword
        --hours INT         Only show earthquakes from last N hours
        --period STRING     Time period for USGS query (hour/day/week/month)
        --sort STRING       Sort key (magnitude or time)
        --significant       Show significant quakes (M >= 4.5) with extra detail
    """
    options = {
        "time_period": "day",
        "min_magnitude": None,
        "keyword": None,
        "hours": None,
        "sort_by": "magnitude",
        "significant": False,
    }

    i = 0
    while i < len(args):
        if args[i] == "--magnitude" and i + 1 < len(args):
            options["min_magnitude"] = float(args[i + 1])
            i += 2
        elif args[i] == "--keyword" and i + 1 < len(args):
            options["keyword"] = args[i + 1]
            i += 2
        elif args[i] == "--hours" and i + 1 < len(args):
            options["hours"] = int(args[i + 1])
            i += 2
        elif args[i] == "--period" and i + 1 < len(args):
            options["time_period"] = args[i + 1]
            i += 2
        elif args[i] == "--sort" and i + 1 < len(args):
            options["sort_by"] = args[i + 1]
            i += 2
        elif args[i] == "--significant":
            options["significant"] = True
            if options["min_magnitude"] is None:
                options["min_magnitude"] = 4.5
            i += 1
        else:
            i += 1

    return options


def run(args=None):
    """Main application flow: fetch, transform, display.

    Args:
        args: List of CLI arguments (defaults to sys.argv[1:]).
    """
    if args is None:
        args = sys.argv[1:]

    options = parse_args(args)

    print("GeoMonitor — Earthquake Tracker")
    print("=" * 40)

    # --- Request Layer ---
    try:
        
        raw_features = fetch_earthquakes( # Actually calling USGS API directly
            time_period=options["time_period"],
            min_magnitude=options["min_magnitude"],
        )
        

    # if trying to utilize a local database instead of the USGS API, uncomment this and comment out lines 86-90 above.
    # This will need also the parsing to be local as well, as the current parse_earthquake function is designed for the USGS API response format.
    
        #raw_features = get_events() # Used to indirectly call USGS API
  
    
    except requests.exceptions.Timeout:
        print("\nThe USGS API timed out. Try again in a moment.")
        return
    except requests.exceptions.ConnectionError:
        print("\nCould not connect to the USGS API. Check your internet connection.")
        return
    except requests.exceptions.HTTPError as e:
        print(f"\nThe USGS API returned an error: {e}")
        return

    # --- Transform Layer ---

    # Uncomment line below to utilize USGS API direcltly.
    quakes = [parse_earthquake(f) for f in raw_features]

    # Uncomment line below to utilize local database instead of USGS API.
    # quakes = [f for f in raw_features]

    if options["keyword"]:
        quakes = filter_by_keyword(quakes, options["keyword"])

    if options["hours"]:
        quakes = filter_by_time(quakes, options["hours"])

    if options["significant"]:
        quakes = filter_by_magnitude(quakes, 4.5)

    if options["min_magnitude"] is not None:
        quakes = filter_by_magnitude(quakes, options["min_magnitude"])

    quakes = sort_earthquakes(quakes, key=options["sort_by"], reverse=True)

    # --- Display Layer ---
    if options["significant"]:
        display_earthquakes(quakes, formatter=format_significant_earthquake)
    else:
        display_earthquakes(quakes)
    
    display_summary(quakes)

if __name__ == "__main__":
    run()
