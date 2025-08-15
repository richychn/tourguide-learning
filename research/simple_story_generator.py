#!/usr/bin/env python3
"""
Simple Story Generator using DSPy - Simplified approach for TourGuide project.

This module implements a clean DSPy-first approach with just two signatures:
1. StoryGeneration: Transform historical content into engaging stories
2. FunFactGeneration: Extract shocking fun facts

Core principle: Trust DSPy to handle the heavy lifting, minimal complexity.
"""

import dspy
import os
import json
from typing import Dict, List, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class StoryGeneration(dspy.Signature):
    """Transform historical content into engaging tourist story with narrative arc."""
    
    historical_content = dspy.InputField(
        desc="Detailed historical information about the location"
    )
    location_name = dspy.InputField(
        desc="Name of the historical location"
    )
    
    engaging_story = dspy.OutputField(
        desc="A compelling 150-250 word story with clear narrative structure including setup, climax, and resolution. Perfect for tourists walking by. Focus on storytelling arc rather than heavy imagery or sensory details."
    )


class FunFactGeneration(dspy.Signature):
    """Extract one shocking fun fact from historical content."""
    
    historical_content = dspy.InputField(
        desc="Detailed historical information about the location"
    )
    location_name = dspy.InputField(
        desc="Name of the historical location"  
    )
    
    fun_fact = dspy.OutputField(
        desc="Generate one complete, shocking fun fact that would make people gasp. Should be 20-50 words, start with 'Did you know', and focus on counterintuitive or genuinely unexpected information that challenges assumptions."
    )


class SimpleStoryGenerator:
    """Simple story generator using DSPy signatures."""
    
    def __init__(self):
        """Initialize DSPy with OpenAI configuration."""
        # Check for OpenAI API key
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError(
                "OpenAI API key required. Set OPENAI_API_KEY environment variable or add to .env file."
            )
        
        # Get model from environment or use default
        model = os.getenv('DSPY_MODEL', 'gpt-4o-mini')
        
        # DSPy 3.0 uses provider/model format
        if not model.startswith('openai/'):
            model = f'openai/{model}'
        
        # Configure DSPy with LM
        lm = dspy.LM(model=model, api_key=api_key)
        dspy.settings.configure(lm=lm)
        
        # Set cache directory if specified
        cache_dir = os.getenv('DSPY_CACHEDIR')
        if cache_dir:
            dspy.settings.configure(lm=lm, cache_dir=cache_dir)
        
        # Initialize DSPy modules
        self.story_generator = dspy.ChainOfThought(StoryGeneration)
        self.fact_generator = dspy.ChainOfThought(FunFactGeneration)
    
    def generate_content(self, location_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate story and fun facts for a single location.
        
        Args:
            location_data: Dictionary with 'name', 'coordinates', 'historical_content'
        
        Returns:
            Dictionary with processed story and facts
        """
        name = location_data.get('name', '')
        historical_content = location_data.get('historical_content', '')
        coordinates = location_data.get('coordinates', {})
        
        try:
            # Generate engaging story
            story_result = self.story_generator(
                historical_content=historical_content,
                location_name=name
            )
            
            # Generate 3 fun facts with different emotional tones for variety
            fun_facts = []
            fact_styles = [
                "shocking and jaw-dropping",
                "surprising and mind-blowing", 
                "fascinating and eye-opening"
            ]
            
            for i in range(3):
                try:
                    # Create a temporary signature with different emotional descriptors
                    class VarFunFactGeneration(dspy.Signature):
                        historical_content = dspy.InputField(desc="Detailed historical information about the location")
                        location_name = dspy.InputField(desc="Name of the historical location")
                        fun_fact = dspy.OutputField(
                            desc=f"Generate one complete, {fact_styles[i]} fun fact that would make people gasp. Should be 20-50 words, start with 'Did you know', and focus on counterintuitive or genuinely unexpected information that challenges assumptions."
                        )
                    
                    varied_generator = dspy.ChainOfThought(VarFunFactGeneration)
                    fact_result = varied_generator(
                        historical_content=historical_content,
                        location_name=name
                    )
                    fact = fact_result.fun_fact.strip()
                    if fact:
                        fun_facts.append(fact)
                except Exception as e:
                    print(f"   Warning: Failed to generate fact {i+1}: {e}")
                    fun_facts.append(f"Did you know {name} has fascinating historical significance?")
            
            # Ensure we have exactly 3 facts
            while len(fun_facts) < 3:
                fun_facts.append(f"Did you know {name} is a remarkable historical location?")
            
            return {
                'name': name,
                'coordinates': coordinates,
                'engaging_story': story_result.engaging_story,
                'fun_facts': fun_facts
            }
            
        except Exception as e:
            print(f"Error processing {name}: {e}")
            # Return basic structure with error indication
            return {
                'name': name,
                'coordinates': coordinates,
                'engaging_story': f"Error generating story for {name}",
                'fun_facts': [f"Error generating facts for {name}"]
            }
    


def main():
    """Test the simple story generator on a sample location."""
    # Sample test data
    test_location = {
        "name": "Dragon's Gate",
        "coordinates": {
            "latitude": 37.7906877,
            "longitude": -122.4055936
        },
        "historical_content": "Dragon's Gate, also known as the Chinatown Gateway Arch, is a traditional Chinese paifang located at the entrance to San Francisco's Chinatown on Grant Avenue. The gate was donated by the Republic of China (Taiwan) in 1970 and features intricate ceramic tile work and traditional Chinese architectural elements. It serves as both a cultural symbol and a popular tourist attraction, marking the entrance to one of the largest Chinatowns outside of Asia."
    }
    
    try:
        generator = SimpleStoryGenerator()
        result = generator.generate_content(test_location)
        
        print("Generated Content:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()