# TourGuide Research Project

## Project Overview
This research directory supports the development of a consumer application that tells stories of historical buildings when users walk near them. The app will provide location-based historical narratives triggered by proximity to significant architectural and historical sites.

## Research Objectives
- Collect geographic data for historical buildings and landmarks
- Gather historical narratives, stories, and contextual information
- Research location-based triggering mechanisms and proximity detection
- Compile data sources for historical building information
- Investigate content delivery and storytelling formats

## Data Collection Focus Areas
- **Geographic Data**: Coordinates, boundaries, and location metadata for historical buildings
- **Historical Content**: Stories, timelines, architectural details, cultural significance
- **Multimedia Assets**: Images, audio clips, historical documents
- **Metadata**: Building categories, time periods, accessibility information

## Research Guidelines
- Prioritize publicly available and properly licensed data sources
- Focus on verifiable historical information from credible sources
- Consider scalability for multiple cities/regions
- Document data sources and licensing requirements
- Consider user experience and content delivery formats

## Common Tasks
- Data source research and evaluation
- Geographic data processing and validation
- Historical content compilation and fact-checking
- API research for location services and historical databases

## Story Generation System (Simplified DSPy Approach)

### System Overview
The story generation system transforms raw historical content into engaging stories and fun facts for tourists. The system uses DSPy with OpenAI to handle the heavy lifting of content transformation, following the principle of simplicity over complexity.

### Core Architecture
**Input**: Historical places with coordinates and detailed historical content
**Output**: Engaging stories + fun facts optimized for mobile tourism app users
**Processing**: Two simple DSPy signatures handle all content transformation

### Key Design Principles
1. **DSPy-First**: Let the LLM handle extraction, transformation, and quality control
2. **Minimal Complexity**: Avoid over-engineering with complex pipelines and fallbacks
3. **Trust the Model**: Modern LLMs are capable - trust them to do good work
4. **Clean Output**: Focus on essential fields only (name, coordinates, story, fun_facts)

### Data Flow Process
```
Raw Historical Content → DSPy Story Generation → DSPy Fun Facts → Clean JSON Output
```

### Step-by-Step Implementation Process

#### Step 1: Input Data Structure
**Source**: `data/sf_historical_places.json` (133 SF historical locations)
**Required Fields**: 
- `name`: Location name
- `coordinates`: {latitude, longitude}  
- `historical_content`: Detailed historical information from Exa API

#### Step 2: Story Generation 
**DSPy Signature**: `StoryGeneration`
- **Input**: `historical_content` (full text), `location_name`
- **Output**: `engaging_story` (150-250 words, narrative style)
- **Goal**: Transform historical facts into compelling tourist-friendly narrative

**Story Requirements**:
- Engaging and accessible for general tourists
- 30-60 second reading time (150-250 words)
- Narrative style with emotional hooks and vivid imagery
- Include interesting historical details but make them engaging
- Suitable for mobile reading while walking

#### Step 3: Fun Facts Generation (Enhanced with Emotional Variety)
**DSPy Signature**: `FunFactGeneration`  
- **Input**: `historical_content` (full text), `location_name`
- **Output**: `fun_fact` (single fact, called 3 times with emotional variety)
- **Goal**: Extract surprising, memorable facts that delight tourists with emotional variety

**Enhanced Approach**:
- Generate **one fact at a time** (eliminates parsing issues)
- **Emotional variety**: Three different tones per location
  1. "Shocking and jaw-dropping" fact
  2. "Surprising and mind-blowing" fact  
  3. "Fascinating and eye-opening" fact
- **Result**: Three distinct, complete facts with varied emotional appeal

**Fun Facts Requirements**:
- 3 varied facts per location
- 20-50 words each
- Start with engaging phrases ("Did you know...", "Surprisingly...", etc.)
- Focus on surprising, little-known, or counterintuitive information
- Easy to remember and share

#### Step 4: Output Format
**Clean JSON Structure**:
```json
{
  "metadata": {
    "generated_at": "2025-08-12T21:12:20",
    "locations_count": 133,
    "fields": ["name", "coordinates", "engaging_story", "fun_facts"]
  },
  "places": [
    {
      "name": "Dragon's Gate",
      "coordinates": {
        "latitude": 37.7906877,
        "longitude": -122.4055936
      },
      "engaging_story": "As you stand before the majestic Dragon's Gate...",
      "fun_facts": [
        "Did you know the Dragon Gate features 120 decorative ceramic tiles donated by the Republic of China?",
        "Did you know it took over a decade of planning before construction began in 1969?",
        "Did you know the gate cost $70,000 to build, significantly over the original $35,000 budget?"
      ]
    }
  ]
}
```

### Implementation Files

#### Core Implementation (1 file)
**`simple_story_generator.py`**:
- Contains both DSPy signatures with emotional variety enhancement
- Handles DSPy configuration with .env file support
- Processes single location: historical_content → story + 3 varied facts
- Clean, minimal implementation

#### Batch Processing (1 file)  
**`simple_batch_processor.py`**:
- Loads `data/sf_historical_places_gpt.json` (high-quality research content)
- Processes all 133 locations using simple_story_generator
- Saves to `data/sf_historical_places_gpt_stories_and_facts.json`
- Progress tracking and error handling

#### Development & Testing Tools
**`flexible_test_generator.py`**:
- Command-line tool for testing any number of places from any JSON file
- Usage: `python3 flexible_test_generator.py <num_places> <input_json> <output_json>`
- Features: random sampling, preview mode, progress tracking, verbose output
- Perfect for development workflows and quality assurance

#### Configuration & Environment
**`.env` file support**:
- All scripts automatically load configuration from `.env` file
- Supports: `OPENAI_API_KEY`, `DSPY_MODEL`, `DSPY_CACHEDIR`
- No need to manually set environment variables

### DSPy Signature Specifications

#### StoryGeneration Signature
```python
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
```

#### FunFactGeneration Signature  
```python
class FunFactGeneration(dspy.Signature):
    """Extract shocking fun facts from historical content."""
    
    historical_content = dspy.InputField(
        desc="Detailed historical information about the location"
    )
    location_name = dspy.InputField(
        desc="Name of the historical location"  
    )
    
    fun_facts = dspy.OutputField(
        desc="Exactly 3 shocking or truly surprising facts that would make people gasp. Each fact should be 20-50 words, start with engaging phrases like 'Did you know', and focus on counterintuitive or genuinely unexpected information that challenges assumptions."
    )
```

### Error Handling Strategy
**Simple Approach**: Assume OpenAI API key is always available, raise clear error if missing. If DSPy fails for a location, log the error and continue. No complex fallbacks or backup systems.
**Rationale**: Modern LLMs are reliable. Complex fallback systems add unnecessary complexity. Fail fast if API access is unavailable.

### Quality Control
**Trust DSPy**: The signatures are designed with clear requirements. Let the LLM handle quality.
**Post-Processing**: Minimal - just ensure facts are properly formatted as a list.

### Success Metrics
- **Coverage**: Successfully process all 133 locations
- **Quality**: Stories are engaging and facts are interesting (human review)
- **Format**: Clean JSON output with only essential fields
- **Simplicity**: Implementation is maintainable and easy to understand

This simplified approach replaces the previous complex multi-module system with a clean, DSPy-first implementation that trusts the LLM to do quality work.