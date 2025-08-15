#!/usr/bin/env python3
"""
Flexible Test Generator for TourGuide Story Generation

A command-line script that allows testing the story generator on any number of places
from any historical places JSON file with customizable output.

Usage:
    python3 flexible_test_generator.py <num_places> <input_json> <output_json>
    
Examples:
    python3 flexible_test_generator.py 3 data/sf_historical_places.json test_3_places.json
    python3 flexible_test_generator.py all data/sf_historical_places_gpt.json all_stories.json
    python3 flexible_test_generator.py 10 data/sf_historical_places.json random_10.json --random
"""

import argparse
import json
import os
import sys
import time
import random
from datetime import datetime
from typing import Dict, List, Any, Tuple, Optional
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from simple_story_generator import SimpleStoryGenerator


class FlexibleTestGenerator:
    """Flexible story generator test system with comprehensive options."""
    
    def __init__(self, continue_on_error: bool = True, verbose: bool = False):
        """Initialize the flexible test generator."""
        self.continue_on_error = continue_on_error
        self.verbose = verbose
        self.generator = None
        self.start_time = None
        self.processed_count = 0
        self.successful_places = []
        self.failed_places = []
        
    def validate_inputs(self, num_places: str, input_file: str, output_file: str) -> Tuple[bool, str]:
        """
        Validate all input parameters.
        
        Args:
            num_places: Number of places to process ("all" or integer)
            input_file: Path to input JSON file
            output_file: Path to output JSON file
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Validate num_places
        if num_places.lower() != "all":
            try:
                num_val = int(num_places)
                if num_val <= 0:
                    return False, "Number of places must be positive integer or 'all'"
            except ValueError:
                return False, "Number of places must be positive integer or 'all'"
        
        # Validate input file
        if not os.path.exists(input_file):
            return False, f"Input file does not exist: {input_file}"
        
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if 'places' not in data:
                return False, "Input JSON must have 'places' array"
            
            if not isinstance(data['places'], list):
                return False, "'places' must be an array"
                
            if len(data['places']) == 0:
                return False, "No places found in input file"
                
        except json.JSONDecodeError as e:
            return False, f"Invalid JSON in input file: {e}"
        except Exception as e:
            return False, f"Error reading input file: {e}"
        
        # Validate output file directory
        output_dir = os.path.dirname(os.path.abspath(output_file))
        if not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir, exist_ok=True)
            except Exception as e:
                return False, f"Cannot create output directory: {e}"
        
        if not os.access(output_dir, os.W_OK):
            return False, f"Output directory is not writable: {output_dir}"
        
        return True, ""
    
    def load_and_select_places(self, input_file: str, num_places: str, random_selection: bool = False) -> Tuple[List[Dict], Dict]:
        """
        Load input file and select places to process.
        
        Args:
            input_file: Path to input JSON file
            num_places: Number of places ("all" or integer)
            random_selection: Whether to randomly sample places
            
        Returns:
            Tuple of (selected_places, input_metadata)
        """
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        all_places = data['places']
        input_metadata = data.get('metadata', {})
        
        if num_places.lower() == "all":
            selected_places = all_places.copy()
        else:
            requested_count = int(num_places)
            available_count = len(all_places)
            
            if requested_count > available_count:
                print(f"⚠️  Warning: Requested {requested_count} places, but only {available_count} available")
                requested_count = available_count
            
            if random_selection:
                selected_places = random.sample(all_places, requested_count)
                print(f"🎲 Randomly selected {requested_count} places from {available_count} available")
            else:
                selected_places = all_places[:requested_count]
                print(f"📋 Selected first {requested_count} places from {available_count} available")
        
        return selected_places, input_metadata
    
    def backup_existing_file(self, output_file: str) -> bool:
        """
        Create backup of existing output file.
        
        Args:
            output_file: Path to output file
            
        Returns:
            True if backup created or not needed, False if failed
        """
        if not os.path.exists(output_file):
            return True  # No backup needed
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"{output_file}.backup_{timestamp}"
        
        try:
            import shutil
            shutil.copy2(output_file, backup_file)
            print(f"💾 Created backup: {backup_file}")
            return True
        except Exception as e:
            print(f"⚠️  Warning: Could not create backup: {e}")
            return False
    
    def process_places(self, places: List[Dict], show_preview: bool = True) -> List[Dict]:
        """
        Process selected places through story generation.
        
        Args:
            places: List of place dictionaries to process
            show_preview: Whether to show content previews
            
        Returns:
            List of processed place dictionaries
        """
        total_places = len(places)
        processed_places = []
        
        # Initialize generator
        try:
            if not self.generator:
                self.generator = SimpleStoryGenerator()
                print("✅ Story generator initialized")
        except Exception as e:
            print(f"❌ Failed to initialize generator: {e}")
            return []
        
        self.start_time = datetime.now()
        
        for i, place in enumerate(places):
            place_name = place.get('name', f'Place {i+1}')
            
            try:
                # Progress update
                progress_pct = (i / total_places) * 100
                elapsed_minutes = (datetime.now() - self.start_time).total_seconds() / 60
                
                if total_places > 1:
                    # Calculate ETA
                    if i > 0:
                        rate = i / elapsed_minutes if elapsed_minutes > 0 else 0
                        remaining_places = total_places - i
                        eta_minutes = remaining_places / rate if rate > 0 else 0
                        print(f"\\n📍 Processing {i+1}/{total_places}: {place_name}")
                        print(f"   Progress: {progress_pct:.1f}% | Elapsed: {elapsed_minutes:.1f}min | ETA: {eta_minutes:.1f}min")
                    else:
                        print(f"\\n📍 Processing {i+1}/{total_places}: {place_name}")
                        print(f"   Progress: {progress_pct:.1f}% | Elapsed: {elapsed_minutes:.1f}min")
                else:
                    print(f"\\n📍 Processing: {place_name}")
                
                # Generate content
                result = self.generator.generate_content(place)
                processed_places.append(result)
                
                self.processed_count += 1
                self.successful_places.append(place_name)
                
                # Show preview if requested
                if show_preview:
                    story_preview = result['engaging_story'][:100] + "..." if len(result['engaging_story']) > 100 else result['engaging_story']
                    facts_count = len(result['fun_facts'])
                    
                    print(f"   ✅ Story: {len(result['engaging_story'])} chars")
                    print(f"   ✅ Facts: {facts_count} generated")
                    
                    if self.verbose:
                        print(f"   📖 Preview: {story_preview}")
                        print(f"   🎯 First fact: {result['fun_facts'][0][:80]}..." if result['fun_facts'] else "   🎯 No facts generated")
                
            except Exception as e:
                error_msg = str(e)
                print(f"   ❌ Error processing {place_name}: {error_msg}")
                
                # Create error result
                error_result = {
                    'name': place_name,
                    'coordinates': place.get('coordinates', {}),
                    'engaging_story': f'Error generating story for {place_name}',
                    'fun_facts': [f'Error generating facts for {place_name}']
                }
                
                processed_places.append(error_result)
                self.failed_places.append({
                    'name': place_name,
                    'error': error_msg
                })
                
                if not self.continue_on_error:
                    print(f"❌ Stopping due to error (--continue-on-error not set)")
                    break
        
        return processed_places
    
    def create_output_data(self, processed_places: List[Dict], input_metadata: Dict, 
                          input_file: str, num_places: str) -> Dict:
        """
        Create the final output data structure.
        
        Args:
            processed_places: List of processed place dictionaries
            input_metadata: Metadata from input file
            input_file: Path to input file
            num_places: Original num_places parameter
            
        Returns:
            Complete output data dictionary
        """
        elapsed_minutes = (datetime.now() - self.start_time).total_seconds() / 60 if self.start_time else 0
        success_rate = (len(self.successful_places) / len(processed_places)) * 100 if processed_places else 0
        
        metadata = {
            'generated_at': datetime.now().isoformat(),
            'input_file': input_file,
            'total_places_in_input': input_metadata.get('total_places', 'unknown'),
            'places_requested': num_places,
            'places_processed': len(processed_places),
            'successful_places': len(self.successful_places),
            'failed_places': len(self.failed_places),
            'success_rate_pct': round(success_rate, 1),
            'processing_time_minutes': round(elapsed_minutes, 2),
            'system': 'flexible_test_generator'
        }
        
        # Add original source info if available
        if input_metadata:
            metadata.update({
                'original_source': input_metadata.get('source', 'Unknown'),
                'original_content_source': input_metadata.get('content_source', 'Unknown'),
                'original_location': input_metadata.get('location', 'Unknown')
            })
        
        processing_log = {
            'successful_places': self.successful_places,
            'failed_places': self.failed_places
        }
        
        return {
            'metadata': metadata,
            'places': processed_places,
            'processing_log': processing_log
        }
    
    def save_output(self, output_data: Dict, output_file: str) -> bool:
        """
        Save output data to file.
        
        Args:
            output_data: Complete output data dictionary
            output_file: Path to output file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
            
            print(f"\\n💾 Results saved to: {output_file}")
            return True
            
        except Exception as e:
            print(f"\\n❌ Failed to save output: {e}")
            return False
    
    def print_summary(self, output_data: Dict):
        """Print final processing summary."""
        metadata = output_data['metadata']
        
        print("\\n" + "=" * 60)
        print("📊 PROCESSING SUMMARY")
        print("=" * 60)
        print(f"✅ Successful: {metadata['successful_places']}/{metadata['places_processed']} ({metadata['success_rate_pct']}%)")
        print(f"⏱️  Processing time: {metadata['processing_time_minutes']} minutes")
        print(f"📁 Output saved to: {metadata.get('output_file', 'unknown')}")
        
        if self.failed_places:
            print(f"\\n❌ Failed places: {len(self.failed_places)}")
            for failure in self.failed_places[:3]:  # Show first 3 failures
                error_preview = failure['error'][:100] + "..." if len(failure['error']) > 100 else failure['error']
                print(f"   - {failure['name']}: {error_preview}")
            
            if len(self.failed_places) > 3:
                print(f"   ... and {len(self.failed_places) - 3} more")


def create_argument_parser() -> argparse.ArgumentParser:
    """Create and configure argument parser."""
    parser = argparse.ArgumentParser(
        description="Flexible test generator for TourGuide story generation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s 3 data/sf_historical_places.json test_3_places.json
  %(prog)s all data/sf_historical_places_gpt.json all_stories.json
  %(prog)s 10 data/sf_historical_places.json random_10.json --random --verbose
  %(prog)s 5 data/sf_historical_places.json preview_test.json --preview-only
        """
    )
    
    # Required arguments
    parser.add_argument(
        'num_places',
        help='Number of places to process (positive integer or "all")'
    )
    parser.add_argument(
        'input_json',
        help='Path to input JSON file with historical places'
    )
    parser.add_argument(
        'output_json',
        help='Path to output JSON file for results'
    )
    
    # Optional flags
    parser.add_argument(
        '--random',
        action='store_true',
        help='Randomly select places instead of first N'
    )
    parser.add_argument(
        '--continue-on-error',
        action='store_true',
        default=True,
        help='Continue processing if individual places fail (default: True)'
    )
    parser.add_argument(
        '--stop-on-error',
        action='store_true',
        help='Stop processing on first error'
    )
    parser.add_argument(
        '--backup-existing',
        action='store_true',
        help='Backup existing output file before overwriting'
    )
    parser.add_argument(
        '--preview-only',
        action='store_true',
        help='Show what would be processed without actual generation'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Show detailed progress and intermediate results'
    )
    parser.add_argument(
        '--no-preview',
        action='store_true',
        help='Don\'t show content previews during processing'
    )
    
    return parser


def main():
    """Main entry point."""
    parser = create_argument_parser()
    args = parser.parse_args()
    
    print("🧪 TourGuide Flexible Test Generator")
    print("=" * 60)
    
    # Handle conflicting options
    continue_on_error = args.continue_on_error and not args.stop_on_error
    show_preview = not args.no_preview
    
    # Initialize generator
    generator = FlexibleTestGenerator(
        continue_on_error=continue_on_error,
        verbose=args.verbose
    )
    
    # Validate inputs
    print("🔍 Validating inputs...")
    is_valid, error_msg = generator.validate_inputs(args.num_places, args.input_json, args.output_json)
    
    if not is_valid:
        print(f"❌ Validation failed: {error_msg}")
        sys.exit(1)
    
    print("✅ Input validation passed")
    
    # Load and select places
    print("📂 Loading and selecting places...")
    try:
        selected_places, input_metadata = generator.load_and_select_places(
            args.input_json, 
            args.num_places, 
            args.random
        )
    except Exception as e:
        print(f"❌ Failed to load places: {e}")
        sys.exit(1)
    
    print(f"📊 Selected {len(selected_places)} places for processing")
    
    # Preview mode
    if args.preview_only:
        print("\\n👁️  PREVIEW MODE - Showing selected places:")
        for i, place in enumerate(selected_places[:10]):  # Show first 10
            print(f"  {i+1}. {place.get('name', 'Unknown')}")
        
        if len(selected_places) > 10:
            print(f"  ... and {len(selected_places) - 10} more")
        
        print(f"\\n📝 Would save results to: {args.output_json}")
        print("\\n✨ Use without --preview-only to actually process these places")
        return
    
    # Backup existing file
    if args.backup_existing:
        generator.backup_existing_file(args.output_json)
    
    # Process places
    print("\\n🚀 Starting story generation...")
    
    try:
        processed_places = generator.process_places(selected_places, show_preview)
        
        if not processed_places:
            print("❌ No places were successfully processed")
            sys.exit(1)
        
        # Create output data
        output_data = generator.create_output_data(
            processed_places, 
            input_metadata, 
            args.input_json, 
            args.num_places
        )
        output_data['metadata']['output_file'] = args.output_json
        
        # Save results
        success = generator.save_output(output_data, args.output_json)
        
        if not success:
            sys.exit(1)
        
        # Print summary
        generator.print_summary(output_data)
        
        print("\\n🎉 Processing completed successfully!")
        
    except KeyboardInterrupt:
        print("\\n\\n⏹️  Processing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\\n❌ Processing failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()