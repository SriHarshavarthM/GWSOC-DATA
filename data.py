*MULTIPLE_GRAPH with timeline code along with matplotLib*











import requests

import matplotlib.pyplot as plt

from datetime import datetime, timedelta

import pandas as pd

import numpy as np



def fetch_all_catalogs():

    """Fetch available catalogs from GWOSC"""

    try:

        response = requests.get("https://gwosc.org/eventapi/json/")

        data = response.json()

        

        # The API structure might have changed, let's explore what's available

        print("Available keys in API response:", list(data.keys()))

        

        # Try different possible keys for catalogs

        if 'datasets' in data:

            return list(data['datasets'].keys())

        elif 'catalogs' in data:

            return list(data['catalogs'].keys())

        else:

            # If the structure is different, let's manually define known catalogs

            known_catalogs = [

                "GWTC-1-confident",

                "GWTC-2.1-confident", 

                "GWTC-3-confident",

                "GWTC-2.1-marginal",

                "GWTC-3-marginal",

                "LVK-0-confident",

                "LVK-0-marginal"

            ]

            print("Using known catalogs as API structure changed")

            return known_catalogs

            

    except Exception as e:

        print(f"Error fetching catalogs: {e}")

        # Return known catalogs as fallback

        known_catalogs = [

            "GWTC-1-confident",

            "GWTC-2.1-confident", 

            "GWTC-3-confident",

            "GWTC-2.1-marginal",

            "GWTC-3-marginal",

            "LVK-0-confident",

            "LVK-0-marginal"

        ]

        return known_catalogs



def fetch_catalog_events(catalog_name):

    """Fetch events from a specific catalog"""

    try:

        url = f"https://gwosc.org/eventapi/json/{catalog_name}"

        print(f"Fetching data from {catalog_name}...")

        response = requests.get(url)

        

        if response.status_code != 200:

            print(f"Error: Could not fetch {catalog_name} (Status: {response.status_code})")

            return []

            

        data = response.json()

        

        # Check if events exist in the response

        if 'events' not in data:

            print(f"No events found in {catalog_name}")

            return []

        

        events = []

        gps_epoch = datetime(1980, 1, 6)

        

        for event_name, event_data in data['events'].items():

            try:

                time_gps = float(event_data['GPS'])

                event_time = gps_epoch + timedelta(seconds=time_gps)

                

                events.append({

                    'name': event_name,

                    'common_name': event_data.get('commonName', event_name),

                    'catalog': catalog_name,

                    'mass1': event_data['mass_1_source'],

                    'mass2': event_data['mass_2_source'],

                    'distance': event_data['luminosity_distance'],

                    'time_gps': time_gps,

                    'time': event_time,

                    'snr': event_data.get('network_matched_filter_snr', None),

                    'far': event_data.get('far', None),

                    'p_astro': event_data.get('p_astro', None)

                })

                

            except KeyError as e:

                print(f"Missing data in event {event_name}: {e}")

                continue

            except Exception as e:

                print(f"Error processing event {event_name}: {e}")

                continue

                

        return sorted(events, key=lambda x: x['time'])

        

    except Exception as e:

        print(f"Error fetching {catalog_name}: {e}")

        return []



def display_catalog_choice(catalogs):

    """Display available catalogs for user choice"""

    print("\n" + "="*50)

    print("AVAILABLE GRAVITATIONAL WAVE CATALOGS")

    print("="*50)

    for i, catalog in enumerate(catalogs, 1):

        print(f"{i:2d}. {catalog}")

    return catalogs



def display_event_choice(events):

    """Display events for user choice"""

    print(f"\nEVENTS IN SELECTED CATALOG ({len(events)} total):")

    print("-" * 100)

    for i, event in enumerate(events, 1):

        print(f"{i:2d}. {event['common_name']:20} | {event['time'].strftime('%Y-%m-%d'):12} | "

              f"Mass: {event['mass1']:4.1f}+{event['mass2']:4.1f} M☉ | "

              f"Distance: {event['distance']:6.0f} Mpc | "

              f"Catalog: {event['catalog']}")

    return events



def filter_events_by_time(events, start_date=None, end_date=None):

    """Filter events by time interval"""

    filtered_events = events.copy()

    

    if start_date:

        filtered_events = [e for e in filtered_events if e['time'] >= start_date]

    

    if end_date:

        filtered_events = [e for e in filtered_events if e['time'] <= end_date]

    

    return filtered_events



def plot_event_details(event, all_events_in_catalog):

    """Create detailed plots for the selected event"""

    fig, axes = plt.subplots(2, 3, figsize=(18, 12))

    fig.suptitle(f"Gravitational Wave Event: {event['common_name']}\n"

                f"Catalog: {event['catalog']} | Date: {event['time'].strftime('%Y-%m-%d')}", 

                fontsize=16, fontweight='bold')

    

    # Plot 1: Mass comparison with other events

    other_mass1 = [e['mass1'] for e in all_events_in_catalog if e['name'] != event['name']]

    other_mass2 = [e['mass2'] for e in all_events_in_catalog if e['name'] != event['name']]

    

    axes[0, 0].scatter(other_mass1, other_mass2, alpha=0.3, c='gray', s=30, label='Other events')

    axes[0, 0].scatter(event['mass1'], event['mass2'], alpha=1.0, c='red', s=100, label='Selected event')

    axes[0, 0].set_xlabel("Primary Mass (M☉)")

    axes[0, 0].set_ylabel("Secondary Mass (M☉)")

    axes[0, 0].set_title("Mass Comparison")

    axes[0, 0].legend()

    axes[0, 0].grid(True, alpha=0.3)

    

    # Plot 2: Distance comparison

    other_distances = [e['distance'] for e in all_events_in_catalog if e['name'] != event['name']]

    axes[0, 1].hist(other_distances, bins=15, alpha=0.7, color='lightblue', label='Other events')

    axes[0, 1].axvline(event['distance'], color='red', linestyle='--', linewidth=2, label='Selected event')

    axes[0, 1].set_xlabel("Distance (Mpc)")

    axes[0, 1].set_ylabel("Number of Events")

    axes[0, 1].set_title("Distance Distribution")

    axes[0, 1].legend()

    axes[0, 1].grid(True, alpha=0.3)

    

    # Plot 3: Timeline

    event_times = [e['time'] for e in all_events_in_catalog]

    axes[0, 2].plot(event_times, range(len(event_times)), 'o-', alpha=0.7, markersize=4)

    # Find the index of our selected event

    selected_index = next(i for i, e in enumerate(all_events_in_catalog) if e['name'] == event['name'])

    axes[0, 2].plot(event['time'], selected_index, 'ro', markersize=8, label='Selected event')

    axes[0, 2].set_xlabel("Time")

    axes[0, 2].set_ylabel("Event Index")

    axes[0, 2].set_title("Event Timeline")

    axes[0, 2].tick_params(axis='x', rotation=45)

    axes[0, 2].legend()

    axes[0, 2].grid(True, alpha=0.3)

    

    # Plot 4: Mass ratio vs Distance

    mass_ratios = [e['mass2']/e['mass1'] for e in all_events_in_catalog if e['mass1'] > 0]

    distances = [e['distance'] for e in all_events_in_catalog if e['mass1'] > 0]

    axes[1, 0].scatter(mass_ratios, distances, alpha=0.5, c='blue', s=30, label='Other events')

    if event['mass1'] > 0:

        axes[1, 0].scatter(event['mass2']/event['mass1'], event['distance'], 

                          alpha=1.0, c='red', s=100, label='Selected event')

    axes[1, 0].set_xlabel("Mass Ratio (m2/m1)")

    axes[1, 0].set_ylabel("Distance (Mpc)")

    axes[1, 0].set_title("Mass Ratio vs Distance")

    axes[1, 0].legend()

    axes[1, 0].grid(True, alpha=0.3)

    axes[1, 0].set_xlim(0, 1)

    

    # Plot 5: Total mass histogram

    total_masses = [e['mass1'] + e['mass2'] for e in all_events_in_catalog]

    axes[1, 1].hist(total_masses, bins=15, alpha=0.7, color='lightgreen', label='Other events')

    axes[1, 1].axvline(event['mass1'] + event['mass2'], color='red', linestyle='--', 

                      linewidth=2, label='Selected event')

    axes[1, 1].set_xlabel("Total Mass (M☉)")

    axes[1, 1].set_ylabel("Number of Events")

    axes[1, 1].set_title("Total Mass Distribution")

    axes[1, 1].legend()

    axes[1, 1].grid(True, alpha=0.3)

    

    # Plot 6: Event details table

    axes[1, 2].axis('off')

    info_text = (

        f"Event: {event['common_name']}\n"

        f"Catalog: {event['catalog']}\n"

        f"Date: {event['time'].strftime('%Y-%m-%d %H:%M:%S')}\n"

        f"Primary Mass: {event['mass1']:.1f} M☉\n"

        f"Secondary Mass: {event['mass2']:.1f} M☉\n"

        f"Total Mass: {event['mass1'] + event['mass2']:.1f} M☉\n"

        f"Distance: {event['distance']:.0f} Mpc\n"

        f"Mass Ratio: {event['mass2']/event['mass1']:.2f}\n"

        f"SNR: {event['snr'] if event['snr'] else 'N/A'}\n"

        f"FAR: {event['far'] if event['far'] else 'N/A'}"

    )

    axes[1, 2].text(0.1, 0.9, info_text, transform=axes[1, 2].transAxes, 

                   fontfamily='monospace', fontsize=10, verticalalignment='top',

                   bbox=dict(boxstyle="round,pad=0.5", facecolor="lightyellow"))

    

    plt.tight_layout()

    plt.show()



def main():

    """Main function to run the complete workflow"""

    print("🌌 Gravitational Wave Event Explorer")

    print("="*50)

    

    # Step 1: Fetch all available catalogs

    catalogs = fetch_all_catalogs()

    if not catalogs:

        print("No catalogs found! Using default catalogs.")

        catalogs = [

            "GWTC-1-confident",

            "GWTC-2.1-confident", 

            "GWTC-3-confident",

            "GWTC-2.1-marginal",

            "GWTC-3-marginal"

        ]

    

    # Step 2: Let user choose a catalog

    available_catalogs = display_catalog_choice(catalogs)

    try:

        catalog_choice = int(input("\nSelect catalog number: ")) - 1

        selected_catalog = available_catalogs[catalog_choice]

    except (ValueError, IndexError):

        print("Invalid selection! Using GWTC-3-confident as default.")

        selected_catalog = "GWTC-3-confident"

    

    # Step 3: Fetch events from selected catalog

    events = fetch_catalog_events(selected_catalog)

    if not events:

        print(f"No events found in {selected_catalog}! Trying GWTC-3-confident instead.")

        selected_catalog = "GWTC-3-confident"

        events = fetch_catalog_events(selected_catalog)

        if not events:

            print("Still no events found. Please check your internet connection.")

            return

    

    # Step 4: Ask for time filtering

    use_time_filter = input("\nDo you want to filter by time interval? (y/n): ").lower() == 'y'

    filtered_events = events

    

    if use_time_filter:

        try:

            start_str = input("Start date (YYYY-MM-DD) or press Enter: ")

            end_str = input("End date (YYYY-MM-DD) or press Enter: ")

            

            start_date = datetime.strptime(start_str, '%Y-%m-%d') if start_str else None

            end_date = datetime.strptime(end_str, '%Y-%m-%d') if end_str else None

            

            filtered_events = filter_events_by_time(events, start_date, end_date)

            print(f"Found {len(filtered_events)} events in the selected time range.")

            

        except ValueError:

            print("Invalid date format! Using all events.")

            filtered_events = events

    

    # Step 5: Let user choose an event

    if not filtered_events:

        print("No events found in the selected time range! Showing all events.")

        filtered_events = events

    

    available_events = display_event_choice(filtered_events)

    try:

        event_choice = int(input("\nSelect event number: ")) - 1

        selected_event = available_events[event_choice]

    except (ValueError, IndexError):

        print("Invalid selection! Using first event.")

        selected_event = available_events[0] if available_events else None

    

    if not selected_event:

        print("No events to display!")

        return

    

    # Step 6: Display detailed plots for the selected event

    print(f"\n📊 Displaying details for: {selected_event['common_name']}")

    print(f"   Date: {selected_event['time'].strftime('%Y-%m-%d')}")

    print(f"   Mass: {selected_event['mass1']:.1f} + {selected_event['mass2']:.1f} = {selected_event['mass1'] + selected_event['mass2']:.1f} M☉")

    print(f"   Distance: {selected_event['distance']:.0f} Mpc")

    

    plot_event_details(selected_event, events)

    

    # Additional information

    print("\n📋 Event Summary:")

    print(f"   Catalog: {selected_event['catalog']}")

    print(f"   Full Name: {selected_event['name']}")

    print(f"   GPS Time: {selected_event['time_gps']}")

    print(f"   Signal-to-Noise Ratio: {selected_event['snr'] or 'N/A'}")

    print(f"   False Alarm Rate: {selected_event['far'] or 'N/A'}")



if __name__ == "__main__":

    main()