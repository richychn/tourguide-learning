#!/usr/bin/env python3
"""
Test script to run story generation for 3 QA locations only
Saves results to a new JSON file for review
"""

import json
import os
import sys
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from story_generation import TourismStoryGenerator
from fun_facts import FunFactExtractor
from story_config import StoryConfig
from story_base import HistoricalLocation
from story_extraction import StoryElements
import dspy
from dotenv import load_dotenv

def setup_dspy():
    """Setup DSPy with OpenAI configuration."""
    load_dotenv()
    
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key or api_key == 'your_openai_api_key_here':
        print("⚠️  OpenAI API key not set - testing fallback generation only")
        return False
    
    model = os.getenv('DSPY_MODEL', 'gpt-4o-mini')
    try:
        openai_model = dspy.LM(f'openai/{model}', api_key=api_key)
        dspy.configure(lm=openai_model)
        print(f"✅ DSPy configured with {model}")
        return True
    except Exception as e:
        print(f"⚠️  DSPy setup failed, using fallback: {e}")
        return False

def load_test_data():
    """Load the 3 QA test locations from the main JSON file"""
    with open('../data/sf_historical_places_gpt.json', 'r') as f:
        data = json.load(f)
    
    # Get first 3 locations for testing
    test_places = data['places'][:3]
    
    return {
        "metadata": data["metadata"],
        "places": test_places
    }

def process_test_locations():
    """Process the 3 test locations with story generation"""
    print("🧪 Running story generation for 3 QA test locations...")
    
    # Load test data
    setup_dspy()
    test_data = load_test_data()
    
    # Initialize generators
    config = StoryConfig(max_story_length=200, audience="general")
    story_gen = TourismStoryGenerator(config)
    fact_gen = FunFactExtractor(config)
    
    processed_places = []
    
    for idx, place in enumerate(test_data['places']):
        print(f"\n📍 Processing {idx + 1}/3: {place['name']}")
        
        # Create HistoricalLocation object
        location = HistoricalLocation(
            name=place["name"],
            coordinates=place["coordinates"],
            description=place["description"],
            historical_content=place["historical_content"]
        )
        
        # Create basic story elements for generation
        story_elements = StoryElements(
            key_characters=[],
            dramatic_events=[],
            surprising_facts=[],
            timeline=[],
            themes=[],
            emotional_tone="engaging",
            story_angle="general"
        )
        
        # Generate engaging story
        story_result = story_gen.generate_story(location, story_elements)
        
        # Generate fun facts
        fact_results = fact_gen.extract_fun_facts(
            location=location,
            story_elements=story_elements,
            num_facts=3
        )
        
        # Convert fun facts to list of strings
        fun_facts_list = [fact.fact for fact in fact_results]
        
        # Create clean place data with only essential fields
        enhanced_place = {
            "name": place["name"],
            "coordinates": place["coordinates"],
            "engaging_story": story_result.story if story_result.success else "",
            "fun_facts": fun_facts_list
        }
        
        processed_places.append(enhanced_place)
        print(f"   ✅ Story: {len(enhanced_place['engaging_story'])} chars")
        print(f"   ✅ Facts: {len(enhanced_place['fun_facts'])} items")
    
    # Create final output with minimal metadata
    output_data = {
        "metadata": {
            "generated_at": datetime.now().isoformat(),
            "locations_count": len(processed_places),
            "fields": ["name", "coordinates", "engaging_story", "fun_facts"]
        },
        "places": processed_places
    }
    
    # Save to new JSON file in data directory
    output_file = "../data/sf_historical_places_gpt_stories.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n🎉 Test processing complete!")
    print(f"📄 Results saved to: {output_file}")
    print(f"📊 Processed: {len(processed_places)} locations")
    
    return output_file

if __name__ == "__main__":
    process_test_locations()