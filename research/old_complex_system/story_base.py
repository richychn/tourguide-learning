#!/usr/bin/env python3
"""
Base classes and data structures for the story generation system.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
import json
import re

@dataclass
class HistoricalLocation:
    """Represents a historical location with its content."""
    
    name: str
    coordinates: Dict[str, float]  # longitude, latitude
    description: str
    historical_content: str
    
    # Generated content (to be populated)
    engaging_story: Optional[str] = None
    fun_facts: Optional[List[str]] = None
    story_metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            'name': self.name,
            'coordinates': self.coordinates,
            'description': self.description,
            'historical_content': self.historical_content,
            'engaging_story': self.engaging_story,
            'fun_facts': self.fun_facts,
            'story_metadata': self.story_metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'HistoricalLocation':
        """Create instance from dictionary."""
        return cls(
            name=data['name'],
            coordinates=data['coordinates'],
            description=data['description'],
            historical_content=data['historical_content'],
            engaging_story=data.get('engaging_story'),
            fun_facts=data.get('fun_facts'),
            story_metadata=data.get('story_metadata')
        )

@dataclass
class StoryMetadata:
    """Metadata for generated stories."""
    
    word_count: int
    reading_time_seconds: int
    audience: str
    themes: List[str]
    engagement_score: Optional[float] = None
    historical_accuracy_score: Optional[float] = None
    readability_score: Optional[float] = None
    generated_at: datetime = field(default_factory=datetime.now)
    generator_version: str = "1.0"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            'word_count': self.word_count,
            'reading_time_seconds': self.reading_time_seconds,
            'audience': self.audience,
            'themes': self.themes,
            'engagement_score': self.engagement_score,
            'historical_accuracy_score': self.historical_accuracy_score,
            'readability_score': self.readability_score,
            'generated_at': self.generated_at.isoformat(),
            'generator_version': self.generator_version
        }

@dataclass
class StoryGenerationResult:
    """Result of story generation process."""
    
    location_name: str
    success: bool
    story: Optional[str] = None
    fun_facts: Optional[List[str]] = None
    metadata: Optional[StoryMetadata] = None
    error_message: Optional[str] = None
    processing_time_seconds: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for logging/serialization."""
        return {
            'location_name': self.location_name,
            'success': self.success,
            'story': self.story,
            'fun_facts': self.fun_facts,
            'metadata': self.metadata.to_dict() if self.metadata else None,
            'error_message': self.error_message,
            'processing_time_seconds': self.processing_time_seconds
        }

class BaseStoryGenerator(ABC):
    """Abstract base class for story generators."""
    
    def __init__(self, config):
        self.config = config
        self.generated_count = 0
        self.error_count = 0
    
    @abstractmethod
    def generate_story(self, location: HistoricalLocation) -> StoryGenerationResult:
        """Generate a story for the given location."""
        pass
    
    @abstractmethod
    def generate_fun_facts(self, location: HistoricalLocation) -> List[str]:
        """Generate fun facts for the given location."""
        pass
    
    def calculate_reading_time(self, text: str) -> int:
        """Calculate reading time in seconds (average 200 words per minute)."""
        word_count = len(text.split())
        reading_time = (word_count / 200) * 60  # Convert to seconds
        return max(int(reading_time), 5)  # Minimum 5 seconds
    
    def extract_themes(self, text: str) -> List[str]:
        """Extract themes from historical content."""
        # Simple theme extraction based on keywords
        theme_keywords = {
            'architecture': ['building', 'architect', 'construction', 'design', 'structure'],
            'cultural_heritage': ['culture', 'tradition', 'heritage', 'community', 'identity'],
            'war_military': ['war', 'battle', 'military', 'soldier', 'army', 'navy'],
            'immigration': ['immigrant', 'migration', 'newcomer', 'settlement', 'arrival'],
            'innovation': ['invention', 'technology', 'innovation', 'first', 'pioneer'],
            'tragedy': ['disaster', 'tragedy', 'loss', 'memorial', 'remembrance'],
            'celebration': ['celebration', 'festival', 'victory', 'achievement', 'success'],
            'mystery': ['mystery', 'unknown', 'legend', 'story', 'tale']
        }
        
        text_lower = text.lower()
        themes = []
        
        for theme, keywords in theme_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                themes.append(theme)
        
        return themes[:3]  # Limit to top 3 themes
    
    def validate_content(self, content: str) -> bool:
        """Validate generated content for appropriateness."""
        if not content or len(content.strip()) == 0:
            return False
        
        # Check for inappropriate content
        inappropriate_patterns = [
            r'\b(graphic|disturbing|violent)\b',
            r'\b(controversial|inappropriate)\b'
        ]
        
        content_lower = content.lower()
        for pattern in inappropriate_patterns:
            if re.search(pattern, content_lower):
                return False
        
        return True
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get generation statistics."""
        total_processed = self.generated_count + self.error_count
        success_rate = (self.generated_count / total_processed) if total_processed > 0 else 0
        
        return {
            'total_processed': total_processed,
            'successful_generations': self.generated_count,
            'errors': self.error_count,
            'success_rate': success_rate
        }

class ContentUtils:
    """Utility functions for content processing."""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text content."""
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove HTML-like tags if any
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        return text.strip()
    
    @staticmethod
    def extract_key_sentences(text: str, max_sentences: int = 3) -> List[str]:
        """Extract key sentences from longer text."""
        if not text:
            return []
        
        # Split into sentences
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # Prefer sentences with specific indicators
        key_indicators = ['first', 'built', 'designed', 'famous', 'known', 'historic', 'significant']
        
        scored_sentences = []
        for sentence in sentences:
            score = 0
            sentence_lower = sentence.lower()
            
            # Score based on key indicators
            for indicator in key_indicators:
                if indicator in sentence_lower:
                    score += 1
            
            # Prefer sentences with dates
            if re.search(r'\b(19|20)\d{2}\b', sentence):
                score += 2
            
            # Prefer sentences with numbers
            if re.search(r'\b\d+\b', sentence):
                score += 1
            
            scored_sentences.append((score, sentence))
        
        # Sort by score and return top sentences
        scored_sentences.sort(key=lambda x: x[0], reverse=True)
        return [sentence for _, sentence in scored_sentences[:max_sentences]]
    
    @staticmethod
    def word_count(text: str) -> int:
        """Count words in text."""
        if not text:
            return 0
        return len(text.split())
    
    @staticmethod
    def truncate_to_word_limit(text: str, max_words: int) -> str:
        """Truncate text to specified word limit."""
        if not text:
            return ""
        
        words = text.split()
        if len(words) <= max_words:
            return text
        
        return ' '.join(words[:max_words]) + '...'