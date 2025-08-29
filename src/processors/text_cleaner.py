"""
Text cleaning and normalization for market intelligence data

This module handles cleaning and preprocessing of tweet text to prepare it for
analysis. It includes Unicode normalization, URL removal, and language-specific
processing for Indian markets.

TODO:
- Add more sophisticated emoji handling
- Implement better language detection
- Add support for more Indian languages
- Consider adding spell check functionality

# FIXME: Sometimes crashes on very long texts (>10k chars)
# FIXME: Language detection could be more accurate
# FIXME: Need better handling of mixed language content

# NOTE: This cleaner is designed specifically for financial market text
# and handles common patterns found in trading discussions.
# Consider adding domain-specific cleaning rules for other markets.

Author: Developer Team
Last Updated: 2024-01-15
"""

import logging
import re
import unicodedata
from typing import List, Optional

# Import config directly to avoid circular imports
try:
    from config import processing_config
except ImportError:
    # Fallback for testing
    class ProcessingConfig:
        REMOVE_URLS = True
        REMOVE_EMOJIS = False
        REMOVE_SPECIAL_CHARS = False
        NORMALIZE_UNICODE = True
        MIN_TEXT_LENGTH = 10
        MAX_TEXT_LENGTH = 1000
    
    processing_config = ProcessingConfig()

logger = logging.getLogger(__name__)

class TextCleaner:
    """
    Advanced text cleaner for market intelligence data
    
    Features:
    - Unicode normalization and cleaning
    - URL and emoji removal (configurable)
    - Language-specific processing
    - Text validation and quality checks
    
    Note: This cleaner is designed specifically for financial market text
    and handles common patterns found in trading discussions.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.TextCleaner")
        
        # Compile regex patterns for efficiency
        self.url_pattern = re.compile(
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+',
            re.IGNORECASE
        )
        
        # Emoji pattern (basic)
        self.emoji_pattern = re.compile(
            r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF\U00002702-\U000027B0\U000024C2-\U0001F251]+',
            re.UNICODE
        )
        
        # Special characters that might be useful in financial text
        self.special_chars_pattern = re.compile(r'[^\w\s#@$%&*()\-+=<>.,!?;:/\n]')
        
        # Indian language patterns for better cleaning
        self.indian_language_patterns = {
            'hi': re.compile(r'[\u0900-\u097F]'),  # Devanagari
            'gu': re.compile(r'[\u0A80-\u0AFF]'),  # Gujarati
            'bn': re.compile(r'[\u0980-\U0001F251]+', re.UNICODE)
        }
        
        self.logger.info("TextCleaner initialized with language-specific patterns")
    
    def clean_text(self, text: str, language: str = "en") -> str:
        """
        Clean and normalize text for analysis
        
        Args:
            text: Raw text to clean
            language: Language of the text (en, hi, gu, bn)
            
        Returns:
            Cleaned and normalized text
        """
        if not text:
            return ""
        
        try:
            # Store original length for logging
            original_length = len(text)
            
            # Step 1: Unicode normalization
            if processing_config.NORMALIZE_UNICODE:
                text = self._normalize_unicode(text)
            
            # Step 2: Remove URLs if configured
            if processing_config.REMOVE_URLS:
                text = self._remove_urls(text)
            
            # Step 3: Remove emojis if configured
            if processing_config.REMOVE_EMOJIS:
                text = self._remove_emojis(text)
            
            # Step 4: Remove special characters if configured
            if processing_config.REMOVE_SPECIAL_CHARS:
                text = self._remove_special_chars(text)
            
            # Step 5: Language-specific cleaning
            text = self._apply_language_specific_cleaning(text, language)
            
            # Step 6: Final cleanup
            text = self._final_cleanup(text)
            
            # Log cleaning results
            cleaned_length = len(text)
            reduction = ((original_length - cleaned_length) / original_length) * 100 if original_length > 0 else 0
            
            self.logger.debug(f"Text cleaned: {original_length} -> {cleaned_length} chars ({reduction:.1f}% reduction)")
            
            return text
            
        except Exception as e:
            self.logger.error(f"Error cleaning text: {e}")
            return text  # Return original text if cleaning fails
    
    def _normalize_unicode(self, text: str) -> str:
        """Normalize Unicode characters and remove zero-width characters"""
        try:
            # Normalize to NFC form
            text = unicodedata.normalize('NFC', text)
            
            # Remove zero-width characters that can cause issues
            text = re.sub(r'[\u200B-\u200D\uFEFF]', '', text)
            
            # Normalize whitespace
            text = re.sub(r'\s+', ' ', text)
            
            return text.strip()
            
        except Exception as e:
            self.logger.debug(f"Unicode normalization failed: {e}")
            return text
    
    def _remove_urls(self, text: str) -> str:
        """Remove URLs from text"""
        try:
            # Replace URLs with space to maintain word boundaries
            text = self.url_pattern.sub(' ', text)
            
            # Clean up multiple spaces
            text = re.sub(r'\s+', ' ', text)
            
            return text.strip()
            
        except Exception as e:
            self.logger.debug(f"URL removal failed: {e}")
            return text
    
    def _remove_emojis(self, text: str) -> str:
        """Remove emojis from text"""
        try:
            # Replace emojis with space
            text = self.emoji_pattern.sub(' ', text)
            
            # Clean up multiple spaces
            text = re.sub(r'\s+', ' ', text)
            
            return text.strip()
            
        except Exception as e:
            self.logger.debug(f"Emoji removal failed: {e}")
            return text
    
    def _remove_special_chars(self, text: str) -> str:
        """Remove special characters while preserving important ones"""
        try:
            # Keep important financial characters
            important_chars = r'[^\w\s#@$%&*()\-+=<>.,!?;:/\n]'
            text = re.sub(important_chars, ' ', text)
            
            # Clean up multiple spaces
            text = re.sub(r'\s+', ' ', text)
            
            return text.strip()
            
        except Exception as e:
            self.logger.debug(f"Special character removal failed: {e}")
            return text
    
    def _apply_language_specific_cleaning(self, text: str, language: str) -> str:
        """Apply language-specific text cleaning rules"""
        try:
            if language == "en":
                # English-specific cleaning
                text = self._clean_english_text(text)
            elif language in ["hi", "gu", "bn"]:
                # Indian language cleaning
                text = self._clean_indian_language_text(text, language)
            
            return text
            
        except Exception as e:
            self.logger.debug(f"Language-specific cleaning failed: {e}")
            return text
    
    def _clean_english_text(self, text: str) -> str:
        """Clean English text with financial context"""
        try:
            # Preserve financial abbreviations
            financial_abbrevs = ['RSI', 'MACD', 'EMA', 'SMA', 'RSI', 'ATR', 'BB']
            
            # Convert to lowercase but preserve important abbreviations
            text_lower = text.lower()
            
            for abbrev in financial_abbrevs:
                if abbrev.lower() in text_lower:
                    # Replace with original case
                    text = re.sub(re.escape(abbrev.lower()), abbrev, text, flags=re.IGNORECASE)
            
            # Clean up common financial text patterns
            text = re.sub(r'\b(stock|market|trading|investing)\b', lambda m: m.group(1).title(), text, flags=re.IGNORECASE)
            
            return text
            
        except Exception as e:
            self.logger.debug(f"English text cleaning failed: {e}")
            return text
    
    def _clean_indian_language_text(self, text: str, language: str) -> str:
        """Clean Indian language text"""
        try:
            # Basic cleaning for Indian languages
            # Remove excessive punctuation
            text = re.sub(r'[।॥]{2,}', '।', text)  # Multiple dandas
            text = re.sub(r'[!]{2,}', '!', text)   # Multiple exclamation marks
            
            # Normalize common variations
            if language == "hi":
                # Hindi-specific cleaning
                text = re.sub(r'[ँं]{2,}', 'ं', text)  # Multiple chandrabindus
            elif language == "gu":
                # Gujarati-specific cleaning
                text = re.sub(r'[ઁ]{2,}', 'ઁ', text)  # Multiple chandrabindus
            elif language == "bn":
                # Bengali-specific cleaning
                text = re.sub(r'[ঁ]{2,}', 'ঁ', text)  # Multiple chandrabindus
            
            return text
            
        except Exception as e:
            self.logger.debug(f"Indian language cleaning failed: {e}")
            return text
    
    def _final_cleanup(self, text: str) -> str:
        """Final text cleanup and validation"""
        try:
            # Remove leading/trailing whitespace
            text = text.strip()
            
            # Remove excessive whitespace
            text = re.sub(r'\s+', ' ', text)
            
            # Validate text length
            if len(text) < processing_config.MIN_TEXT_LENGTH:
                self.logger.debug(f"Text too short after cleaning: {len(text)} chars")
                return ""
            
            if len(text) > processing_config.MAX_TEXT_LENGTH:
                self.logger.debug(f"Text truncated from {len(text)} to {processing_config.MAX_TEXT_LENGTH} chars")
                text = text[:processing_config.MAX_TEXT_LENGTH]
            
            return text
            
        except Exception as e:
            self.logger.debug(f"Final cleanup failed: {e}")
            return text
    
    def extract_hashtags(self, text: str) -> List[str]:
        """Extract hashtags from text"""
        try:
            hashtags = re.findall(r'#\w+', text)
            # Remove duplicates and sort
            return sorted(list(set(hashtags)))
            
        except Exception as e:
            self.logger.debug(f"Hashtag extraction failed: {e}")
            return []
    
    def extract_mentions(self, text: str) -> List[str]:
        """Extract mentions from text"""
        try:
            mentions = re.findall(r'@\w+', text)
            # Remove duplicates and sort
            return sorted(list(set(mentions)))
            
        except Exception as e:
            self.logger.debug(f"Mention extraction failed: {e}")
            return []
    
    def validate_text(self, text: str) -> bool:
        """Validate if text meets quality requirements"""
        try:
            if not text or len(text.strip()) == 0:
                return False
            
            if len(text) < processing_config.MIN_TEXT_LENGTH:
                return False
            
            if len(text) > processing_config.MAX_TEXT_LENGTH:
                return False
            
            # Check if text contains meaningful content (not just special chars)
            meaningful_chars = re.sub(r'[^\w\s]', '', text)
            if len(meaningful_chars.strip()) < processing_config.MIN_TEXT_LENGTH // 2:
                return False
            
            return True
            
        except Exception as e:
            self.logger.debug(f"Text validation failed: {e}")
            return False
    
    def get_cleaning_stats(self, original_text: str, cleaned_text: str) -> dict:
        """Get statistics about the cleaning process"""
        try:
            original_length = len(original_text) if original_text else 0
            cleaned_length = len(cleaned_text) if cleaned_text else 0
            
            reduction = ((original_length - cleaned_length) / original_length) * 100 if original_length > 0 else 0
            
            return {
                "original_length": original_length,
                "cleaned_length": cleaned_length,
                "reduction_percentage": round(reduction, 2),
                "characters_removed": original_length - cleaned_length,
                "cleaning_successful": cleaned_length > 0
            }
            
        except Exception as e:
            self.logger.debug(f"Stats calculation failed: {e}")
            return {
                "original_length": 0,
                "cleaned_length": 0,
                "reduction_percentage": 0,
                "characters_removed": 0,
                "cleaning_successful": False
            } 