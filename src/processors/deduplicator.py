"""
Data deduplication module for tweet data

Implements efficient deduplication strategies including:
- Exact match deduplication
- Similarity-based deduplication using TF-IDF
- Memory-efficient processing for large datasets
"""

import logging
import hashlib
from typing import List, Dict, Any, Set, Tuple
from collections import defaultdict
try:
    import numpy as np
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    np = None
    TfidfVectorizer = None
    cosine_similarity = None

# Import config directly to avoid circular imports
try:
    from config import processing_config
except ImportError:
    # Fallback for testing
    class ProcessingConfig:
        TFIDF_MAX_FEATURES = 1000
        TFIDF_MIN_DF = 0.01
        TFIDF_MAX_DF = 0.95
        SIMILARITY_THRESHOLD = 0.85
    
    processing_config = ProcessingConfig()

try:
    from .text_cleaner import TextCleaner
except ImportError:
    # Fallback for testing
    class TextCleaner:
        def clean_text(self, text, language="en"):
            return text
        def extract_hashtags(self, text):
            import re
            return re.findall(r'#\w+', text)

logger = logging.getLogger(__name__)

class Deduplicator:
    """
    Efficient deduplication for tweet data
    
    Features:
    - Multiple deduplication strategies
    - Memory-efficient processing
    - Configurable similarity thresholds
    - Batch processing for large datasets
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.Deduplicator")
        self.text_cleaner = TextCleaner()
        
        # Deduplication state
        self.processed_hashes = set()
        self.tfidf_vectorizer = None
        self.tfidf_matrix = None
        self.processed_texts = []
        
        # Performance tracking
        self.stats = {
            "total_processed": 0,
            "duplicates_removed": 0,
            "exact_matches": 0,
            "similarity_matches": 0
        }
        
        self.logger.info("Deduplicator initialized")
    
    def deduplicate_tweets(self, tweets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate tweets from a list
        
        Args:
            tweets: List of tweet dictionaries
            
        Returns:
            List of unique tweets
        """
        if not tweets:
            return []
        
        self.logger.info(f"Starting deduplication for {len(tweets)} tweets")
        
        # Reset stats for new batch
        self.stats["total_processed"] = len(tweets)
        self.stats["duplicates_removed"] = 0
        
        try:
            # First pass: exact match deduplication
            unique_tweets = self._exact_deduplication(tweets)
            
            # Second pass: similarity-based deduplication
            if processing_config.DEDUPLICATION_ENABLED:
                unique_tweets = self._similarity_deduplication(unique_tweets)
            
            # Update stats
            self.stats["duplicates_removed"] = len(tweets) - len(unique_tweets)
            
            self.logger.info(f"Deduplication completed: {len(tweets)} -> {len(unique_tweets)} tweets")
            self.logger.info(f"Removed {self.stats['duplicates_removed']} duplicates")
            
            return unique_tweets
            
        except Exception as e:
            self.logger.error(f"Error during deduplication: {e}")
            return tweets
    
    def _exact_deduplication(self, tweets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove exact duplicate tweets"""
        unique_tweets = []
        seen_hashes = set()
        
        for tweet in tweets:
            # Create content hash
            content_hash = self._create_content_hash(tweet)
            
            if content_hash not in seen_hashes:
                seen_hashes.add(content_hash)
                unique_tweets.append(tweet)
            else:
                self.stats["exact_matches"] += 1
        
        self.logger.debug(f"Exact deduplication: {len(tweets)} -> {len(unique_tweets)} tweets")
        return unique_tweets
    
    def _similarity_deduplication(self, tweets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove similar tweets using TF-IDF and cosine similarity"""
        if not SKLEARN_AVAILABLE:
            self.logger.warning("sklearn not available, skipping similarity deduplication")
            return tweets
            
        if len(tweets) < 2:
            return tweets
        
        try:
            # Prepare text data
            texts = [self._prepare_text_for_similarity(tweet) for tweet in tweets]
            
            # Create TF-IDF vectors
            if not self.tfidf_vectorizer:
                self.tfidf_vectorizer = TfidfVectorizer(
                    max_features=processing_config.TFIDF_MAX_FEATURES,
                    min_df=processing_config.TFIDF_MIN_DF,
                    max_df=processing_config.TFIDF_MAX_DF,
                    stop_words='english',
                    ngram_range=(1, 2)
                )
            
            # Fit and transform
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(texts)
            
            # Find similar tweets
            unique_indices = self._find_unique_indices(tfidf_matrix)
            
            # Return unique tweets
            unique_tweets = [tweets[i] for i in unique_indices]
            
            self.logger.debug(f"Similarity deduplication: {len(tweets)} -> {len(unique_tweets)} tweets")
            return unique_tweets
            
        except Exception as e:
            self.logger.error(f"Error in similarity deduplication: {e}")
            return tweets
    
    def _prepare_text_for_similarity(self, tweet: Dict[str, Any]) -> str:
        """Prepare tweet text for similarity comparison"""
        try:
            # Combine relevant fields
            text_parts = []
            
            # Main content
            if 'content' in tweet:
                content = self.text_cleaner.clean_text(tweet['content'])
                text_parts.append(content)
            
            # Hashtags
            if 'hashtags' in tweet and tweet['hashtags']:
                hashtags = ' '.join(tweet['hashtags'])
                text_parts.append(hashtags)
            
            # Username (for context)
            if 'username' in tweet:
                text_parts.append(tweet['username'])
            
            # Combine all parts
            combined_text = ' '.join(text_parts)
            
            # Clean and normalize
            cleaned_text = self.text_cleaner.clean_text(combined_text)
            
            return cleaned_text.lower()
            
        except Exception as e:
            self.logger.debug(f"Error preparing text for similarity: {e}")
            return str(tweet.get('content', ''))
    
    def _find_unique_indices(self, tfidf_matrix) -> List[int]:
        """Find indices of unique tweets based on similarity"""
        unique_indices = []
        similarity_threshold = processing_config.SIMILARITY_THRESHOLD
        
        try:
            # Calculate cosine similarity
            similarity_matrix = cosine_similarity(tfidf_matrix)
            
            # Find unique tweets
            for i in range(len(similarity_matrix)):
                is_unique = True
                
                # Check similarity with previously selected tweets
                for j in unique_indices:
                    if similarity_matrix[i][j] > similarity_threshold:
                        is_unique = False
                        self.stats["similarity_matches"] += 1
                        break
                
                if is_unique:
                    unique_indices.append(i)
            
            return unique_indices
            
        except Exception as e:
            self.logger.error(f"Error finding unique indices: {e}")
            return list(range(len(tfidf_matrix)))
    
    def _create_content_hash(self, tweet: Dict[str, Any]) -> str:
        """Create a hash of tweet content for exact matching"""
        try:
            # Create a string representation of key fields
            content_string = ""
            
            # Content
            if 'content' in tweet:
                content_string += str(tweet['content']).lower().strip()
            
            # Username
            if 'username' in tweet:
                content_string += str(tweet['username']).lower().strip()
            
            # Timestamp (to minute precision to group similar tweets)
            if 'timestamp' in tweet:
                timestamp = tweet['timestamp']
                if hasattr(timestamp, 'strftime'):
                    # Round to minute for grouping
                    rounded_time = timestamp.replace(second=0, microsecond=0)
                    content_string += str(rounded_time)
            
            # Create hash
            content_hash = hashlib.md5(content_string.encode('utf-8')).hexdigest()
            return content_hash
            
        except Exception as e:
            self.logger.debug(f"Error creating content hash: {e}")
            return hashlib.md5(str(tweet).encode('utf-8')).hexdigest()
    
    def batch_deduplicate(self, tweets: List[Dict[str, Any]], batch_size: int = 1000) -> List[Dict[str, Any]]:
        """
        Process large datasets in batches for memory efficiency
        
        Args:
            tweets: List of all tweets
            batch_size: Size of each batch
            
        Returns:
            List of unique tweets
        """
        if len(tweets) <= batch_size:
            return self.deduplicate_tweets(tweets)
        
        self.logger.info(f"Processing {len(tweets)} tweets in batches of {batch_size}")
        
        unique_tweets = []
        total_batches = (len(tweets) + batch_size - 1) // batch_size
        
        for i in range(0, len(tweets), batch_size):
            batch = tweets[i:i + batch_size]
            batch_num = (i // batch_size) + 1
            
            self.logger.info(f"Processing batch {batch_num}/{total_batches} ({len(batch)} tweets)")
            
            # Deduplicate batch
            unique_batch = self.deduplicate_tweets(batch)
            
            # Add to results
            unique_tweets.extend(unique_batch)
            
            # Clear batch-specific state
            self._clear_batch_state()
        
        # Final deduplication across all batches
        final_unique = self.deduplicate_tweets(unique_tweets)
        
        self.logger.info(f"Batch processing completed: {len(tweets)} -> {len(final_unique)} tweets")
        return final_unique
    
    def _clear_batch_state(self):
        """Clear batch-specific state to free memory"""
        self.tfidf_vectorizer = None
        self.tfidf_matrix = None
        self.processed_texts = []
    
    def get_deduplication_stats(self) -> Dict[str, Any]:
        """Get deduplication statistics"""
        return {
            **self.stats,
            "duplication_rate": self.stats["duplicates_removed"] / max(self.stats["total_processed"], 1),
            "retention_rate": 1 - (self.stats["duplicates_removed"] / max(self.stats["total_processed"], 1))
        }
    
    def reset_stats(self):
        """Reset deduplication statistics"""
        self.stats = {
            "total_processed": 0,
            "duplicates_removed": 0,
            "exact_matches": 0,
            "similarity_matches": 0
        }
        self.logger.info("Deduplication statistics reset")
    
    def cleanup(self):
        """Cleanup resources"""
        self._clear_batch_state()
        self.processed_hashes.clear()
        self.logger.info("Deduplicator cleanup completed") 