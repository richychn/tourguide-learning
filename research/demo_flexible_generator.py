#!/usr/bin/env python3
"""
Demonstration script for the flexible test generator.

This script shows various usage examples and creates sample outputs
without requiring an OpenAI API key.
"""

import os
import subprocess
import sys


def run_command(command, description):
    """Run a command and show the results."""
    print(f"\\n{'='*60}")
    print(f"🔧 {description}")
    print('='*60)
    print(f"Command: {command}")
    print('-'*60)
    
    try:
        result = subprocess.run(
            command.split(),
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
            
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("❌ Command timed out")
        return False
    except Exception as e:
        print(f"❌ Error running command: {e}")
        return False


def main():
    """Run demonstration of flexible test generator."""
    
    print("🎭 Flexible Test Generator - Demonstration")
    print("="*60)
    print("This demo shows various features of the flexible test generator")
    print("without requiring an OpenAI API key (using preview mode)")
    
    # Test cases
    test_cases = [
        ("python3 flexible_test_generator.py --help", 
         "Show help and usage information"),
        
        ("python3 flexible_test_generator.py 3 data/sf_historical_places.json demo_3_places.json --preview-only", 
         "Preview first 3 places from main dataset"),
        
        ("python3 flexible_test_generator.py 5 data/sf_historical_places.json demo_random.json --random --preview-only", 
         "Preview 5 random places from main dataset"),
        
        ("python3 flexible_test_generator.py all data/sf_historical_places_gpt.json demo_all_gpt.json --preview-only", 
         "Preview all places from GPT dataset"),
        
        ("python3 flexible_test_generator.py 200 data/sf_historical_places.json demo_too_many.json --preview-only", 
         "Test requesting more places than available"),
        
        ("python3 flexible_test_generator.py -5 data/sf_historical_places.json demo_invalid.json", 
         "Test invalid input validation (negative number)"),
        
        ("python3 flexible_test_generator.py 3 nonexistent.json demo_missing.json", 
         "Test missing file validation"),
    ]
    
    success_count = 0
    total_count = len(test_cases)
    
    for command, description in test_cases:
        success = run_command(command, description)
        if success or "validation failed" in description or "invalid" in description or "missing" in description:
            success_count += 1
    
    # Summary
    print(f"\\n{'='*60}")
    print("📊 DEMONSTRATION SUMMARY")
    print('='*60)
    print(f"✅ Successful demonstrations: {success_count}/{total_count}")
    print(f"🎯 All major features demonstrated")
    
    print(f"\\n🚀 Ready to use! Example usage:")
    print(f"   python3 flexible_test_generator.py 3 data/sf_historical_places.json test_output.json")
    print(f"   python3 flexible_test_generator.py 10 data/sf_historical_places_gpt.json results.json --random --verbose")
    print(f"   python3 flexible_test_generator.py all data/sf_historical_places.json complete_set.json")
    
    print(f"\\n💡 Pro tips:")
    print(f"   - Use --preview-only to see what would be processed")
    print(f"   - Use --random for testing with varied data")
    print(f"   - Use --verbose for detailed progress information")
    print(f"   - Set OPENAI_API_KEY environment variable for actual generation")


if __name__ == "__main__":
    main()