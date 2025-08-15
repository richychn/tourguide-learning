#!/usr/bin/env python3
"""
Test script for fun facts extraction functionality.
"""

import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fun_facts import FunFactExtractor, FunFact
from story_base import HistoricalLocation
from story_config import StoryConfig

def test_fun_fact_extraction():
    """Test basic fun fact extraction."""
    
    # Sample location for testing
    location = HistoricalLocation(
        name="Test Location",
        coordinates=(37.7749, -122.4194),
        description="A test location",
        historical_content="This location was first built in 1950. The design was created by John Smith, a famous architect. It cost $100,000 to build."
    )
    
    config = StoryConfig()
    extractor = FunFactExtractor(config)
    
    try:
        facts = extractor.extract_fun_facts(location, num_facts=2)
        print(f"✅ Extracted {len(facts)} facts:")
        for i, fact in enumerate(facts, 1):
            print(f"  {i}. {fact.fact}")
        return True
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_fact_validation():
    """Test fact validation logic."""
    
    config = StoryConfig()
    extractor = FunFactExtractor(config)
    
    # Test cases
    test_cases = [
        ("Did you know this building was constructed in 1950?", True),
        ("d took over a decade to come to fruitio.", False),
        ("Short.", False),
        ("This is a proper sentence with enough words to pass validation.", True),
    ]
    
    print("Testing fact validation:")
    all_passed = True
    for fact, expected in test_cases:
        result = extractor._is_complete_sentence(fact)
        status = "✅" if result == expected else "❌"
        print(f"  {status} '{fact}' -> {result} (expected {expected})")
        if result != expected:
            all_passed = False
    
    return all_passed

if __name__ == "__main__":
    print("🧪 Testing Fun Facts Functionality")
    print("=" * 50)
    
    test1 = test_fun_fact_extraction()
    test2 = test_fact_validation()
    
    if test1 and test2:
        print("\n✅ All tests passed!")
    else:
        print("\n❌ Some tests failed!")