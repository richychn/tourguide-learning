#!/usr/bin/env python3

import json
import time
from datetime import datetime
from exa_py import Exa

def load_places_data(filename):
    """Load the JSON file with places data"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        print(f"❌ File {filename} not found")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ Error parsing JSON: {e}")
        return None

def fetch_exa_content(place_name, api_key):
    """Fetch Exa content for a place in San Francisco"""
    try:
        exa = Exa(api_key=api_key)
        
        # Add "in San Francisco" to ensure location-specific results
        search_query = f"{place_name} in San Francisco historical facts stories"
        print(f"  Searching: {search_query}")
        
        # Add timeout to prevent hanging
        result = exa.search_and_contents(
            search_query,
            text=True,
            type="auto",
            context=True,
            num_results=2  # Limit to top 2 results for better quality
        )
        
        # Extract text content from results
        if result and hasattr(result, 'results') and result.results:
            content_parts = []
            for res in result.results:
                if hasattr(res, 'text') and res.text:
                    # Clean the text content
                    text = res.text.strip()
                    if len(text) > 100:  # Only include substantial content
                        content_parts.append(text)
            
            if content_parts:
                # Combine content, keep full content without truncation
                combined = " | ".join(content_parts)
                return combined
        
        return "No historical content found"
        
    except Exception as e:
        print(f"    Error fetching Exa content: {e}")
        return f"Error: {str(e)}"

def process_places_with_exa(data, api_key, max_places=None):
    """Add Exa historical content to all places"""
    
    places = data['places']
    total_places = len(places)
    
    # Limit processing for testing if specified
    if max_places:
        places = places[:max_places]
        print(f"Processing first {len(places)} places for testing...")
    else:
        print(f"Processing all {total_places} places...")
    
    processed_count = 0
    error_count = 0
    
    for i, place in enumerate(places, 1):
        place_name = place['name']
        print(f"\nProcessing {i}/{len(places)}: {place_name}")
        
        # Skip if already has content (temporarily disabled to get full content)
        # if place.get('historical_content') and place['historical_content'] not in [None, "No historical content found"]:
        #     print(f"  Already has content, skipping")
        #     continue
        
        # Fetch Exa content
        historical_content = fetch_exa_content(place_name, api_key)
        
        # Update place with content
        place['historical_content'] = historical_content
        
        if historical_content.startswith("Error:"):
            error_count += 1
        else:
            processed_count += 1
            
        # Be nice to the API - longer delay between requests
        if i % 10 == 0:  # Every 10 requests, longer delay
            print(f"  Taking longer break after {i} requests...")
            time.sleep(5)
        else:
            time.sleep(2)  # Increased from 1 to 2 seconds
    
    # Update metadata
    data['metadata']['content_source'] = "Exa API"
    data['metadata']['last_updated'] = datetime.now().isoformat()
    data['metadata']['processed_places'] = processed_count
    data['metadata']['error_count'] = error_count
    
    print(f"\n✅ Processing complete:")
    print(f"   Successfully processed: {processed_count}")
    print(f"   Errors: {error_count}")
    
    return data

def save_updated_data(data, filename):
    """Save the updated data back to JSON file"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"💾 Saved updated data to {filename}")

def main():
    input_file = '/Users/richy/code/tourguide/research/data/sf_historical_places.json'
    
    # API key from previous example
    api_key = "dd1c77e0-f5f4-452f-864c-7e8d2e34d3bd"
    
    # Load existing data
    data = load_places_data(input_file)
    if not data:
        return
    
    print(f"Loaded {len(data['places'])} places from {input_file}")
    
    # Process all places with full content
    updated_data = process_places_with_exa(data, api_key)
    
    if updated_data:
        # Save updated data
        save_updated_data(updated_data, input_file)
        
        # Show sample results
        print(f"\n📋 Sample results:")
        for i, place in enumerate(updated_data['places'][:3]):
            content = place.get('historical_content', 'None')
            content_preview = content[:500] + "..." if len(content) > 500 else content
            print(f"{i+1}. {place['name']}: {content_preview}")

if __name__ == "__main__":
    main()