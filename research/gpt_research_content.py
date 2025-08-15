#!/usr/bin/env python3
"""
OpenAI Research Mode Historical Content Generator

Uses OpenAI o1-mini's deep research capabilities to gather comprehensive
historical information about SF landmarks as an alternative to Exa API.

Single file implementation: Load places → Research with o1-mini → Save results
"""

import json
import os
import time
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class GPTResearchContentGenerator:
    def __init__(self):
        """Initialize OpenAI client and configuration."""
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.model = "gpt-4o-mini"  # OpenAI's deep research model
        self.rate_limit_delay = 2  # Seconds between requests
        
    def load_places_data(self, file_path):
        """Load historical places data from JSON file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ Error loading {file_path}: {e}")
            return None
    
    def create_research_prompt(self, name, coordinates, description):
        """Create a comprehensive research prompt for o1-mini."""
        
        lat, lng = coordinates['latitude'], coordinates['longitude']
        
        prompt = f"""Research and provide detailed historical information about {name} in San Francisco, California, located at coordinates {lat}, {lng}.

Location context: {description}

Please provide comprehensive historical information including:

1. **Historical Significance & Timeline**
   - When was it built/established and why?
   - Key historical periods and changes over time
   - Historical context within San Francisco's development

2. **Construction & Architecture**  
   - Architectural style and design details
   - Who designed/built it and construction timeline
   - Materials used and notable design features
   - Any renovations or modifications over time

3. **Cultural & Social Importance**
   - Role in the local community and San Francisco culture
   - Notable events, ceremonies, or gatherings held here
   - Connection to specific cultural groups or movements
   - How locals and visitors have used this space

4. **Notable Stories & People**
   - Famous people associated with this location
   - Interesting historical events or incidents
   - Local legends, traditions, or cultural stories
   - Any dramatic or significant moments in its history

5. **Interesting Facts & Details**
   - Surprising or little-known facts
   - Unique features that make it special
   - How it compares to similar structures/places
   - Current status and any ongoing significance

Focus on accurate, verifiable information specifically about this San Francisco location. Provide rich historical detail that would be interesting for tourists and locals to learn about."""

        return prompt
    
    def research_location(self, name, coordinates, description):
        """Use o1-mini to research historical content for a location."""
        
        try:
            print(f"   🔬 Researching with o1-mini...")
            
            prompt = self.create_research_prompt(name, coordinates, description)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                max_completion_tokens=4000  # Allow for comprehensive research
            )
            
            historical_content = response.choices[0].message.content.strip()
            
            # Basic content validation
            if len(historical_content) < 200:
                print(f"   ⚠️  Warning: Research content seems short ({len(historical_content)} chars)")
            
            return historical_content
            
        except Exception as e:
            print(f"   ❌ Research failed: {e}")
            return f"Research failed for {name}: {str(e)}"
    
    def process_all_locations(self, input_file, output_file, start_from=0, max_locations=None):
        """Process all locations using o1-mini research."""
        
        print(f"🔬 OpenAI o1-mini Historical Research Generator")
        print("=" * 60)
        
        # Load input data
        data = self.load_places_data(input_file)
        if not data:
            return False
        
        places = data.get('places', [])
        total_places = len(places)
        
        if max_locations:
            places = places[:max_locations]
            total_places = len(places)
        
        print(f"📊 Processing {total_places} locations starting from #{start_from}")
        print(f"🤖 Model: {self.model}")
        print(f"⏱️  Rate limit: {self.rate_limit_delay}s between requests")
        print()
        
        # Check if output file exists and load existing progress
        processed_places = []
        if os.path.exists(output_file):
            try:
                with open(output_file, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
                    processed_places = existing_data.get('places', [])
                    print(f"📁 Found existing output with {len(processed_places)} places")
            except:
                print("📁 Starting fresh (couldn't load existing output)")
        
        # Create lookup of already processed places
        processed_names = {place['name'] for place in processed_places}
        
        # Process each location
        success_count = 0
        error_count = 0
        
        for i, place in enumerate(places[start_from:], start_from + 1):
            name = place['name']
            coordinates = place['coordinates']
            description = place.get('description', '')
            
            print(f"📍 Processing {i}/{total_places}: {name}")
            
            # Skip if already processed
            if name in processed_names:
                print(f"   ✅ Already processed, skipping")
                continue
            
            try:
                # Research with o1-mini
                historical_content = self.research_location(name, coordinates, description)
                
                # Create clean place data
                enhanced_place = {
                    "name": name,
                    "coordinates": coordinates,
                    "description": description,
                    "historical_content": historical_content
                }
                
                processed_places.append(enhanced_place)
                success_count += 1
                
                print(f"   ✅ Research complete: {len(historical_content)} characters")
                
                # Save progress every 5 locations
                if len(processed_places) % 5 == 0:
                    self.save_progress(processed_places, output_file, success_count, error_count)
                
            except Exception as e:
                print(f"   ❌ Failed to process {name}: {e}")
                error_count += 1
            
            # Rate limiting
            if i < total_places:
                print(f"   ⏱️  Waiting {self.rate_limit_delay}s...")
                time.sleep(self.rate_limit_delay)
            
            print()
        
        # Final save
        final_success = self.save_final_results(processed_places, output_file, success_count, error_count)
        
        print(f"🎉 Processing complete!")
        print(f"✅ Successfully processed: {success_count} locations")
        print(f"❌ Errors: {error_count} locations")
        print(f"📁 Output saved to: {output_file}")
        
        return final_success
    
    def save_progress(self, processed_places, output_file, success_count, error_count):
        """Save intermediate progress."""
        try:
            progress_data = {
                "metadata": {
                    "source": "OpenStreetMap Overpass API",
                    "content_source": "OpenAI o1-mini Research",
                    "generated": datetime.now().isoformat(),
                    "total_places": len(processed_places),
                    "model": self.model,
                    "status": "in_progress",
                    "success_count": success_count,
                    "error_count": error_count
                },
                "places": processed_places
            }
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(progress_data, f, indent=2, ensure_ascii=False)
                
            print(f"   💾 Progress saved ({len(processed_places)} places)")
            
        except Exception as e:
            print(f"   ⚠️  Failed to save progress: {e}")
    
    def save_final_results(self, processed_places, output_file, success_count, error_count):
        """Save final results with complete metadata."""
        try:
            final_data = {
                "metadata": {
                    "source": "OpenStreetMap Overpass API",
                    "content_source": "OpenAI o1-mini Research",
                    "generated": datetime.now().isoformat(),
                    "total_places": len(processed_places),
                    "model": self.model,
                    "status": "completed",
                    "success_count": success_count,
                    "error_count": error_count,
                    "research_method": "OpenAI o1-mini deep research mode"
                },
                "places": processed_places
            }
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(final_data, f, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to save final results: {e}")
            return False

def main():
    """Main execution function."""
    
    # File paths
    input_file = 'data/sf_historical_places.json'
    output_file = 'data/sf_historical_places_gpt.json'
    
    # Check for OpenAI API key
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ Error: OPENAI_API_KEY environment variable not set")
        print("Please set your OpenAI API key in .env file or environment")
        return
    
    # Check input file exists
    if not os.path.exists(input_file):
        print(f"❌ Error: Input file not found: {input_file}")
        return
    
    # Initialize generator
    generator = GPTResearchContentGenerator()
    
    # For testing, you can limit to first few locations
    # generator.process_all_locations(input_file, output_file, max_locations=3)
    
    # For full processing of all 133 locations
    generator.process_all_locations(input_file, output_file)

if __name__ == "__main__":
    main()