#!/usr/bin/env python3
"""
Fun fact extraction and generation system using DSPy.

This module specializes in creating engaging, bite-sized facts that will
surprise and delight tourists walking past historical locations.
"""

import dspy
from typing import List, Dict, Optional, Tuple
import re
from dataclasses import dataclass
from story_signatures import FunFactGeneration
from story_base import HistoricalLocation, ContentUtils
from story_extraction import StoryElements
from story_config import StoryConfig

@dataclass
class FunFact:
    """Represents a single fun fact with metadata."""
    
    fact: str
    category: str  # cost, time, people, architecture, mystery, etc.
    surprise_level: float  # 0.0 to 1.0, how surprising the fact is
    verification_level: str  # high, medium, low
    source_snippet: str  # original text that generated this fact
    
    def to_dict(self) -> Dict:
        return {
            'fact': self.fact,
            'category': self.category,
            'surprise_level': self.surprise_level,
            'verification_level': self.verification_level,
            'source_snippet': self.source_snippet
        }

class FunFactExtractor:
    """Extract and generate fun facts using DSPy and rule-based methods."""
    
    def __init__(self, config: StoryConfig = None):
        self.config = config or StoryConfig()
        self.content_utils = ContentUtils()
        
        # Initialize DSPy predictor
        self.fact_generator = dspy.Predict(FunFactGeneration)
        
        # Define fact categories and their indicators
        self.fact_categories = {
            'cost': ['$', 'cost', 'expensive', 'cheap', 'budget', 'million', 'thousand'],
            'time': ['years', 'months', 'took', 'built in', 'completed', 'duration'],
            'people': ['people', 'workers', 'visitors', 'crowd', 'attendance'],
            'size': ['feet', 'stories', 'tall', 'wide', 'large', 'massive', 'tiny'],
            'first': ['first', 'original', 'pioneer', 'earliest', 'inaugural'],
            'mystery': ['secret', 'hidden', 'unknown', 'mystery', 'legend'],
            'politics': ['protest', 'controversial', 'debate', 'government'],
            'architecture': ['design', 'architect', 'style', 'built', 'construction'],
            'culture': ['tradition', 'cultural', 'ethnic', 'community', 'heritage'],
            'tragedy': ['disaster', 'fire', 'earthquake', 'destroyed', 'tragedy']
        }
    
    def extract_fun_facts(self, location: HistoricalLocation, 
                         story_elements: Optional[StoryElements] = None,
                         num_facts: int = 3) -> List[FunFact]:
        """Extract fun facts from location content."""
        
        try:
            # Clean the content before processing
            cleaned_content = self._clean_historical_content(location.historical_content)
            
            # Try DSPy generation first
            result = self.fact_generator(
                historical_content=cleaned_content,
                location_name=location.name
            )
            
            # Parse DSPy results
            dspy_facts = self._parse_dspy_facts(result.fun_facts, location.historical_content)
            
            # Always supplement with rule-based facts for completeness
            rule_facts = self._extract_rule_based_facts(cleaned_content)
            
            # Combine and rank facts
            all_facts = dspy_facts + rule_facts
            ranked_facts = self._rank_facts_by_interest(all_facts)
            
            return ranked_facts[:num_facts]
            
        except Exception as e:
            print(f"DSPy fact generation failed for {location.name}: {e}")
            # Fall back to rule-based extraction only
            cleaned_content = self._clean_historical_content(location.historical_content)
            rule_facts = self._extract_rule_based_facts(cleaned_content)
            return self._rank_facts_by_interest(rule_facts)[:num_facts]
    
    def _clean_historical_content(self, content: str) -> str:
        """Clean historical content to remove artifacts before fact extraction."""
        
        # Remove common HTML/markdown artifacts
        content = re.sub(r'##+\s*', '', content)  # Remove markdown headers
        content = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', content)  # Convert links to just text
        content = re.sub(r'!\[[^\]]*\]\([^)]+\)', '', content)  # Remove images
        content = re.sub(r'(?:Updated|Photo|Source):\s*[^\n]*', '', content)  # Remove photo credits
        content = re.sub(r'[A-Za-z\s]+/\s*The Chronicle\s*\d{4}', '', content)  # Remove photo credits
        content = re.sub(r'\b(?:Advertisement|Subscribe|Loading|Getty Images)\b', '', content)  # Remove common artifacts
        content = re.sub(r'\s+', ' ', content)  # Normalize whitespace
        
        return content.strip()
    
    def _parse_dspy_facts(self, facts_text: str, source_content: str) -> List[FunFact]:
        """Parse facts generated by DSPy into FunFact objects."""
        
        if not facts_text:
            return []
        
        # Split by newlines and common separators
        fact_lines = re.split(r'[\n•\-]|\d+\.\s*', facts_text)
        fact_lines = [fact.strip() for fact in fact_lines if fact.strip()]
        
        facts = []
        for fact_text in fact_lines:
            if len(fact_text) < 15:  # Skip very short facts (increased minimum)
                continue
            
            # Validate that this looks like a complete sentence
            if not self._is_complete_sentence(fact_text):
                continue
            
            # Clean up the fact text more carefully
            fact_text = self._clean_fact_text(fact_text)
            
            # Skip if cleaning resulted in too short text
            if len(fact_text) < 20:
                continue
            
            # Categorize the fact
            category = self._categorize_fact(fact_text)
            
            # Calculate surprise level
            surprise_level = self._calculate_surprise_level(fact_text)
            
            # Find source snippet
            source_snippet = self._find_source_snippet(fact_text, source_content)
            
            facts.append(FunFact(
                fact=fact_text,
                category=category,
                surprise_level=surprise_level,
                verification_level='medium',  # DSPy generated facts need verification
                source_snippet=source_snippet
            ))
        
        return facts
    
    def _extract_rule_based_facts(self, content: str) -> List[FunFact]:
        """Extract facts using rule-based methods."""
        
        facts = []
        
        # Extract cost facts
        cost_facts = self._extract_cost_facts(content)
        facts.extend(cost_facts)
        
        # Extract time/duration facts
        time_facts = self._extract_time_facts(content)
        facts.extend(time_facts)
        
        # Extract numerical facts
        number_facts = self._extract_number_facts(content)
        facts.extend(number_facts)
        
        # Extract "first" facts
        first_facts = self._extract_first_facts(content)
        facts.extend(first_facts)
        
        # Extract architectural facts
        arch_facts = self._extract_architectural_facts(content)
        facts.extend(arch_facts)
        
        return facts
    
    def _extract_cost_facts(self, content: str) -> List[FunFact]:
        """Extract interesting cost-related facts."""
        
        facts = []
        
        # Find cost mentions
        cost_patterns = [
            r'(cost|budget|expense|price)[^.]*\\$([\\d,]+(?:\\.\\d+)?)[^.]*',
            r'\\$([\\d,]+(?:\\.\\d+)?)[^.]*(?:million|billion|thousand)[^.]*',
            r'([^.]*\\$[\\d,]+[^.]*(?:original|planned|expected|actual)[^.]*)'
        ]
        
        for pattern in cost_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                fact_text = match.group(0).strip()
                if len(fact_text) > 20:
                    fact = f"Did you know {fact_text.lower()}?"
                    facts.append(FunFact(
                        fact=fact,
                        category='cost',
                        surprise_level=0.7,  # Cost facts are usually surprising
                        verification_level='high',
                        source_snippet=fact_text
                    ))
        
        return facts[:2]  # Limit cost facts
    
    def _extract_time_facts(self, content: str) -> List[FunFact]:
        """Extract time and duration related facts."""
        
        facts = []
        
        # Find time duration patterns
        time_patterns = [
            r'took (\\d+) (?:years?|months?|weeks?|days?)',
            r'(\\d+) (?:years?|months?) to (?:build|complete|construct)',
            r'construction (?:lasted|took) (\\d+)',
            r'(?:built|completed) in (\\d+ (?:years?|months?))'
        ]
        
        for pattern in time_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                duration = match.group(1) if match.groups() else match.group(0)
                surrounding = self._get_surrounding_context(content, match.start(), match.end())
                
                if 'year' in duration.lower() and any(word in duration for word in ['10', '15', '20']):
                    surprise_level = 0.8  # Long construction times are surprising
                else:
                    surprise_level = 0.6
                
                fact = f"Did you know it {surrounding}?"
                facts.append(FunFact(
                    fact=fact,
                    category='time',
                    surprise_level=surprise_level,
                    verification_level='high',
                    source_snippet=surrounding
                ))
        
        return facts[:2]
    
    def _extract_number_facts(self, content: str) -> List[FunFact]:
        """Extract interesting numerical facts."""
        
        facts = []
        
        # Find impressive numbers
        number_patterns = [
            r'(\\d{1,3}(?:,\\d{3})*) (?:people|visitors|attendees|workers)',
            r'(\\d+) (?:stories|floors) (?:tall|high)',
            r'(\\d+) (?:feet|miles|yards) (?:tall|long|wide)',
            r'over (\\d{1,3}(?:,\\d{3})*) (?:people|visitors)'
        ]
        
        for pattern in number_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                number = match.group(1)
                surrounding = self._get_surrounding_context(content, match.start(), match.end())
                
                # Determine surprise level based on the number
                try:
                    num_value = int(number.replace(',', ''))
                    if num_value > 10000:
                        surprise_level = 0.8
                    elif num_value > 1000:
                        surprise_level = 0.7
                    else:
                        surprise_level = 0.5
                except:
                    surprise_level = 0.5
                
                fact = f"Did you know {surrounding}?"
                facts.append(FunFact(
                    fact=fact,
                    category='people' if 'people' in surrounding else 'size',
                    surprise_level=surprise_level,
                    verification_level='high',
                    source_snippet=surrounding
                ))
        
        return facts[:2]
    
    def _extract_first_facts(self, content: str) -> List[FunFact]:
        """Extract facts about 'firsts' and unique achievements."""
        
        facts = []
        
        # Look for complete sentences about firsts/originals
        sentences = re.split(r'[.!]', content)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 20:
                continue
                
            # Look for first/original/only patterns in complete sentences
            if re.search(r'\b(first|earliest|original|only)\b', sentence, re.IGNORECASE):
                # Clean up the sentence
                sentence = re.sub(r'\s+', ' ', sentence)  # Remove extra spaces
                if sentence and not sentence.endswith(('.', '!', '?')):
                    sentence += '.'
                
                # Format as a fact
                if sentence.lower().startswith(('the', 'it', 'this')):
                    fact = f"Did you know {sentence.lower()}"
                else:
                    fact = f"Did you know the {sentence.lower()}"
                
                facts.append(FunFact(
                    fact=fact,
                    category='first',
                    surprise_level=0.9,
                    verification_level='medium',
                    source_snippet=sentence
                ))
                
                if len(facts) >= 1:  # Limit to 1 fact
                    break
        
        return facts
    
    def _extract_architectural_facts(self, content: str) -> List[FunFact]:
        """Extract architectural and design facts."""
        
        facts = []
        
        # Look for complete sentences about architecture/design
        sentences = re.split(r'[.!]', content)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 20:
                continue
                
            # Look for design/architect patterns in complete sentences
            if re.search(r'\b(designed|architect|design|style|constructed)\b', sentence, re.IGNORECASE):
                # Clean up the sentence
                sentence = re.sub(r'\s+', ' ', sentence)
                if sentence and not sentence.endswith(('.', '!', '?')):
                    sentence += '.'
                
                # Format as a fact
                fact = f"Did you know {sentence.lower()}"
                
                facts.append(FunFact(
                    fact=fact,
                    category='architecture',
                    surprise_level=0.6,
                    verification_level='high',
                    source_snippet=sentence
                ))
                
                if len(facts) >= 1:  # Limit to 1 fact
                    break
        
        return facts
    
    def _categorize_fact(self, fact_text: str) -> str:
        """Categorize a fact based on its content."""
        
        fact_lower = fact_text.lower()
        
        for category, keywords in self.fact_categories.items():
            if any(keyword in fact_lower for keyword in keywords):
                return category
        
        return 'general'
    
    def _calculate_surprise_level(self, fact_text: str) -> float:
        """Calculate how surprising a fact is (0.0 to 1.0)."""
        
        surprise_indicators = {
            'high': ['only', 'never', 'secret', 'hidden', 'unusual', 'unique', 'first', 'last'],
            'medium': ['over', 'under', 'more than', 'less than', 'nearly', 'almost'],
            'low': ['built', 'designed', 'located', 'opened', 'closed']
        }
        
        fact_lower = fact_text.lower()
        
        for level, indicators in surprise_indicators.items():
            if any(indicator in fact_lower for indicator in indicators):
                if level == 'high':
                    return 0.8
                elif level == 'medium':
                    return 0.6
                else:
                    return 0.4
        
        return 0.5  # Default surprise level
    
    def _find_source_snippet(self, fact_text: str, source_content: str) -> str:
        """Find the source snippet that generated this fact."""
        
        # Try to find the most relevant sentence in the source
        sentences = re.split(r'[.!?]', source_content)
        
        # Look for sentences that contain key words from the fact
        fact_words = set(re.findall(r'\\b\\w+\\b', fact_text.lower()))
        best_match = ""
        best_score = 0
        
        for sentence in sentences:
            sentence_words = set(re.findall(r'\\b\\w+\\b', sentence.lower()))
            overlap = len(fact_words.intersection(sentence_words))
            
            if overlap > best_score:
                best_score = overlap
                best_match = sentence.strip()
        
        return best_match[:200] if best_match else fact_text[:200]
    
    def _get_surrounding_context(self, content: str, start: int, end: int, 
                                context_chars: int = 100) -> str:
        """Get surrounding context for a match in the content."""
        
        context_start = max(0, start - context_chars)
        context_end = min(len(content), end + context_chars)
        context = content[context_start:context_end]
        
        # Try to start and end at word boundaries
        if context_start > 0:
            space_pos = context.find(' ')
            if space_pos != -1:
                context = context[space_pos + 1:]
        
        if context_end < len(content):
            space_pos = context.rfind(' ')
            if space_pos != -1:
                context = context[:space_pos]
        
        return context.strip()
    
    def _rank_facts_by_interest(self, facts: List[FunFact]) -> List[FunFact]:
        """Rank facts by how interesting/surprising they are."""
        
        # Remove duplicates first
        unique_facts = []
        seen_facts = set()
        
        for fact in facts:
            fact_key = fact.fact.lower().replace(' ', '')[:50]  # Simple deduplication
            if fact_key not in seen_facts:
                seen_facts.add(fact_key)
                unique_facts.append(fact)
        
        # Sort by surprise level and category diversity
        def fact_score(fact: FunFact) -> float:
            score = fact.surprise_level
            
            # Bonus for certain categories
            category_bonus = {
                'first': 0.2,
                'cost': 0.15,
                'mystery': 0.15,
                'time': 0.1,
                'people': 0.1
            }
            
            score += category_bonus.get(fact.category, 0)
            
            # Penalty for very long facts
            if len(fact.fact) > 200:
                score -= 0.1
            
            return score
        
        unique_facts.sort(key=fact_score, reverse=True)
        return unique_facts
    
    def _is_complete_sentence(self, text: str) -> bool:
        """Check if the text appears to be a complete sentence (simplified)."""
        
        text = text.strip()
        
        # Must have minimum length
        if len(text) < 20:
            return False
        
        # Should end with proper punctuation
        if not text.endswith(('.', '!', '?')):
            return False
        
        # Should have multiple words
        if len(text.split()) < 5:
            return False
        
        # Check for obviously broken patterns
        if text.endswith(' fruitio.') or text.startswith('d ') or text.endswith(' f?'):
            return False
            
        return True
    
    def _clean_fact_text(self, text: str) -> str:
        """Clean and normalize fact text (simplified)."""
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove leading/trailing quotes that might be artifacts
        text = text.strip('"\'')
        
        # Ensure proper ending punctuation
        if text and not text.endswith(('.', '!', '?')):
            text += '.'
        
        return text
    
    def format_facts_for_display(self, facts: List[FunFact]) -> List[str]:
        """Format facts for display in the tourism app."""
        
        formatted = []
        for fact in facts:
            # Ensure facts start with engaging phrases
            fact_text = fact.fact
            if not any(fact_text.lower().startswith(phrase) for phrase in 
                      ['did you know', 'believe it or not', 'surprisingly', 'amazingly']):
                fact_text = f"Did you know {fact_text.lower()}"
            
            # Ensure proper ending
            if not fact_text.endswith(('.', '!', '?')):
                fact_text += '.'
            
            # Limit length
            if len(fact_text.split()) > self.config.max_fun_fact_length:
                words = fact_text.split()[:self.config.max_fun_fact_length]
                fact_text = ' '.join(words) + '...'
            
            formatted.append(fact_text)
        
        return formatted
    
    def get_fact_statistics(self, facts: List[FunFact]) -> Dict:
        """Get statistics about the extracted facts."""
        
        if not facts:
            return {'total': 0}
        
        categories = {}
        total_surprise = 0
        verification_levels = {}
        
        for fact in facts:
            # Count categories
            categories[fact.category] = categories.get(fact.category, 0) + 1
            
            # Sum surprise levels
            total_surprise += fact.surprise_level
            
            # Count verification levels
            verification_levels[fact.verification_level] = verification_levels.get(fact.verification_level, 0) + 1
        
        return {
            'total': len(facts),
            'average_surprise_level': total_surprise / len(facts),
            'categories': categories,
            'verification_levels': verification_levels,
            'most_surprising': max(facts, key=lambda f: f.surprise_level).fact if facts else None
        }