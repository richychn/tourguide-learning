#!/usr/bin/env python3
"""
Narrative transformation pipeline using DSPy ChainOfThought for tourism story generation.

This module transforms extracted story elements into engaging narratives for tourists.
"""

import dspy
from typing import Dict, List, Optional, Tuple
import time
from dataclasses import dataclass
from story_signatures import (
    NarrativeGeneration, StoryRefinement, ContentValidation, 
    ArchitecturalStory, PersonalityStory, EventStory
)
from story_base import BaseStoryGenerator, StoryGenerationResult, StoryMetadata, HistoricalLocation
from story_extraction import StoryElements
from story_config import StoryConfig

class NarrativeChainOfThought(dspy.Module):
    """DSPy Module that chains together story generation steps."""
    
    def __init__(self, config: StoryConfig):
        super().__init__()
        self.config = config
        
        # Initialize DSPy predictors for the chain
        self.narrative_generator = dspy.Predict(NarrativeGeneration)
        self.story_refiner = dspy.Predict(StoryRefinement)
        self.content_validator = dspy.Predict(ContentValidation)
        
        # Specialized generators for different story types
        self.architectural_generator = dspy.Predict(ArchitecturalStory)
        self.personality_generator = dspy.Predict(PersonalityStory) 
        self.event_generator = dspy.Predict(EventStory)
    
    def forward(self, location_name: str, story_elements: str, story_angle: str, 
                historical_content: str, max_words: str = "200", 
                target_audience: str = "general tourists") -> dspy.Prediction:
        """Forward pass through the narrative generation chain."""
        
        # Step 1: Generate initial narrative based on story angle
        if story_angle == "architectural_focus":
            initial_story = self.architectural_generator(
                building_info=story_elements,
                historical_context=historical_content
            ).architectural_story
        elif story_angle == "personality_focus":
            initial_story = self.personality_generator(
                person_info=story_elements,
                their_achievements=historical_content,
                location_connection=location_name
            ).personality_story
        elif story_angle == "historical_event":
            initial_story = self.event_generator(
                event_details=story_elements,
                timeline=historical_content,
                impact=f"Impact on {location_name}"
            ).event_story
        else:
            # Use general narrative generation
            initial_story = self.narrative_generator(
                location_name=location_name,
                key_elements=story_elements,
                target_audience=target_audience,
                max_words=max_words
            ).engaging_story
        
        # Step 2: Refine the story for mobile consumption
        polished_story = self.story_refiner(
            raw_story=initial_story,
            location_context=f"{location_name} - {story_angle}",
            reading_time_target=str(self.config.target_reading_time_seconds)
        ).polished_story
        
        # Step 3: Validate content quality and appropriateness
        validation = self.content_validator(
            story=polished_story,
            historical_source=historical_content
        )
        
        return dspy.Prediction(
            story=polished_story,
            is_historically_accurate=validation.is_historically_accurate,
            is_appropriate=validation.is_appropriate,
            accuracy_issues=validation.accuracy_issues
        )

class TourismStoryGenerator(BaseStoryGenerator):
    """Main story generator that orchestrates the narrative transformation pipeline."""
    
    def __init__(self, config: StoryConfig):
        super().__init__(config)
        self.config = config
        
        # Initialize the DSPy chain
        self.narrative_chain = NarrativeChainOfThought(config)
        
        # Fallback generators for when DSPy is not available
        self.fallback_enabled = True
        
    def generate_story(self, location: HistoricalLocation, 
                      story_elements: StoryElements = None) -> StoryGenerationResult:
        """Generate a complete story for a location."""
        
        start_time = time.time()
        
        try:
            # If story elements not provided, we need them for generation
            if story_elements is None:
                return StoryGenerationResult(
                    location_name=location.name,
                    success=False,
                    error_message="Story elements required for generation"
                )
            
            # Prepare elements for DSPy chain
            elements_text = self._format_elements_for_generation(story_elements)
            
            # Try DSPy generation first
            try:
                result = self.narrative_chain(
                    location_name=location.name,
                    story_elements=elements_text,
                    story_angle=story_elements.story_angle,
                    historical_content=location.historical_content,
                    max_words=str(self.config.max_story_length),
                    target_audience=self.config.audience
                )
                
                story = result.story
                
                # Validate the result
                if not result.is_historically_accurate or not result.is_appropriate:
                    print(f"Warning: Generated story for {location.name} failed validation: {result.accuracy_issues}")
                    if not self.fallback_enabled:
                        return StoryGenerationResult(
                            location_name=location.name,
                            success=False,
                            error_message=f"Story validation failed: {result.accuracy_issues}"
                        )
                    # Fall back to rule-based generation
                    story = self._fallback_story_generation(location, story_elements)
                
            except Exception as e:
                print(f"DSPy generation failed for {location.name}: {e}")
                if not self.fallback_enabled:
                    raise e
                story = self._fallback_story_generation(location, story_elements)
            
            # Create metadata
            metadata = self._create_story_metadata(story, story_elements)
            
            # Validate final story
            if not self.validate_content(story):
                return StoryGenerationResult(
                    location_name=location.name,
                    success=False,
                    error_message="Generated story failed content validation"
                )
            
            processing_time = time.time() - start_time
            self.generated_count += 1
            
            return StoryGenerationResult(
                location_name=location.name,
                success=True,
                story=story,
                metadata=metadata,
                processing_time_seconds=processing_time
            )
            
        except Exception as e:
            self.error_count += 1
            processing_time = time.time() - start_time
            
            return StoryGenerationResult(
                location_name=location.name,
                success=False,
                error_message=str(e),
                processing_time_seconds=processing_time
            )
    
    def generate_fun_facts(self, location: HistoricalLocation, 
                          story_elements: StoryElements = None) -> List[str]:
        """Generate fun facts for the location."""
        try:
            from fun_facts import FunFactExtractor
            
            extractor = FunFactExtractor(self.config)
            facts = extractor.extract_fun_facts(location, story_elements, num_facts=3)
            
            # Format facts for display
            formatted_facts = extractor.format_facts_for_display(facts)
            return formatted_facts
            
        except Exception as e:
            print(f"Fun fact generation failed for {location.name}: {e}")
            return []
    
    def _format_elements_for_generation(self, elements: StoryElements) -> str:
        """Format story elements into text for DSPy processing."""
        
        formatted_parts = []
        
        if elements.key_characters:
            formatted_parts.append(f"Key Characters: {', '.join(elements.key_characters)}")
        
        if elements.dramatic_events:
            formatted_parts.append(f"Important Events: {'; '.join(elements.dramatic_events)}")
        
        if elements.surprising_facts:
            formatted_parts.append(f"Interesting Facts: {'; '.join(elements.surprising_facts)}")
        
        if elements.timeline:
            formatted_parts.append(f"Timeline: {'; '.join(elements.timeline)}")
        
        if elements.themes:
            formatted_parts.append(f"Themes: {', '.join(elements.themes)}")
        
        formatted_parts.append(f"Emotional Tone: {elements.emotional_tone}")
        formatted_parts.append(f"Story Focus: {elements.story_angle}")
        
        return " | ".join(formatted_parts)
    
    def _fallback_story_generation(self, location: HistoricalLocation, 
                                  elements: StoryElements) -> str:
        """Generate story using rule-based fallback when DSPy fails."""
        
        # Start with a hook based on the most interesting element
        hook = self._create_hook(location.name, elements)
        
        # Build the narrative body
        body_parts = []
        
        # Add character information
        if elements.key_characters:
            char_text = f"The story involves {', '.join(elements.key_characters[:2])}"
            body_parts.append(char_text)
        
        # Add dramatic events
        if elements.dramatic_events:
            event_text = elements.dramatic_events[0]  # Use the first/most important event
            body_parts.append(event_text)
        
        # Add timeline context
        if elements.timeline:
            time_text = elements.timeline[0]  # Use the first timeline entry
            body_parts.append(time_text)
        
        # Add a surprising fact
        if elements.surprising_facts:
            fact_text = elements.surprising_facts[0]
            body_parts.append(f"Remarkably, {fact_text.lower()}")
        
        # Create conclusion
        conclusion = self._create_conclusion(location.name, elements.emotional_tone)
        
        # Combine all parts
        story_parts = [hook] + body_parts + [conclusion]
        story = " ".join(story_parts)
        
        # Ensure it meets length requirements
        story = self._adjust_story_length(story, self.config.max_story_length)
        
        return story
    
    def _create_hook(self, location_name: str, elements: StoryElements) -> str:
        """Create an engaging opening hook."""
        
        hooks = {
            'mysterious': f"Hidden in plain sight, {location_name} holds secrets that few visitors ever discover.",
            'dramatic': f"The story of {location_name} is one of conflict, passion, and determination.",
            'inspiring': f"At {location_name}, visionaries dared to dream of something extraordinary.",
            'celebratory': f"Joy and triumph echo through the history of {location_name}.",
            'somber': f"The somber beauty of {location_name} tells a story of remembrance and resilience."
        }
        
        tone = elements.emotional_tone
        if tone in hooks:
            return hooks[tone]
        else:
            return f"Step into the fascinating history of {location_name}."
    
    def _create_conclusion(self, location_name: str, emotional_tone: str) -> str:
        """Create a satisfying conclusion."""
        
        conclusions = {
            'mysterious': f"Today, {location_name} continues to intrigue visitors with its enduring mysteries.",
            'dramatic': f"The legacy of these dramatic events lives on at {location_name}.",
            'inspiring': f"Their vision continues to inspire all who visit {location_name}.",
            'celebratory': f"The spirit of celebration lives on at {location_name}.",
            'somber': f"Today, {location_name} serves as a powerful reminder of this important history."
        }
        
        if emotional_tone in conclusions:
            return conclusions[emotional_tone]
        else:
            return f"Today, visitors can experience this rich history at {location_name}."
    
    def _adjust_story_length(self, story: str, max_words: int) -> str:
        """Adjust story length to meet requirements."""
        
        words = story.split()
        
        if len(words) <= max_words:
            return story
        
        # Truncate to max words and ensure it ends properly
        truncated = ' '.join(words[:max_words])
        
        # Try to end at a sentence boundary
        last_period = truncated.rfind('.')
        if last_period > len(truncated) * 0.8:  # If period is in last 20%
            return truncated[:last_period + 1]
        else:
            return truncated + "..."
    
    def _create_story_metadata(self, story: str, elements: StoryElements) -> StoryMetadata:
        """Create metadata for the generated story."""
        
        word_count = len(story.split())
        reading_time = self.calculate_reading_time(story)
        themes = elements.themes if elements.themes else ['historical']
        
        return StoryMetadata(
            word_count=word_count,
            reading_time_seconds=reading_time,
            audience=self.config.audience,
            themes=themes,
            generator_version="1.0"
        )

class StoryGeneratorFactory:
    """Factory for creating different types of story generators."""
    
    @staticmethod
    def create_generator(generator_type: str = "tourism", config: StoryConfig = None) -> BaseStoryGenerator:
        """Create a story generator of the specified type."""
        
        if config is None:
            from story_config import DEFAULT_STORY_CONFIG
            config = DEFAULT_STORY_CONFIG
        
        if generator_type == "tourism":
            return TourismStoryGenerator(config)
        else:
            raise ValueError(f"Unknown generator type: {generator_type}")
    
    @staticmethod
    def create_optimized_generator(config: StoryConfig = None, 
                                 training_examples: List = None) -> BaseStoryGenerator:
        """Create an optimized generator using DSPy's training capabilities."""
        
        generator = StoryGeneratorFactory.create_generator("tourism", config)
        
        # TODO: Implement DSPy optimization in later task
        # This would use BootstrapFewShot or other optimizers
        
        return generator