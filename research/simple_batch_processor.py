#!/usr/bin/env python3
"""
Simplified Batch Processor for TourGuide project using DSPy-first approach.

This module processes all 133 locations using the simplified story generator.
Minimal complexity, focused on core functionality.
"""

import json
import time
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from simple_story_generator import SimpleStoryGenerator


class SimpleBatchProcessor:
    """Simplified batch processor using DSPy story generation."""
    
    def __init__(self, delay_between_requests: float = 1.0):
        """Initialize the batch processor."""
        self.delay_between_requests = delay_between_requests
        self.generator = None
        self.processed_count = 0
        self.failed_locations = []
        self.start_time = None
    
    def process_all_locations(self, input_file: str, output_file: Optional[str] = None) -> Dict[str, Any]:
        """
        Process all locations from input file and save to output file.
        
        Args:
            input_file: Path to input JSON file with historical places
            output_file: Path to output JSON file (auto-generated if None)
        
        Returns:
            Dictionary with processing results
        """
        print(f"🚀 Starting simplified batch processing...")
        print(f"📁 Input: {input_file}")
        
        # Load input data
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                input_data = json.load(f)
        except Exception as e:
            return {'success': False, 'error': f'Failed to load input file: {e}'}
        
        # Extract places
        places = input_data.get('places', [])
        total_places = len(places)
        
        print(f"📊 Found {total_places} locations to process")
        
        # Set output file if not provided
        if output_file is None:
            base_name = os.path.splitext(input_file)[0]
            output_file = f"{base_name}_stories_and_facts.json"
        
        print(f"📁 Output: {output_file}")
        
        # Initialize generator
        try:
            self.generator = SimpleStoryGenerator()
            print("✅ DSPy story generator initialized")
        except Exception as e:
            return {'success': False, 'error': f'Failed to initialize generator: {e}'}
        
        # Process all locations
        self.start_time = datetime.now()
        processed_places = []
        
        for i, place in enumerate(places):
            place_name = place.get('name', f'Location {i+1}')
            
            try:
                # Progress update
                progress_pct = (i / total_places) * 100
                elapsed_minutes = (datetime.now() - self.start_time).total_seconds() / 60
                
                print(f"\\n📍 Processing {i+1}/{total_places}: {place_name}")
                print(f"   Progress: {progress_pct:.1f}% | Elapsed: {elapsed_minutes:.1f}min")
                
                # Process the location
                result = self.generator.generate_content(place)
                processed_places.append(result)
                
                self.processed_count += 1
                
                # Show preview of results
                story_preview = result['engaging_story'][:100] + "..." if len(result['engaging_story']) > 100 else result['engaging_story']
                facts_count = len(result['fun_facts'])
                
                print(f"   ✅ Story generated ({len(result['engaging_story'])} chars)")
                print(f"   ✅ Fun facts generated ({facts_count} facts)")
                print(f"   📖 Preview: {story_preview}")
                
                # Rate limiting
                time.sleep(self.delay_between_requests)
                
            except Exception as e:
                print(f"   ❌ Error processing {place_name}: {e}")
                
                # Add failed location with basic data
                failed_result = {
                    'name': place_name,
                    'coordinates': place.get('coordinates', {}),
                    'engaging_story': f'Error generating story for {place_name}',
                    'fun_facts': [f'Error generating facts for {place_name}']
                }
                processed_places.append(failed_result)
                
                self.failed_locations.append({
                    'name': place_name,
                    'error': str(e)
                })
        
        # Create output data
        output_data = self._create_output_data(input_data, processed_places)
        
        # Save results
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
            
            print(f"\\n✅ Successfully saved results to {output_file}")
            
        except Exception as e:
            return {'success': False, 'error': f'Failed to save output: {e}'}
        
        # Generate summary
        elapsed_minutes = (datetime.now() - self.start_time).total_seconds() / 60
        success_rate = ((total_places - len(self.failed_locations)) / total_places) * 100
        
        summary = {
            'total_locations': total_places,
            'successful_locations': total_places - len(self.failed_locations),
            'failed_locations': len(self.failed_locations),
            'success_rate_pct': success_rate,
            'processing_time_minutes': elapsed_minutes,
            'output_file': output_file
        }
        
        # Print final report
        print("\\n" + "=" * 60)
        print("📊 PROCESSING COMPLETE")
        print("=" * 60)
        print(f"✅ Successful: {summary['successful_locations']}/{summary['total_locations']} ({summary['success_rate_pct']:.1f}%)")
        print(f"⏱️  Time: {summary['processing_time_minutes']:.1f} minutes")
        print(f"📁 Output: {output_file}")
        
        if self.failed_locations:
            print(f"\\n❌ Failed locations: {len(self.failed_locations)}")
            for failure in self.failed_locations[:5]:  # Show first 5
                print(f"   - {failure['name']}: {failure['error']}")
        
        return {
            'success': True,
            'summary': summary,
            'failed_locations': self.failed_locations
        }
    
    def _create_output_data(self, original_data: Dict, processed_places: List[Dict]) -> Dict:
        """Create clean output data with only essential fields."""
        
        # Create minimal metadata
        metadata = {
            'generated_at': datetime.now().isoformat(),
            'locations_count': len(processed_places),
            'system': 'simplified_dspy_approach',
            'fields': ['name', 'coordinates', 'engaging_story', 'fun_facts']
        }
        
        # Add original source information if available
        if 'metadata' in original_data:
            original_meta = original_data['metadata']
            metadata.update({
                'source': original_meta.get('source', 'Unknown'),
                'content_source': original_meta.get('content_source', 'Unknown'),
                'location': original_meta.get('location', 'Unknown')
            })
        
        return {
            'metadata': metadata,
            'places': processed_places
        }


def main():
    """Main entry point for simplified batch processing."""
    
    # Default input file (high-quality GPT research content)
    input_file = 'data/sf_historical_places_gpt.json'
    
    # Check if input file exists
    if not os.path.exists(input_file):
        print(f"❌ Input file not found: {input_file}")
        return
    
    print("🚀 TourGuide - Simplified Story Generation")
    print("=" * 60)
    print(f"📁 Input file: {input_file}")
    print("🎯 Generating engaging stories and fun facts using DSPy")
    print("⚡ Simplified approach: 2 files, DSPy-first, minimal complexity")
    
    # Initialize and run processor
    processor = SimpleBatchProcessor(delay_between_requests=1.0)
    result = processor.process_all_locations(input_file)
    
    if result['success']:
        print("\\n🎉 Simplified batch processing completed successfully!")
    else:
        print(f"\\n❌ Processing failed: {result['error']}")


if __name__ == "__main__":
    main()