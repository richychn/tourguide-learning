#!/usr/bin/env python3

import requests
import json
from datetime import datetime

def fetch_sf_historical_places():
    """
    Query OpenStreetMap Overpass API for historical places in San Francisco
    Returns data in JSON format
    """
    
    # Overpass API query for historical places in San Francisco
    overpass_query = """
    [out:json][timeout:25];
    (
      // Historical sites, monuments, memorials, museums
      node["historic"~"monument|memorial|ruins|archaeological_site|castle|fort|manor|building"]["name"](37.7,-122.5,37.8,-122.3);
      node["tourism"~"museum|attraction"]["historic"](37.7,-122.5,37.8,-122.3);
      node["tourism"="attraction"]["name"~".*[Hh]istoric.*|.*[Mm]emorial.*|.*[Mm]onument.*"](37.7,-122.5,37.8,-122.3);
      
      // Museums and cultural sites
      node["tourism"="museum"]["name"](37.7,-122.5,37.8,-122.3);
      node["amenity"="arts_centre"]["historic"]["name"](37.7,-122.5,37.8,-122.3);
      
      // Historic districts and sites
      way["historic"]["name"](37.7,-122.5,37.8,-122.3);
      relation["historic"]["name"](37.7,-122.5,37.8,-122.3);
      
      // Historical landmarks with specific tags
      node["historic"]["tourism"="attraction"]["name"](37.7,-122.5,37.8,-122.3);
    );
    out geom;
    """
    
    # Overpass API endpoint
    overpass_url = "https://overpass-api.de/api/interpreter"
    
    try:
        print("Querying OpenStreetMap Overpass API for San Francisco historical places...")
        response = requests.post(overpass_url, data=overpass_query, timeout=60)
        response.raise_for_status()
        
        data = response.json()
        
        if 'elements' not in data:
            print("No elements found in response")
            return []
        
        places = []
        seen_names = set()  # Avoid duplicates
        
        for element in data['elements']:
            # Extract name - skip if no name
            name = element.get('tags', {}).get('name')
            if not name or name in seen_names:
                continue
                
            seen_names.add(name)
            
            # Get coordinates
            if element['type'] == 'node':
                longitude = element['lon']
                latitude = element['lat']
            elif element['type'] == 'way' and 'center' in element:
                longitude = element['center']['lon']
                latitude = element['center']['lat']
            elif element['type'] == 'relation' and 'center' in element:
                longitude = element['center']['lon']
                latitude = element['center']['lat']
            else:
                # Skip elements without clear coordinates
                continue
            
            # Build description from available tags
            tags = element.get('tags', {})
            description_parts = []
            
            # Add historic type
            if 'historic' in tags:
                description_parts.append(f"{tags['historic']}")
            
            # Add tourism type
            if 'tourism' in tags:
                description_parts.append(f"{tags['tourism']}")
                
            # Add specific descriptions
            if 'description' in tags:
                description_parts.append(tags['description'])
            elif 'heritage:description' in tags:
                description_parts.append(tags['heritage:description'])
            elif 'wikipedia' in tags:
                description_parts.append(f"Notable landmark with Wikipedia entry")
                
            # Fallback description
            if not description_parts:
                description_parts.append("Historical site")
                
            description = ", ".join(description_parts)
            
            # Create place object
            place = {
                "name": name,
                "coordinates": {
                    "longitude": longitude,
                    "latitude": latitude
                },
                "description": description,
                "historical_content": None  # To be filled by Exa API
            }
            
            places.append(place)
        
        print(f"Successfully retrieved {len(places)} historical places from OpenStreetMap")
        return places
        
    except requests.exceptions.RequestException as e:
        print(f"Error querying OpenStreetMap: {e}")
        return []
    except json.JSONDecodeError as e:
        print(f"Error parsing OpenStreetMap response: {e}")
        return []

def save_to_json(places, filename):
    """Save places data to JSON file with metadata"""
    
    data = {
        "metadata": {
            "source": "OpenStreetMap Overpass API",
            "content_source": "To be filled by Exa API",
            "location": "San Francisco, CA",
            "generated": datetime.now().isoformat(),
            "total_places": len(places)
        },
        "places": places
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"Saved {len(places)} places to {filename}")

def main():
    output_file = '/Users/richy/code/tourguide/research/data/sf_historical_places.json'
    
    # Fetch places from OpenStreetMap
    places = fetch_sf_historical_places()
    
    if places:
        # Save to JSON file
        save_to_json(places, output_file)
        print(f"\n✅ Success! Created {output_file} with {len(places)} historical places")
        
        # Show sample of first few places
        print(f"\nSample places:")
        for i, place in enumerate(places[:3]):
            print(f"{i+1}. {place['name']} - {place['description']}")
    else:
        print("❌ No places retrieved")

if __name__ == "__main__":
    main()