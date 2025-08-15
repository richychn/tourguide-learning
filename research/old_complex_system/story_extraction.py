#!/usr/bin/env python3
"""
Story extraction module for identifying key narrative elements from historical content.

This module processes raw historical content and extracts the key elements needed
for compelling storytelling: characters, events, timeline, themes, and surprises.
"""

import dspy
from typing import Dict, List, Optional, Tuple
import re
from dataclasses import dataclass
from story_signatures import StoryExtraction, ThemeExtraction
from story_base import ContentUtils

@dataclass
class StoryElements:
    """Container for extracted story elements."""
    
    key_characters: List[str]
    dramatic_events: List[str]
    surprising_facts: List[str]
    timeline: List[str]
    themes: List[str]
    emotional_tone: str
    story_angle: str
    
    def to_dict(self) -> Dict:
        return {
            'key_characters': self.key_characters,
            'dramatic_events': self.dramatic_events,
            'surprising_facts': self.surprising_facts,
            'timeline': self.timeline,
            'themes': self.themes,
            'emotional_tone': self.emotional_tone,
            'story_angle': self.story_angle
        }

class StoryElementExtractor:
    """Extract story elements using DSPy and rule-based processing."""
    
    def __init__(self, config=None):
        self.config = config
        self.content_utils = ContentUtils()
        
        # Initialize DSPy predictors
        self.story_extractor = dspy.Predict(StoryExtraction)
        self.theme_extractor = dspy.Predict(ThemeExtraction)
    
    def extract_elements(self, historical_content: str, location_name: str) -> StoryElements:
        """Extract all story elements from historical content."""
        
        # Clean and prepare content
        cleaned_content = self.content_utils.clean_text(historical_content)
        
        if not cleaned_content:
            return self._create_empty_elements()
        
        try:
            # Use DSPy to extract main story elements
            story_result = self.story_extractor(historical_content=cleaned_content)
            theme_result = self.theme_extractor(historical_content=cleaned_content)
            
            # Process and enhance extracted elements
            characters = self._process_characters(story_result.key_characters)
            events = self._process_events(story_result.dramatic_events)
            facts = self._process_surprising_facts(story_result.surprising_facts)
            timeline = self._process_timeline(story_result.timeline)
            themes = self._process_themes(theme_result.primary_themes)
            
            return StoryElements(
                key_characters=characters,
                dramatic_events=events,
                surprising_facts=facts,
                timeline=timeline,
                themes=themes,
                emotional_tone=theme_result.emotional_tone,
                story_angle=theme_result.story_angle
            )
            
        except Exception as e:
            print(f"Warning: DSPy extraction failed for {location_name}: {e}")
            # Fallback to rule-based extraction
            return self._fallback_extraction(cleaned_content, location_name)
    
    def _process_characters(self, characters_text: str) -> List[str]:
        """Process and clean character information."""
        if not characters_text:
            return []
        
        # Split on common separators and clean
        characters = re.split(r'[,;\\n]|\\band\\b', characters_text)
        characters = [char.strip() for char in characters if char.strip()]
        
        # Remove duplicates while preserving order
        seen = set()
        unique_characters = []
        for char in characters:
            char_clean = char.lower()
            if char_clean not in seen and len(char) > 2:
                seen.add(char_clean)
                unique_characters.append(char)
        
        return unique_characters[:5]  # Limit to top 5 characters
    
    def _process_events(self, events_text: str) -> List[str]:
        """Process and clean dramatic events."""
        if not events_text:
            return []
        
        # Split into individual events
        events = re.split(r'[;\\n]|\\. [A-Z]', events_text)
        events = [event.strip() for event in events if event.strip()]
        
        # Ensure each event is a complete thought
        processed_events = []
        for event in events:
            if len(event) > 10 and not event.endswith('.'):
                event += '.'
            if len(event) > 10:
                processed_events.append(event)
        
        return processed_events[:4]  # Limit to top 4 events
    
    def _process_surprising_facts(self, facts_text: str) -> List[str]:
        """Process and clean surprising facts."""
        if not facts_text:
            return []
        
        # Split into individual facts
        facts = re.split(r'[;\\n]|\\. [A-Z]', facts_text)
        facts = [fact.strip() for fact in facts if fact.strip()]
        
        # Ensure facts are interesting and complete
        processed_facts = []
        interesting_indicators = ['first', 'only', 'never', 'secret', 'hidden', 'surprising', 'unusual', 'unique']
        
        for fact in facts:
            if len(fact) > 15:
                # Prioritize facts with interesting indicators
                fact_lower = fact.lower()
                has_indicator = any(indicator in fact_lower for indicator in interesting_indicators)
                
                if not fact.endswith('.'):
                    fact += '.'
                
                if has_indicator:
                    processed_facts.insert(0, fact)  # Put interesting facts first
                else:
                    processed_facts.append(fact)
        
        return processed_facts[:3]  # Limit to top 3 facts
    
    def _process_timeline(self, timeline_text: str) -> List[str]:
        """Process and clean timeline information."""
        if not timeline_text:
            return []
        
        # Extract date-based entries
        timeline_entries = re.split(r'[;\\n]', timeline_text)
        timeline_entries = [entry.strip() for entry in timeline_entries if entry.strip()]
        
        # Sort by apparent chronological order (look for years)
        dated_entries = []
        undated_entries = []
        
        for entry in timeline_entries:
            year_match = re.search(r'\\b(19|20)\\d{2}\\b', entry)
            if year_match:
                year = int(year_match.group())
                dated_entries.append((year, entry))
            else:
                undated_entries.append(entry)
        
        # Sort dated entries chronologically
        dated_entries.sort(key=lambda x: x[0])
        
        # Combine and return
        result = [entry for _, entry in dated_entries] + undated_entries
        return result[:5]  # Limit to top 5 timeline entries
    
    def _process_themes(self, themes_text: str) -> List[str]:
        """Process and clean theme information."""
        if not themes_text:
            return []
        
        themes = re.split(r'[,;\\n]', themes_text)
        themes = [theme.strip().lower() for theme in themes if theme.strip()]
        
        # Remove duplicates and filter to known theme categories
        known_themes = {
            'architecture', 'cultural_heritage', 'immigration', 'innovation',
            'war_military', 'tragedy', 'celebration', 'mystery', 'community',
            'politics', 'economics', 'art', 'religion', 'transportation'
        }
        
        filtered_themes = []
        for theme in themes:
            # Check if theme matches known categories or contains relevant keywords
            for known_theme in known_themes:
                if known_theme in theme or theme in known_theme:
                    if known_theme not in filtered_themes:
                        filtered_themes.append(known_theme)
                    break
            else:
                # Keep original theme if it doesn't match known categories
                if theme not in filtered_themes and len(theme) > 3:
                    filtered_themes.append(theme)
        
        return filtered_themes[:4]  # Limit to top 4 themes
    
    def _fallback_extraction(self, content: str, location_name: str) -> StoryElements:
        """Fallback rule-based extraction when DSPy fails."""
        
        # Extract dates for timeline
        dates = re.findall(r'\b(19|20)\d{2}\b', content)
        date_sentences = []
        for date in set(dates):
            # Find sentences containing dates
            sentences = re.split(r'[.!?]', content)
            for sentence in sentences:
                if date in sentence:
                    date_sentences.append(f"{date}: {sentence.strip()}")
                    break
        timeline = date_sentences[:5]
        
        # Extract proper nouns as potential characters (improved filtering)
        proper_nouns = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', content)
        # Filter out common words and keep only likely names/organizations
        common_words = {'The', 'This', 'That', 'When', 'Where', 'Why', 'How', 'San', 'Francisco', 'California'}
        characters = [noun for noun in set(proper_nouns) if noun not in common_words and len(noun) > 2][:5]
        
        # Extract sentences with action words as events (improved)
        action_words = ['built', 'constructed', 'designed', 'opened', 'closed', 'destroyed', 'renovated', 
                       'established', 'founded', 'created', 'completed', 'dedicated', 'unveiled']
        events = []
        sentences = re.split(r'[.!?]', content)
        for sentence in sentences:
            sentence_clean = sentence.strip()
            if sentence_clean and any(action in sentence.lower() for action in action_words):
                events.append(sentence_clean)
        
        # Extract cost and numerical facts as surprising facts (improved)
        cost_facts = re.findall(r'[^.]*\$[\d,]+(?:\.\d+)?(?:\s*(?:million|billion|thousand))?[^.]*', content)
        number_facts = re.findall(r'[^.]*\b\d+[^.]*(?:people|workers|years|feet|stories)[^.]*', content)
        time_facts = re.findall(r'[^.]*took\s+\d+[^.]*', content)
        
        all_facts = cost_facts + number_facts + time_facts
        facts = [fact.strip() for fact in all_facts if len(fact.strip()) > 15][:3]
        
        # Extract themes based on content analysis
        themes = self._extract_fallback_themes(content)
        
        # Determine emotional tone
        emotional_tone = self._determine_emotional_tone(content)
        
        # Determine story angle
        story_angle = self._determine_story_angle(content, location_name)
        
        return StoryElements(
            key_characters=characters,
            dramatic_events=events[:4],
            surprising_facts=facts,
            timeline=timeline,
            themes=themes,
            emotional_tone=emotional_tone,
            story_angle=story_angle
        )
    
    def _create_empty_elements(self) -> StoryElements:
        """Create empty story elements for locations with no content."""
        return StoryElements(
            key_characters=[],
            dramatic_events=[],
            surprising_facts=[],
            timeline=[],
            themes=[],
            emotional_tone='neutral',
            story_angle='descriptive'
        )
    
    def extract_key_quotes(self, content: str) -> List[str]:
        """Extract notable quotes or statements from historical content."""
        # Look for quoted text
        quotes = re.findall(r'"([^"]*)"', content)
        quotes = [quote.strip() for quote in quotes if len(quote.strip()) > 10]
        
        # Look for statements with attribution
        attributed_statements = re.findall(r'([^.]*(?:said|stated|declared|announced)[^.]*)', content, re.IGNORECASE)
        
        all_quotes = quotes + attributed_statements
        return all_quotes[:3]  # Limit to top 3 quotes
    
    def extract_numbers_and_stats(self, content: str) -> Dict[str, List[str]]:
        """Extract interesting numbers, costs, measurements, etc."""
        
        # Extract costs/money
        costs = re.findall(r'\\$[\\d,]+(?:\\.\\d+)?(?:\\s*(?:million|billion|thousand))?', content, re.IGNORECASE)
        
        # Extract measurements
        measurements = re.findall(r'\\b\\d+[\\s-]*(?:feet|ft|miles|yards|inches|meters|stories)\\b', content, re.IGNORECASE)
        
        # Extract years and time periods
        time_periods = re.findall(r'\\b\\d+[\\s-]*(?:years?|months?|weeks?|days?)\\b', content, re.IGNORECASE)
        
        # Extract other significant numbers
        other_numbers = re.findall(r'\\b(?:over|more than|approximately|about)?\\s*[\\d,]+(?:\\.\\d+)?(?:\\s*(?:people|workers|visitors|tons|pounds))?\\b', content, re.IGNORECASE)
        
        return {
            'costs': costs[:3],
            'measurements': measurements[:3], 
            'time_periods': time_periods[:3],
            'other_numbers': other_numbers[:3]
        }
    
    def get_extraction_quality_score(self, elements: StoryElements) -> float:
        """Calculate a quality score for the extraction (0.0 to 1.0)."""
        score = 0.0
        
        # Score based on completeness
        if elements.key_characters:
            score += 0.2
        if elements.dramatic_events:
            score += 0.25
        if elements.surprising_facts:
            score += 0.2
        if elements.timeline:
            score += 0.15
        if elements.themes:
            score += 0.1
        if elements.emotional_tone != 'neutral':
            score += 0.05
        if elements.story_angle != 'descriptive':
            score += 0.05
        
        return min(score, 1.0)
    
    def _extract_fallback_themes(self, content: str) -> List[str]:
        """Extract themes using rule-based approach."""
        content_lower = content.lower()
        themes = []
        
        theme_keywords = {
            'architecture': ['architect', 'building', 'design', 'construction', 'structure', 'built'],
            'cultural_heritage': ['culture', 'heritage', 'tradition', 'community', 'ethnic'],
            'war_military': ['war', 'battle', 'military', 'soldier', 'memorial', 'veteran'],
            'immigration': ['immigrant', 'chinese', 'italian', 'irish', 'newcomer'],
            'innovation': ['first', 'invention', 'technology', 'pioneer', 'revolutionary'],
            'tragedy': ['disaster', 'fire', 'earthquake', 'loss', 'tragedy'],
            'celebration': ['celebration', 'festival', 'dedication', 'opening'],
            'economics': ['cost', 'money', 'business', 'commerce', 'trade']
        }
        
        for theme, keywords in theme_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                themes.append(theme)
        
        return themes[:3] if themes else ['historical_significance']
    
    def _determine_emotional_tone(self, content: str) -> str:
        """Determine emotional tone from content."""
        content_lower = content.lower()
        
        # Check for different emotional indicators
        if any(word in content_lower for word in ['tragedy', 'disaster', 'loss', 'destroyed', 'died']):
            return 'somber'
        elif any(word in content_lower for word in ['celebration', 'triumph', 'success', 'victory', 'achievement']):
            return 'celebratory'
        elif any(word in content_lower for word in ['mysterious', 'unknown', 'legend', 'secret']):
            return 'mysterious'
        elif any(word in content_lower for word in ['beautiful', 'magnificent', 'stunning', 'impressive']):
            return 'inspiring'
        elif any(word in content_lower for word in ['controversy', 'protest', 'conflict', 'debate']):
            return 'dramatic'
        else:
            return 'informative'
    
    def _determine_story_angle(self, content: str, location_name: str) -> str:
        """Determine the best story angle for the content."""
        content_lower = content.lower()
        
        # Check for different story angle indicators
        if any(word in content_lower for word in ['architect', 'design', 'built', 'construction']):
            return 'architectural_focus'
        elif any(word in content_lower for word in ['person', 'man', 'woman', 'named', 'founded']):
            return 'personality_focus'
        elif any(word in content_lower for word in ['event', 'happened', 'occurred', 'took place']):
            return 'historical_event'
        elif any(word in content_lower for word in ['community', 'people', 'residents', 'neighborhood']):
            return 'community_impact'
        elif 'first' in content_lower or 'original' in content_lower:
            return 'innovation_pioneer'
        else:
            return 'historical_overview'