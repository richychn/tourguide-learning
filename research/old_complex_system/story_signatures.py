#!/usr/bin/env python3
"""
DSPy signatures for tourism story generation.

This module defines the DSPy signatures (input/output contracts) for different
aspects of story generation from historical content.
"""

import dspy
from typing import List

# Core storytelling signatures
class StoryExtraction(dspy.Signature):
    """Extract key story elements from historical content for narrative construction."""
    
    historical_content = dspy.InputField(
        desc="Raw historical content about a location, may include dates, people, events, and detailed information"
    )
    
    key_characters = dspy.OutputField(
        desc="Important people, organizations, or entities involved in the location's history"
    )
    dramatic_events = dspy.OutputField(
        desc="Significant events, conflicts, achievements, or turning points in the location's history"
    )
    surprising_facts = dspy.OutputField(
        desc="Unexpected, interesting, or counterintuitive facts that would surprise tourists"
    )
    timeline = dspy.OutputField(
        desc="Key dates and chronological events in the location's history"
    )

class NarrativeGeneration(dspy.Signature):
    """Transform historical elements into an engaging story for tourists."""
    
    location_name = dspy.InputField(desc="Name of the historical location")
    key_elements = dspy.InputField(
        desc="Key story elements: characters, events, facts, and timeline extracted from historical content"
    )
    target_audience = dspy.InputField(desc="Target audience: general tourists, families, history enthusiasts, etc.")
    max_words = dspy.InputField(desc="Maximum number of words for the story")
    
    engaging_story = dspy.OutputField(
        desc="A compelling, narrative-style story that brings the location's history to life for tourists walking by. Include emotional hooks, vivid imagery, and a sense of discovery. Keep it engaging and accessible."
    )

class FunFactGeneration(dspy.Signature):
    """Generate interesting fun facts from historical content."""
    
    historical_content = dspy.InputField(
        desc="Historical content about a location including events, people, dates, and interesting details"
    )
    location_name = dspy.InputField(desc="Name of the historical location")
    
    fun_facts = dspy.OutputField(
        desc="A list of 2-3 surprising, interesting, or little-known facts about the location that would intrigue tourists. Each fact should be concise (20-50 words) and start with 'Did you know' or similar engaging phrases."
    )

class StoryRefinement(dspy.Signature):
    """Refine and optimize generated stories for mobile consumption and tourist engagement."""
    
    raw_story = dspy.InputField(desc="Initial story draft that needs refinement")
    location_context = dspy.InputField(desc="Context about the location: type, setting, significance")
    reading_time_target = dspy.InputField(desc="Target reading time in seconds (typically 30-60 seconds)")
    
    polished_story = dspy.OutputField(
        desc="A refined, engaging story optimized for tourists on mobile devices. Ensure it has a strong opening hook, clear narrative flow, emotional connection, and satisfying conclusion. Perfect for someone walking past the location."
    )

class ContentValidation(dspy.Signature):
    """Validate story content for historical accuracy and appropriateness."""
    
    story = dspy.InputField(desc="Generated story about a historical location")
    historical_source = dspy.InputField(desc="Original historical content used as source material")
    
    is_historically_accurate = dspy.OutputField(
        desc="Boolean: True if the story maintains historical accuracy without adding fictional elements"
    )
    is_appropriate = dspy.OutputField(
        desc="Boolean: True if the content is appropriate for general audiences including families"
    )
    accuracy_issues = dspy.OutputField(
        desc="List any historical inaccuracies or inappropriate content found, or 'None' if no issues"
    )

class AudienceAdaptation(dspy.Signature):
    """Adapt stories for specific audience types while maintaining core narrative."""
    
    base_story = dspy.InputField(desc="Original story written for general audience")
    target_audience = dspy.InputField(
        desc="Specific audience: 'families_with_children', 'history_enthusiasts', 'casual_tourists', or 'international_visitors'"
    )
    
    adapted_story = dspy.OutputField(
        desc="Story adapted for the target audience with appropriate language, complexity, and focus areas while maintaining the same core historical narrative"
    )

class ThemeExtraction(dspy.Signature):
    """Extract themes and emotional elements from historical content."""
    
    historical_content = dspy.InputField(desc="Historical information about a location")
    
    primary_themes = dspy.OutputField(
        desc="Main themes present in the history: architecture, cultural heritage, innovation, tragedy, triumph, mystery, immigration, etc."
    )
    emotional_tone = dspy.OutputField(
        desc="Overall emotional tone: inspiring, somber, mysterious, celebratory, dramatic, peaceful"
    )
    story_angle = dspy.OutputField(
        desc="Best narrative angle for storytelling: human interest, architectural marvel, historical turning point, cultural significance, etc."
    )

# Specialized signatures for different content types
class ArchitecturalStory(dspy.Signature):
    """Generate stories focused on architectural and design elements."""
    
    building_info = dspy.InputField(desc="Information about building design, architect, construction, style")
    historical_context = dspy.InputField(desc="Historical context and significance of the building")
    
    architectural_story = dspy.OutputField(
        desc="Engaging story that highlights the architectural significance, design challenges, and visual impact of the building for tourists who can see it"
    )

class PersonalityStory(dspy.Signature):
    """Generate stories focused on historical figures and personalities."""
    
    person_info = dspy.InputField(desc="Information about historical figures associated with the location")
    their_achievements = dspy.InputField(desc="What the person accomplished or their role in history")
    location_connection = dspy.InputField(desc="How the person is connected to this specific location")
    
    personality_story = dspy.OutputField(
        desc="Engaging story that brings historical figures to life, showing their human side and connection to the location tourists are visiting"
    )

class EventStory(dspy.Signature):
    """Generate stories focused on historical events and moments."""
    
    event_details = dspy.InputField(desc="Details about a significant historical event at this location")
    timeline = dspy.InputField(desc="When the event occurred and sequence of what happened")
    impact = dspy.InputField(desc="How the event affected the location, city, or broader history")
    
    event_story = dspy.OutputField(
        desc="Dramatic story that recreates the historical event, helping tourists imagine what happened at this very spot they're standing on"
    )

# Quality assessment signatures
class EngagementScore(dspy.Signature):
    """Score story content for tourist engagement potential."""
    
    story = dspy.InputField(desc="Generated story about a historical location")
    target_context = dspy.InputField(desc="Context: tourists walking by, limited attention span, mobile reading")
    
    engagement_score = dspy.OutputField(
        desc="Score from 0.0 to 1.0 indicating how engaging the story is for tourists (1.0 = highly engaging)"
    )
    engagement_factors = dspy.OutputField(
        desc="Specific factors that make the story engaging or suggestions for improvement"
    )

class ReadabilityOptimization(dspy.Signature):
    """Optimize story text for mobile reading and walking tourists."""
    
    story = dspy.InputField(desc="Story that needs optimization for mobile consumption")
    reading_context = dspy.InputField(desc="Reading context: walking tourists, small screens, brief attention spans")
    
    optimized_story = dspy.OutputField(
        desc="Story optimized for mobile reading with shorter sentences, clear paragraphs, and engaging flow that works well on phones"
    )

# Multi-format signatures
class MultiFormatGeneration(dspy.Signature):
    """Generate multiple story formats from the same historical content."""
    
    historical_content = dspy.InputField(desc="Source historical information")
    location_name = dspy.InputField(desc="Name of the location")
    
    short_story = dspy.OutputField(desc="Brief story (50-100 words) for quick reading")
    detailed_story = dspy.OutputField(desc="Detailed story (150-250 words) for engaged readers")
    key_facts = dspy.OutputField(desc="3-4 bullet points of key historical facts")
    one_liner = dspy.OutputField(desc="Single compelling sentence that captures the essence")

# Signature factory for custom configurations
def create_custom_story_signature(
    max_words: int = 200,
    audience: str = "general",
    tone: str = "engaging",
    format_type: str = "narrative"
) -> dspy.Signature:
    """Create a customized story generation signature based on parameters."""
    
    class CustomStoryGeneration(dspy.Signature):
        location_name = dspy.InputField(desc="Name of the historical location")
        historical_content = dspy.InputField(desc="Historical information about the location")
        
        story = dspy.OutputField(
            desc=f"Generate a {tone} {format_type} story for {audience} audience, maximum {max_words} words, "
                 f"that brings the location's history to life for tourists"
        )
    
    return CustomStoryGeneration