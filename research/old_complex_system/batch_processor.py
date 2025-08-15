#!/usr/bin/env python3
"""
Batch processing system for generating stories and fun facts for all 133 historical locations.

This module handles the complete pipeline from loading the original JSON data,
processing each location through story generation, and outputting enhanced JSON.
"""

import json
import time
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import asdict
import traceback

from story_base import HistoricalLocation, StoryGenerationResult
from story_extraction import StoryElementExtractor
from story_generation import TourismStoryGenerator, StoryGeneratorFactory
from story_config import StoryConfig, ProcessingConfig, QualityConfig

class BatchProgressTracker:
    """Track progress of batch processing."""
    
    def __init__(self, total_items: int):
        self.total_items = total_items
        self.processed_items = 0
        self.successful_items = 0
        self.failed_items = 0
        self.start_time = datetime.now()
        self.current_item = None
        
    def update(self, item_name: str, success: bool):
        """Update progress with result of processing an item."""
        self.processed_items += 1
        self.current_item = item_name
        
        if success:
            self.successful_items += 1
        else:
            self.failed_items += 1
    
    def get_progress_percentage(self) -> float:
        """Get progress as percentage."""
        return (self.processed_items / self.total_items) * 100 if self.total_items > 0 else 0
    
    def get_eta_minutes(self) -> float:
        """Estimate time remaining in minutes."""
        if self.processed_items == 0:
            return 0
        
        elapsed = (datetime.now() - self.start_time).total_seconds()
        rate = self.processed_items / elapsed  # items per second
        remaining_items = self.total_items - self.processed_items
        eta_seconds = remaining_items / rate if rate > 0 else 0
        return eta_seconds / 60
    
    def get_summary(self) -> Dict:
        """Get progress summary."""
        elapsed = (datetime.now() - self.start_time).total_seconds()
        
        return {
            'total_items': self.total_items,
            'processed_items': self.processed_items,
            'successful_items': self.successful_items,
            'failed_items': self.failed_items,
            'progress_percentage': self.get_progress_percentage(),
            'elapsed_minutes': elapsed / 60,
            'eta_minutes': self.get_eta_minutes(),
            'success_rate': (self.successful_items / self.processed_items) if self.processed_items > 0 else 0,
            'current_item': self.current_item
        }

class TourismStoryBatchProcessor:
    """Main batch processor for tourism story generation."""
    
    def __init__(self, 
                 story_config: StoryConfig = None,
                 processing_config: ProcessingConfig = None,
                 quality_config: QualityConfig = None):
        
        # Initialize configurations
        self.story_config = story_config or StoryConfig()
        self.processing_config = processing_config or ProcessingConfig()
        self.quality_config = quality_config or QualityConfig()
        
        # Initialize processing components
        self.extractor = StoryElementExtractor(self.story_config)
        self.generator = TourismStoryGenerator(self.story_config)
        
        # Progress tracking
        self.progress_tracker = None
        self.failed_locations = []
        self.backup_data = None
        
    def process_all_locations(self, input_file: str, output_file: str = None) -> Dict:
        """Process all locations in the input file."""
        
        print(f"🚀 Starting batch processing of {input_file}")
        print("=" * 60)
        
        # Load input data
        data = self._load_input_data(input_file)
        if not data:
            return {'success': False, 'error': 'Failed to load input data'}
        
        locations = self._parse_locations(data)
        print(f"📊 Loaded {len(locations)} locations for processing")
        
        # Initialize progress tracking
        self.progress_tracker = BatchProgressTracker(len(locations))
        
        # Set output file
        if output_file is None:
            base_name = os.path.splitext(input_file)[0]
            output_file = f"{base_name}_with_stories.json"
        
        # Create backup of original data
        if self.processing_config.backup_enabled:
            self.backup_data = data.copy()
        
        # Process locations
        try:
            enhanced_locations = self._process_locations_batch(locations)
            
            # Update data structure with enhanced locations
            enhanced_data = self._create_output_data(data, enhanced_locations)
            
            # Save results
            success = self._save_output_data(enhanced_data, output_file)
            
            # Generate final report
            summary = self._generate_final_report()
            
            print(f"\\n🎉 Batch processing completed!")
            print(f"📁 Output saved to: {output_file}")
            
            return {
                'success': success,
                'output_file': output_file,
                'summary': summary,
                'failed_locations': self.failed_locations
            }
            
        except Exception as e:
            print(f"❌ Batch processing failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'partial_results': self.progress_tracker.get_summary() if self.progress_tracker else None
            }
    
    def _load_input_data(self, input_file: str) -> Optional[Dict]:
        """Load and validate input JSON data."""
        
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Validate structure
            if 'places' not in data or 'metadata' not in data:
                print(f"❌ Invalid input file structure. Expected 'places' and 'metadata' keys.")
                return None
            
            return data
            
        except FileNotFoundError:
            print(f"❌ Input file not found: {input_file}")
            return None
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON in input file: {e}")
            return None
        except Exception as e:
            print(f"❌ Error loading input file: {e}")
            return None
    
    def _parse_locations(self, data: Dict) -> List[HistoricalLocation]:
        """Parse locations from JSON data."""
        
        locations = []
        places = data.get('places', [])
        
        for place_data in places:
            try:
                location = HistoricalLocation.from_dict(place_data)
                locations.append(location)
            except Exception as e:
                print(f"⚠️  Warning: Failed to parse location {place_data.get('name', 'Unknown')}: {e}")
        
        return locations
    
    def _process_locations_batch(self, locations: List[HistoricalLocation]) -> List[HistoricalLocation]:
        """Process all locations with rate limiting and error handling."""
        
        enhanced_locations = []
        
        for i, location in enumerate(locations):
            try:
                # Progress logging
                if self.processing_config.progress_logging:
                    progress = self.progress_tracker.get_summary()
                    print(f"\\n📍 Processing {i+1}/{len(locations)}: {location.name}")
                    print(f"   Progress: {progress['progress_percentage']:.1f}% | "
                          f"ETA: {progress['eta_minutes']:.1f}min | "
                          f"Success Rate: {progress['success_rate']:.1f}")
                
                # Process individual location
                enhanced_location = self._process_single_location(location)
                enhanced_locations.append(enhanced_location)
                
                # Update progress
                success = enhanced_location.engaging_story is not None
                self.progress_tracker.update(location.name, success)
                
                if not success:
                    self.failed_locations.append({
                        'name': location.name,
                        'reason': 'Story generation failed'
                    })
                
                # Save progress periodically
                if (i + 1) % self.processing_config.save_progress_interval == 0:
                    print(f"   💾 Progress checkpoint: {i+1} locations processed")
                
                # Backup periodically
                if (self.processing_config.backup_enabled and 
                    (i + 1) % self.processing_config.backup_interval == 0):
                    self._create_progress_backup(enhanced_locations, i + 1)
                
                # Rate limiting
                time.sleep(self.processing_config.delay_between_requests)
                
            except Exception as e:
                print(f"❌ Error processing {location.name}: {e}")
                
                # Add failed location with original data
                enhanced_locations.append(location)
                self.progress_tracker.update(location.name, False)
                self.failed_locations.append({
                    'name': location.name,
                    'reason': str(e)
                })
                
                if not self.processing_config.continue_on_error:
                    raise e
        
        return enhanced_locations
    
    def _process_single_location(self, location: HistoricalLocation) -> HistoricalLocation:
        """Process a single location to add stories and fun facts."""
        
        try:
            # Extract story elements
            story_elements = self.extractor.extract_elements(
                location.historical_content, 
                location.name
            )
            
            # Generate story
            story_result = self.generator.generate_story(location, story_elements)
            
            # Generate fun facts
            fun_facts = self.generator.generate_fun_facts(location, story_elements)
            
            # Update location with generated content
            if story_result.success:
                location.engaging_story = story_result.story
                location.story_metadata = story_result.metadata.to_dict() if story_result.metadata else None
            
            location.fun_facts = fun_facts if fun_facts else []
            
            return location
            
        except Exception as e:
            print(f"   ⚠️  Processing failed: {e}")
            # Return original location if processing fails
            return location
    
    def _create_output_data(self, original_data: Dict, enhanced_locations: List[HistoricalLocation]) -> Dict:
        """Create the output data structure."""
        
        # Convert enhanced locations back to dictionaries
        enhanced_places = [location.to_dict() for location in enhanced_locations]
        
        # Update metadata
        original_metadata = original_data.get('metadata', {})
        enhanced_metadata = original_metadata.copy()
        enhanced_metadata.update({
            'story_generation': {
                'processed_at': datetime.now().isoformat(),
                'processor_version': '1.0',
                'story_config': asdict(self.story_config),
                'processing_summary': self.progress_tracker.get_summary() if self.progress_tracker else {}
            }
        })
        
        return {
            'metadata': enhanced_metadata,
            'places': enhanced_places
        }
    
    def _save_output_data(self, data: Dict, output_file: str) -> bool:
        """Save the enhanced data to output file."""
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Successfully saved enhanced data to {output_file}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to save output file: {e}")
            return False
    
    def _create_progress_backup(self, processed_locations: List[HistoricalLocation], count: int):
        """Create a backup of progress."""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"backup_progress_{timestamp}_{count}items.json"
        
        backup_data = {
            'backup_info': {
                'created_at': datetime.now().isoformat(),
                'items_processed': count,
                'total_items': self.progress_tracker.total_items if self.progress_tracker else 0
            },
            'processed_locations': [loc.to_dict() for loc in processed_locations]
        }
        
        try:
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=2, ensure_ascii=False)
            print(f"   💾 Progress backup saved: {backup_file}")
        except Exception as e:
            print(f"   ⚠️  Failed to create backup: {e}")
    
    def _generate_final_report(self) -> Dict:
        """Generate a comprehensive final report."""
        
        if not self.progress_tracker:
            return {}
        
        summary = self.progress_tracker.get_summary()
        
        # Analyze failures
        failure_analysis = {}
        if self.failed_locations:
            failure_reasons = {}
            for failure in self.failed_locations:
                reason = failure['reason']
                failure_reasons[reason] = failure_reasons.get(reason, 0) + 1
            failure_analysis = {
                'total_failures': len(self.failed_locations),
                'failure_reasons': failure_reasons,
                'failed_location_names': [f['name'] for f in self.failed_locations]
            }
        
        return {
            'processing_summary': summary,
            'failure_analysis': failure_analysis,
            'quality_metrics': {
                'total_processed': summary['processed_items'],
                'success_rate': summary['success_rate'],
                'processing_time_minutes': summary['elapsed_minutes']
            }
        }

def main():
    """Main entry point for batch processing."""
    
    # Configuration
    story_config = StoryConfig(
        max_story_length=200,
        max_fun_fact_length=50,
        audience="general",
        tone="engaging"
    )
    
    processing_config = ProcessingConfig(
        delay_between_requests=1.0,  # Reduced delay for faster processing
        continue_on_error=True,
        save_progress_interval=10,
        backup_interval=25
    )
    
    # Initialize processor
    processor = TourismStoryBatchProcessor(
        story_config=story_config,
        processing_config=processing_config
    )
    
    # Process the data
    input_file = '/Users/richy/code/tourguide/research/data/sf_historical_places.json'
    
    print("🚀 Tourism Story Generation - Batch Processing")
    print("=" * 60)
    print(f"📁 Input file: {input_file}")
    print(f"⚙️  Story config: {story_config.max_story_length} max words, {story_config.audience} audience")
    print(f"⚙️  Processing: {processing_config.delay_between_requests}s delay, backup every {processing_config.backup_interval} items")
    
    # Confirm processing
    user_input = input("\\n🤔 Continue with batch processing? (y/N): ").strip().lower()
    if user_input not in ['y', 'yes']:
        print("❌ Batch processing cancelled by user.")
        return
    
    # Run processing
    result = processor.process_all_locations(input_file)
    
    # Print final report
    print("\\n" + "=" * 60)
    print("📊 FINAL REPORT")
    print("=" * 60)
    
    if result['success']:
        summary = result['summary']
        print(f"✅ Processing completed successfully!")
        print(f"📁 Output file: {result['output_file']}")
        print(f"📈 Success rate: {summary['quality_metrics']['success_rate']:.1%}")
        print(f"⏱️  Total time: {summary['quality_metrics']['processing_time_minutes']:.1f} minutes")
        
        if result['failed_locations']:
            print(f"⚠️  Failed locations: {len(result['failed_locations'])}")
            for failure in result['failed_locations'][:5]:  # Show first 5 failures
                print(f"   - {failure['name']}: {failure['reason']}")
    else:
        print(f"❌ Processing failed: {result['error']}")

if __name__ == "__main__":
    main()