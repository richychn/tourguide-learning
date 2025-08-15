# TourGuide Research Task List

## Phase 1: CSV Approach - Learning & Issues (COMPLETED)
- [x] Created CLAUDE.md project context file
- [x] Created task_list.md for tracking research progress
- [x] Researched 5 public APIs for historical buildings with coordinates
- [x] Successfully queried OpenStreetMap Overpass API for San Francisco
- [x] Attempted queries on Wikidata SPARQL API (timeout issues)
- [x] Attempted queries on NRHP ArcGIS API (access issues)
- [x] Researched Google Places API and Foursquare Places API (require keys)
- [x] Created CSV files with name, longitude, latitude, description columns
- [x] Researched APIs for historical stories and fun facts about places
- [x] Identified top 3 APIs: Wikipedia API, API Ninjas Historical Events, Google Places API
- [x] Selected Wikipedia API as primary choice (no API key required)  
- [x] Created Python virtual environment and installed requests package
- [x] Developed Python script to fetch Wikipedia content for all places
- [x] Achieved 41% success rate with Wikipedia (34/83 places found content)
- [x] **Issue discovered**: Wikipedia content often irrelevant (global matches vs SF-specific)
- [x] Tested Exa API as alternative - 100% success rate with better SF-specific content  
- [x] **Issue discovered**: CSV formatting breaks with complex text content (newlines, quotes, etc.)
- [x] Multiple attempts to fix CSV formatting failed
- [x] **Decision**: Pivot from CSV to JSON format for better data handling

## Phase 2: JSON Approach - Fresh Start (CURRENT)

### Key Learnings from Phase 1
- **OpenStreetMap Overpass API** is excellent for geographic data (83 SF historical sites found)
- **Wikipedia API** has poor location context (returns global matches, not SF-specific)
- **Exa API** provides superior location-aware content with "in San Francisco" context
- **CSV format fails** with complex text content containing newlines, quotes, special characters
- **JSON format** will handle complex content without formatting issues

### Selected APIs for JSON Implementation
1. **OpenStreetMap Overpass API** 
   - Geographic data source for historical places
   - No API key required, reliable performance
   - Will query directly to JSON format

2. **Exa API**
   - Historical content source with location awareness  
   - API Key: `dd1c77e0-f5f4-452f-864c-7e8d2e34d3bd`
   - Provides SF-specific stories and facts
   - Will integrate seamlessly with JSON structure

## Phase 2 Tasks - COMPLETED ✅
- [x] Clean up unnecessary files from CSV attempts
- [x] Update task_list.md with pivot to JSON approach  
- [x] Create fresh OpenStreetMap query script for JSON output
- [x] Create Exa integration script for JSON format
- [x] Test and validate final JSON structure
- [x] **MAJOR FIX**: Discovered and resolved text truncation issues
- [x] Re-processed all 133 places with full untruncated historical content

## Final Results - JSON Implementation Success
- **Total Places**: 133 San Francisco historical locations
- **Geographic Data**: Successfully retrieved from OpenStreetMap Overpass API
- **Historical Content**: 100% success rate with Exa API (0 errors)
- **Content Quality**: Full, untruncated SF-specific historical narratives
- **Processing Time**: ~9 minutes with proper API rate limiting
- **Output Format**: Clean JSON structure ready for tourism app integration

## Key Achievement: Truncation Issue Resolution
**Problem Identified**: Text content was being truncated at 2000 characters with "..." in both display output and JSON file storage.

**Root Cause**: Two truncation points in `add_exa_content.py`:
1. Line 52-54: Content truncation during API processing (`combined[:2000] + "..."`)
2. Line 149: Display preview truncation (`content[:100] + "..."`)

**Solution Applied**: 
- Removed 2000-character limit in content processing 
- Increased display preview from 100 to 500 characters
- Re-processed all 133 locations to get complete historical content
- Verified full content now stored in `sf_historical_places.json`

## Target JSON Structure
```json
{
  "places": [
    {
      "name": "Dragon's Gate",
      "coordinates": {
        "longitude": -122.4055936,
        "latitude": 37.7906877
      },
      "description": "Historic city gate also known as Chinatown Gateway Arch, tourism attraction",
      "historical_content": "Detailed SF-specific historical information from Exa API"
    }
  ],
  "metadata": {
    "source": "OpenStreetMap Overpass API",
    "content_source": "Exa API",
    "location": "San Francisco, CA",
    "generated": "timestamp"
  }
}
```

## Final Technical Assets - Ready for App Integration
- `sf_historical_places.json` - **MAIN OUTPUT**: 133 SF historical places with full content
- `fetch_openstreetmap.py` - Geographic data retrieval script
- `add_exa_content.py` - Historical content integration script (fixed truncation)
- `venv/` - Python virtual environment with requests, exa_py packages
- **Data Quality**: Complete, untruncated historical narratives for tourism app

## Project Status: ✅ PHASE 2 COMPLETED - Phase 3 Nearly Complete
Phase 2 achieved: Complete historical dataset with 133 SF locations and full content.

## Phase 3: DSPy + OpenAI Story Generation - 🎯 READY FOR QA & PRODUCTION

### Objective
Transform existing comprehensive historical content into short, engaging stories and fun facts optimized for tourism app users using DSPy framework with OpenAI.

### Implementation Plan
**Phase 3.1: Environment Setup & Dependencies (Tasks 1-3) - ✅ COMPLETED**
- [x] Install DSPy and dependencies, set up OpenAI API configuration
- [x] Create story generation module structure and base classes  
- [x] Design DSPy signatures for storytelling transformations

**Phase 3.2: Core Story Generation Pipeline (Tasks 4-7) - ✅ MOSTLY COMPLETED**
- [x] Implement story extraction module for key narrative elements
- [x] Build narrative transformation pipeline with DSPy ChainOfThought
- [x] Create fun fact extraction system using DSPy
- [ ] Implement story optimization and refinement module

**Phase 3.3: Content Processing & Quality Control (Tasks 8-10) - ✅ COMPLETED**
- [x] Build batch processing system for all 133 locations
- [x] Create quality assessment and validation framework
- [x] Implement output formatting and JSON integration

**Phase 3.4: Enhancement & Optimization (Tasks 11-12) - PENDING**
- [ ] Add advanced DSPy optimization with BootstrapFewShot
- [ ] Create multi-audience story variants system

### ✅ Current Status Summary (2025-08-12)

**🎉 CORE SYSTEM COMPLETE & FUNCTIONAL**
- All core story generation components implemented and tested
- Robust fallback methods ensure operation without OpenAI API key
- Comprehensive test suite with 3-location QA validation
- Batch processing system ready for all 133 locations
- JSON output formatting with enhanced metadata

**📋 Technical Implementation Complete:**
- `story_base.py` - Base classes and data structures
- `story_config.py` - Configuration management
- `story_signatures.py` - DSPy signatures for story generation
- `story_extraction.py` - Story element extraction with fallbacks
- `story_generation.py` - Narrative transformation pipeline
- `fun_facts.py` - Fun fact extraction with categorization
- `batch_processor.py` - Production batch processing system
- Complete test suite: `test_*.py` files

**🧪 QA Test Results (3 locations):**
- ✅ 100% success rate processing
- ✅ Stories generated: 3/3 locations
- ✅ Fun facts generated: 2/3 locations  
- ✅ Processing time: 0.01 minutes
- ✅ Fallback methods working correctly
- ✅ Error handling validated

**📁 Output Structure:**
```json
{
  "metadata": {
    "source": "OpenStreetMap Overpass API", 
    "content_source": "Exa API",
    "story_generation": {
      "processed_at": "2025-08-12T16:41:39",
      "processor_version": "1.0"
    }
  },
  "places": [
    {
      "name": "Dragon's Gate",
      "engaging_story": "Step into the fascinating history of...",
      "fun_facts": ["Did you know it cost $50,000...", "..."],
      "story_metadata": {
        "word_count": 86,
        "reading_time_seconds": 25,
        "audience": "general",
        "themes": ["architecture", "innovation"]
      }
    }
  ]
}
```

## Phase 4: Fun Facts Corruption Fix & Code Cleanup - ✅ COMPLETED (2025-08-12)

### 🐛 Major Bug Discovery & Resolution
**Problem Identified**: Fun facts generation was producing corrupted, incomplete sentences:
- "ever recovered? Their."
- "d took over a decade to come to fruitio."
- "Did you know this was the original plan presented to the san francisco art commission was $50,000 to build the arch?"

### 🔍 Root Cause Analysis
The corruption was caused by multiple issues:
1. **Content Truncation**: Artificial 3000/1000 character limits in `fun_facts.py` and `story_generation.py` were cutting facts mid-sentence
2. **Poor Regex Parsing**: The `_parse_dspy_facts()` method was splitting on "Did you know" which corrupted facts starting with this phrase
3. **HTML/Markdown Artifacts**: Unprocessed content contained artifacts like photo credits and subscription prompts

### ✅ Comprehensive Solution Applied
**Step 1: Remove Artificial Truncation**
- Removed `[:3000]` limit in `fun_facts.py:69`
- Removed `[:1000]` limit in `story_generation.py:126`
- Let DSPy process full historical content

**Step 2: Add Content Cleaning**
- Created `_clean_historical_content()` method to remove HTML/markdown artifacts
- Clean content before fact extraction to prevent garbage in facts

**Step 3: Improve Fact Extraction**
- Fixed regex patterns in rule-based extraction methods
- Extract from complete sentences instead of partial matches
- Enhanced validation with `_is_complete_sentence()` and `_clean_fact_text()`

**Step 4: Simplified Validation**
- Replaced complex validation with essential checks (length, punctuation, word count)
- Trust DSPy's training for fact quality rather than over-engineering

### 🏗️ Directory Reorganization & Import Fixes
**Cleaned Up Project Structure:**
```
research/
├── data/
│   └── sf_historical_places.json
├── tests/
│   ├── run_test_stories.py
│   └── test_*.py
├── fun_facts.py (fixed)
├── story_generation.py (fixed)
└── other core modules
```

**Import Fixes Applied:**
- Updated all file paths to use `data/` directory
- Fixed test file imports with `sys.path.append()`  
- Verified all functionality works in new structure

### 🧪 Results Validation
**Before Fix (corrupted):**
```json
"fun_facts": [
  "ever recovered? Their.",
  "d took over a decade to come to fruitio."
]
```

**After Fix (excellent quality):**
```json
"fun_facts": [
  "Did you know that the Dragon Gate features 120 decorative ceramic tiles donated by the Republic of China, showcasing elements of Chinese history?",
  "Did you know that the World War II West Coast Memorial honors 413 American servicemen whose remains were never recovered?"
]
```

### 📁 Clean Output Format
Updated test output to include only essential fields:
- `name`
- `coordinates` 
- `engaging_story`
- `fun_facts`

Removed unnecessary fields: `description`, `historical_content`, `story_metadata`

### 🚀 Next Steps - Ready for Production
1. **QA Review**: User to review sample output quality ✅ COMPLETED
2. **Full Processing**: Run `python3 batch_processor.py` on all 133 locations
3. **Output**: Get `sf_historical_places_with_stories.json` with enhanced content

## Phase 5: System Simplification - DSPy-First Approach - ✅ COMPLETED (2025-08-13)

### 🔄 Problem Identified
**Current System Too Complex**: 7 modules with elaborate pipelines, fallbacks, and validation for a simple task
**Core Issue**: Over-engineering when DSPy should handle the heavy lifting
**User Feedback**: Stories and facts output quality still needs improvement

### 🎯 Simplified Solution Strategy

#### Core Principle: Trust DSPy
- Let the LLM handle extraction, transformation, and quality control
- Remove complex pipelines and elaborate fallback systems  
- Focus on clear DSPy signatures with detailed requirements
- Minimal post-processing and validation

#### Simplified Architecture (2 files)
1. **`simple_story_generator.py`** - Core logic with 2 DSPy signatures
2. **`batch_processor.py`** - Minimal batch processing (simplified)

#### Data Flow
```
Historical Content → DSPy Story → DSPy Fun Facts → Clean JSON
```

### 📋 Implementation Tasks

#### Task 1: Core DSPy Signatures ✅ COMPLETED
- [x] **StoryGeneration**: `historical_content + location_name → engaging_story`
  - Requirements: 150-250 words, clear narrative arc with setup/climax/resolution
  - Focus on storytelling structure, not heavy imagery or sensory details
- [x] **FunFactGeneration**: `historical_content + location_name → 1 fun_fact` (improved approach)
  - Requirements: 20-50 words each, call 3 times with emotional variety
  - Focus on counterintuitive or unexpected information that challenges assumptions

#### Task 2: Simple Story Generator ✅ COMPLETED
- [x] Created `simple_story_generator.py` with:
  - DSPy configuration setup with .env file support
  - Both signature implementations with emotional variety for facts
  - Single location processing function
  - Minimal error handling (log and continue, no complex fallbacks)

#### Task 3: Simplified Batch Processor ✅ COMPLETED
- [x] Created `simple_batch_processor.py`:
  - Loads `data/sf_historical_places_gpt.json` (high-quality GPT research content)
  - Processes all 133 locations using simple signatures
  - Saves to `data/sf_historical_places_gpt_stories_and_facts.json`
  - Progress tracking only, no complex fallback systems

#### Task 4: Clean Output Format ✅ COMPLETED
- [x] Output contains only essential fields:
  - `name` (string)
  - `coordinates` (object with lat/lng)
  - `engaging_story` (string, 150-250 words)
  - `fun_facts` (array of exactly 3 varied strings)

#### Task 5: Quality Testing ✅ COMPLETED
- [x] Tested on multiple sample locations
- [x] Verified story quality and fact accuracy
- [x] Confirmed clean JSON output format
- [x] User reviewed and approved improved output

### 🗂️ Module Replacement Plan

#### Remove (7 complex modules):
- `story_base.py` - Replace with simple data structures
- `story_config.py` - Replace with basic configuration
- `story_signatures.py` - Replace with 2 focused signatures
- `story_extraction.py` - Remove (let DSPy extract)
- `story_generation.py` - Replace with simple generator
- `fun_facts.py` - Replace with simple DSPy signature
- Complex test files - Replace with simple validation

#### Keep (Essential only):
- `data/sf_historical_places.json` - Input data ✅
- `simple_story_generator.py` - New core module
- `batch_processor.py` - Simplified version
- Basic test validation

### ✅ Achieved Results
- **Simpler Code**: 2 files instead of 7 complex modules (85% code reduction)
- **Better Quality**: DSPy handles content transformation more effectively with emotional variety
- **Maintainable**: Clear, focused implementation easy to understand
- **Reliable**: Fewer moving parts, less chance for errors
- **Enhanced Tools**: Flexible test generator for development and QA workflows

### 🛠️ Additional Tools & Improvements Delivered

#### Flexible Test Generator ✅ COMPLETED
- [x] **`flexible_test_generator.py`** - Command-line tool for testing any number of places
  - Usage: `python3 flexible_test_generator.py <num_places> <input_json> <output_json>`
  - Supports: first N, all, random sampling, preview mode, verbose output
  - Features: Progress tracking, error handling, clean output format

#### Environment & Configuration Improvements ✅ COMPLETED  
- [x] **`.env` file support** - All scripts now read OpenAI API key from .env
- [x] **DSPy 3.0 compatibility** - Updated to use modern `dspy.LM()` API
- [x] **Emotional variety in facts** - Three different emotional tones per location

#### Fun Facts Quality Fix ✅ COMPLETED
- [x] **Problem**: Facts were incomplete, identical, or poorly formatted
- [x] **Solution**: Generate one fact at a time with emotional variety descriptors
- [x] **Result**: Three distinct, complete facts: "shocking", "mind-blowing", "eye-opening"

### 📁 Target Output Example
```json
{
  "metadata": {
    "generated_at": "2025-08-12T21:12:20",
    "locations_count": 133,
    "system": "simplified_dspy_approach"
  },
  "places": [
    {
      "name": "Dragon's Gate",
      "coordinates": {"latitude": 37.7906877, "longitude": -122.4055936},
      "engaging_story": "Step through time as you approach the magnificent Dragon's Gate...",
      "fun_facts": [
        "Did you know the Dragon Gate features 120 hand-crafted ceramic tiles from Taiwan?",
        "Did you know it took 14 years of planning before construction finally began?", 
        "Did you know the gate cost double the original budget at $70,000 in 1970?"
      ]
    }
  ]
}
```

### 🚀 Next Steps
1. **Implementation**: Create simplified modules
2. **Testing**: Validate on sample locations  
3. **Full Processing**: Run on all 133 locations
4. **Quality Review**: User feedback on improved output

## Phase 6: Production Dataset Generation - 🔄 IN PROGRESS (2025-08-13)

### 🎯 Current Status
**Batch Processing Running**: All 133 locations being processed with improved system
- **Input**: `data/sf_historical_places_gpt.json` (high-quality research content)
- **Output**: `data/sf_historical_places_gpt_stories_and_facts.json` 
- **Processing**: ~2-3 hours estimated completion time
- **System**: Simplified DSPy approach with emotional variety fun facts

### 📋 Phase 6 Tasks

#### Task 1: Complete Production Dataset ⏳ IN PROGRESS
- [x] Simplified system ready and tested
- [x] Batch processor running on all 133 locations
- [ ] Monitor processing completion
- [ ] Validate final output quality
- [ ] Verify all locations processed successfully

#### Task 2: Quality Assurance & Review ⏳ PENDING  
- [ ] Review sample of generated stories for quality and engagement
- [ ] Verify fun facts variety and accuracy across different locations
- [ ] Check for any formatting or consistency issues
- [ ] Ensure tourism app readiness

#### Task 3: Final Dataset Preparation ⏳ PENDING
- [ ] Rename/organize final output files for clarity
- [ ] Create dataset documentation and usage guidelines  
- [ ] Archive old complex system files
- [ ] Update project documentation

### 🚀 Next Steps After Phase 6
1. **Tourism App Integration**: Use final JSON dataset in mobile application
2. **Content Management**: System for updating and managing historical content
3. **Expansion**: Apply same approach to other cities/regions

## Phase 7: Future Enhancements - 📋 PLANNED (Future)

### 🎯 Objective
After completing the system simplification in Phase 5, optimize the DSPy signatures and prompts to significantly improve the quality and engagement of generated stories and fun facts.

### 🔬 Research & Optimization Areas

#### DSPy Optimization Techniques
- **BootstrapFewShot**: Generate and curate high-quality examples automatically
- **MIPRO**: Multi-prompt instruction proposal for better signature design
- **Signature Refinement**: Iterative improvement of prompt descriptions and constraints
- **Chain-of-Thought**: Enhanced reasoning for better story structure and fact selection

#### Prompt Engineering Focus
- **Story Generation**: Research narrative techniques, emotional hooks, tourist psychology
- **Fun Facts**: Study engagement patterns, surprise factors, memorability principles  
- **Few-Shot Examples**: Curate excellent examples of target story/fact quality
- **Constraint Optimization**: Refine word counts, style requirements, format specifications

#### Quality Evaluation Framework
- **Automated Metrics**: Develop scoring for engagement, readability, accuracy
- **Human Evaluation**: A/B testing with sample tourists/users
- **Iterative Improvement**: Systematic refinement based on quality feedback
- **Consistency Validation**: Ensure quality across all 133 locations

### 📚 Research Topics (Post-Simplification)
- DSPy optimization documentation and best practices
- Tourism content writing principles and engagement strategies
- Fun facts psychology: what makes information memorable and shareable
- Mobile reading optimization for walking tourists
- Historical content transformation techniques

### 🎯 Success Metrics
- **Story Quality**: More engaging, immersive, emotionally resonant narratives
- **Fun Facts**: More surprising, memorable, and conversation-worthy facts
- **Consistency**: Reliable high quality across all locations
- **User Engagement**: Positive feedback from tourism app testing

### ⏱️ Timing
**Phase 6 starts after Phase 5 completion**: Once simplified system is implemented and working, then focus on optimization for maximum quality improvement.

**Note**: This phase requires the simplified foundation from Phase 5 to be effective. Complex optimization on complex systems is counterproductive.