# Flexible Test Generator

A comprehensive command-line tool for testing the TourGuide story generation system on any number of places from any historical places JSON file.

## Quick Start

```bash
# Test 3 places from the main dataset
python3 flexible_test_generator.py 3 data/sf_historical_places.json test_output.json

# Process all places from the GPT dataset
python3 flexible_test_generator.py all data/sf_historical_places_gpt.json complete_stories.json

# Test 10 random places with detailed output
python3 flexible_test_generator.py 10 data/sf_historical_places.json random_test.json --random --verbose
```

## Prerequisites

1. **Python Environment**: Ensure you're in the research directory with the virtual environment
2. **OpenAI API Key**: Either:
   - Set `OPENAI_API_KEY` environment variable, OR
   - Add `OPENAI_API_KEY=your_key_here` to the `.env` file (recommended)
3. **Input Data**: Have historical places JSON files in the `data/` directory

The scripts automatically load configuration from the `.env` file, including:
- `OPENAI_API_KEY` - Your OpenAI API key
- `DSPY_MODEL` - DSPy model to use (default: gpt-4o-mini)
- `DSPY_CACHEDIR` - Cache directory for DSPy (optional)

## Usage

### Basic Syntax
```bash
python3 flexible_test_generator.py <num_places> <input_json> <output_json> [options]
```

### Parameters

- **`num_places`**: Number of places to process
  - Positive integer (e.g., `3`, `10`, `50`)
  - `"all"` to process all places in the file

- **`input_json`**: Path to input JSON file
  - `data/sf_historical_places.json` - Original dataset with Exa content
  - `data/sf_historical_places_gpt.json` - Enhanced dataset with GPT research
  - Any compatible JSON file with `places` array

- **`output_json`**: Path to output file for results
  - Will be created if it doesn't exist
  - Existing files can be backed up with `--backup-existing`

### Options

| Option | Description |
|--------|-------------|
| `--help` | Show help message and exit |
| `--random` | Randomly select N places instead of first N |
| `--continue-on-error` | Continue processing if individual places fail (default) |
| `--stop-on-error` | Stop processing on first error |
| `--backup-existing` | Backup existing output file before overwriting |
| `--preview-only` | Show what would be processed without actual generation |
| `--verbose` | Show detailed progress and intermediate results |
| `--no-preview` | Don't show content previews during processing |

## Examples

### Development & Testing

```bash
# Preview what would be processed (no API calls)
python3 flexible_test_generator.py 5 data/sf_historical_places.json test.json --preview-only

# Test with random sampling for variety
python3 flexible_test_generator.py 3 data/sf_historical_places.json random_test.json --random

# Detailed testing with verbose output
python3 flexible_test_generator.py 5 data/sf_historical_places_gpt.json detailed_test.json --verbose
```

### Production Testing

```bash
# Process small batch for quality review
python3 flexible_test_generator.py 10 data/sf_historical_places_gpt.json quality_check.json --backup-existing

# Process all places from a dataset
python3 flexible_test_generator.py all data/sf_historical_places_gpt.json complete_dataset.json

# Safe processing with backups and error handling
python3 flexible_test_generator.py 50 data/sf_historical_places.json batch_50.json --backup-existing --verbose
```

### Edge Case Testing

```bash
# Test with more places than available (gracefully handles)
python3 flexible_test_generator.py 200 data/sf_historical_places.json test_edge.json --preview-only

# Test error handling without API key
python3 flexible_test_generator.py 1 data/sf_historical_places.json test_error.json
```

## Output Format

The script generates clean JSON output with comprehensive metadata:

```json
{
  "metadata": {
    "generated_at": "2025-08-12T21:30:00",
    "input_file": "data/sf_historical_places.json",
    "total_places_in_input": 133,
    "places_requested": "5",
    "places_processed": 5,
    "successful_places": 5,
    "failed_places": 0,
    "success_rate_pct": 100.0,
    "processing_time_minutes": 2.1,
    "system": "flexible_test_generator",
    "original_source": "OpenStreetMap Overpass API",
    "original_content_source": "Exa API"
  },
  "places": [
    {
      "name": "Dragon's Gate",
      "coordinates": {
        "latitude": 37.7906877,
        "longitude": -122.4055936
      },
      "engaging_story": "Step through the ornate Dragon's Gate...",
      "fun_facts": [
        "Did you know the Dragon Gate features 120 ceramic tiles?",
        "Did you know it took over a decade to plan and build?",
        "Did you know it cost $70,000 in 1970 dollars?"
      ]
    }
  ],
  "processing_log": {
    "successful_places": ["Dragon's Gate", "Alcatraz Island"],
    "failed_places": []
  }
}
```

## Features

### ✅ Input Validation
- Validates file existence and JSON structure
- Checks for required `places` array
- Validates numeric parameters and output permissions

### ✅ Flexible Selection
- First N places or all places
- Random sampling option
- Graceful handling when requesting more than available

### ✅ Progress Tracking  
- Real-time progress updates
- ETA calculation for longer processes
- Success/failure statistics
- Content previews during processing

### ✅ Error Handling
- Continues processing on individual failures (configurable)
- Comprehensive error logging
- Graceful degradation without API key

### ✅ Output Management
- Clean, structured JSON output
- Comprehensive metadata and statistics  
- Optional file backup before overwriting
- Processing logs for debugging

## Troubleshooting

### Common Issues

1. **"OpenAI API key required"**
   - Set environment variable: `export OPENAI_API_KEY=your_key_here`
   - Use `--preview-only` to test without API calls

2. **"Input file does not exist"**
   - Check file path is correct
   - Ensure you're in the research directory

3. **"Validation failed"**
   - Use positive integers or "all" for num_places
   - Verify JSON file has required structure

### Tips

- Start with `--preview-only` to validate inputs
- Use `--verbose` for detailed debugging information  
- Test with small numbers before processing large batches
- Set `--backup-existing` for important output files

## Integration

This tool integrates seamlessly with the simplified TourGuide system:

- Uses the same `SimpleStoryGenerator` class
- Compatible with all existing JSON formats
- Produces output ready for tourism app integration
- Supports the same DSPy signatures and quality standards

Perfect for development, testing, and quality assurance workflows!