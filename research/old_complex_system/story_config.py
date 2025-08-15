#!/usr/bin/env python3
"""
Configuration settings for the story generation system.
"""

import os
from dataclasses import dataclass
from typing import Dict, List, Optional

@dataclass
class StoryConfig:
    """Configuration for story generation parameters."""
    
    # Content length limits
    max_story_length: int = 200  # words
    max_fun_fact_length: int = 50  # words
    target_reading_time_seconds: int = 45
    
    # Story style parameters
    tone: str = "engaging"  # engaging, casual, academic, dramatic
    audience: str = "general"  # general, families, history_buffs, casual_tourists
    
    # Technical parameters
    model_name: str = "gpt-4o-mini"
    temperature: float = 0.7
    max_retries: int = 3
    
    # Content filtering
    inappropriate_keywords: List[str] = None
    required_elements: List[str] = None
    
    def __post_init__(self):
        if self.inappropriate_keywords is None:
            self.inappropriate_keywords = [
                "violence", "graphic", "disturbing", "controversial"
            ]
        
        if self.required_elements is None:
            self.required_elements = [
                "historical_accuracy", "tourist_interest", "location_context"
            ]

@dataclass 
class ProcessingConfig:
    """Configuration for batch processing operations."""
    
    # API rate limiting
    requests_per_minute: int = 50
    delay_between_requests: float = 1.2  # seconds
    batch_size: int = 10
    
    # Error handling
    max_retries_per_item: int = 3
    continue_on_error: bool = True
    save_progress_interval: int = 5  # items
    
    # Output management
    backup_enabled: bool = True
    backup_interval: int = 25  # items
    progress_logging: bool = True

@dataclass
class QualityConfig:
    """Configuration for content quality assessment."""
    
    # Quality metrics
    min_engagement_score: float = 0.7
    min_historical_accuracy: float = 0.9
    min_readability_score: float = 0.8
    
    # Content validation
    check_word_count: bool = True
    check_reading_time: bool = True
    check_appropriateness: bool = True
    
    # Manual review settings
    sample_review_percentage: float = 0.1  # 10% for manual review
    flag_for_review_threshold: float = 0.6

# Default configurations
DEFAULT_STORY_CONFIG = StoryConfig()
DEFAULT_PROCESSING_CONFIG = ProcessingConfig()
DEFAULT_QUALITY_CONFIG = QualityConfig()

# Environment-based overrides
def load_config_from_env() -> StoryConfig:
    """Load configuration from environment variables."""
    config = StoryConfig()
    
    # Override with environment variables if they exist
    config.max_story_length = int(os.getenv('MAX_STORY_LENGTH', config.max_story_length))
    config.max_fun_fact_length = int(os.getenv('MAX_FUN_FACT_LENGTH', config.max_fun_fact_length))
    config.target_reading_time_seconds = int(os.getenv('TARGET_READING_TIME_SECONDS', config.target_reading_time_seconds))
    config.model_name = os.getenv('DSPY_MODEL', config.model_name)
    
    return config