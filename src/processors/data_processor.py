"""
Main data processor for tweet data

Coordinates text cleaning, deduplication, and data validation.
Provides a unified interface for processing raw tweet data.
"""

import logging
import asyncio
from typing import List, Dict, Any, Optional, Generator
from datetime import datetime
import pandas as pd

from .text_cleaner import TextCleaner
from .deduplicator import Deduplicator
from config import processing_config, performance_config

logger = logging.getLogger(__name__)

class DataProcessor:
    """
    Main data processor for tweet data
    
    Features:
    - Text cleaning and normalization
    - Data deduplication
    - Data validation and quality checks
    - Batch processing for large datasets
    - Performance monitoring
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.DataProcessor")
        self.text_cleaner = TextCleaner()
        self.deduplicator = Deduplicator()
        
        # Processing statistics
        self.stats = {
            "total_processed": 0,
            "cleaned": 0,
            "deduplicated": 0,
            "validated": 0,
            "errors": 0,
            "start_time": datetime.now()
        }
        
        self.logger.info("DataProcessor initialized")
    
    async def process_tweets(self, tweets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process a list of raw tweets
        
        Args:
            tweets: List of raw tweet dictionaries
            
        Returns:
            List of processed and cleaned tweets
        """
        if not tweets:
            return []
        
        self.logger.info(f"Starting processing for {len(tweets)} tweets")
        start_time = datetime.now()
        
        try:
            # Reset stats for new batch
            self.stats["total_processed"] = len(tweets)
            self.stats["cleaned"] = 0
            self.stats["deduplicated"] = 0
            self.stats["validated"] = 0
            self.stats["errors"] = 0
            
            # Process in batches if configured
            if performance_config.BATCH_SIZE > 0 and len(tweets) > performance_config.BATCH_SIZE:
                processed_tweets = await self._process_in_batches(tweets)
            else:
                processed_tweets = await self._process_batch(tweets)
            
            # Update final stats
            elapsed_time = (datetime.now() - start_time).total_seconds()
            self.stats["processing_time_seconds"] = elapsed_time
            
            self.logger.info(f"Processing completed: {len(tweets)} -> {len(processed_tweets)} tweets in {elapsed_time:.2f}s")
            
            return processed_tweets
            
        except Exception as e:
            self.logger.error(f"Error during processing: {e}")
            self.stats["errors"] += 1
            raise
    
    async def _process_in_batches(self, tweets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process tweets in batches for memory efficiency"""
        batch_size = performance_config.BATCH_SIZE
        total_batches = (len(tweets) + batch_size - 1) // batch_size
        
        self.logger.info(f"Processing {len(tweets)} tweets in {total_batches} batches of {batch_size}")
        
        all_processed_tweets = []
        
        for i in range(0, len(tweets), batch_size):
            batch = tweets[i:i + batch_size]
            batch_num = (i // batch_size) + 1
            
            self.logger.info(f"Processing batch {batch_num}/{total_batches} ({len(batch)} tweets)")
            
            # Process batch
            processed_batch = await self._process_batch(batch)
            all_processed_tweets.extend(processed_batch)
            
            # Small delay between batches to prevent memory buildup
            if i + batch_size < len(tweets):
                await asyncio.sleep(0.1)
        
        # Final deduplication across all batches
        if processing_config.DEDUPLICATION_ENABLED:
            self.logger.info("Performing final cross-batch deduplication")
            all_processed_tweets = self.deduplicator.deduplicate_tweets(all_processed_tweets)
        
        return all_processed_tweets
    
    async def _process_batch(self, tweets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process a single batch of tweets"""
        try:
            # Step 1: Clean and normalize text
            cleaned_tweets = await self._clean_tweets(tweets)
            self.stats["cleaned"] += len(cleaned_tweets)
            
            # Step 2: Validate data quality
            validated_tweets = await self._validate_tweets(cleaned_tweets)
            self.stats["validated"] += len(validated_tweets)
            
            # Step 3: Deduplicate
            if processing_config.DEDUPLICATION_ENABLED:
                unique_tweets = self.deduplicator.deduplicate_tweets(validated_tweets)
                self.stats["deduplicated"] += len(unique_tweets)
            else:
                unique_tweets = validated_tweets
            
            return unique_tweets
            
        except Exception as e:
            self.logger.error(f"Error processing batch: {e}")
            self.stats["errors"] += 1
            return tweets
    
    async def _clean_tweets(self, tweets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Clean and normalize tweet text"""
        cleaned_tweets = []
        
        for tweet in tweets:
            try:
                cleaned_tweet = tweet.copy()
                
                # Clean main content
                if 'content' in tweet and tweet['content']:
                    original_content = tweet['content']
                    cleaned_content = self.text_cleaner.clean_text(
                        original_content, 
                        tweet.get('language', 'en')
                    )
                    
                    if cleaned_content:  # Only keep if cleaning was successful
                        cleaned_tweet['content'] = cleaned_content
                        cleaned_tweet['original_content'] = original_content
                        cleaned_tweet['cleaned_at'] = datetime.now()
                        
                        # Update text statistics
                        text_stats = self.text_cleaner.get_text_statistics(cleaned_content)
                        cleaned_tweet['text_stats'] = text_stats
                        
                        cleaned_tweets.append(cleaned_tweet)
                    else:
                        self.logger.debug(f"Skipping tweet with empty content after cleaning")
                else:
                    # Keep tweets without content for now
                    cleaned_tweets.append(cleaned_tweet)
                    
            except Exception as e:
                self.logger.debug(f"Error cleaning tweet: {e}")
                cleaned_tweets.append(tweet)
        
        return cleaned_tweets
    
    async def _validate_tweets(self, tweets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate tweet data quality"""
        validated_tweets = []
        
        for tweet in tweets:
            try:
                if self._is_tweet_valid(tweet):
                    validated_tweets.append(tweet)
                else:
                    self.logger.debug(f"Skipping invalid tweet: {tweet.get('tweet_id', 'unknown')}")
                    
            except Exception as e:
                self.logger.debug(f"Error validating tweet: {e}")
                # Keep tweet if validation fails
                validated_tweets.append(tweet)
        
        return validated_tweets
    
    def _is_tweet_valid(self, tweet: Dict[str, Any]) -> bool:
        """Check if a tweet meets quality standards"""
        try:
            # Check required fields
            required_fields = ['tweet_id', 'username', 'timestamp', 'content']
            for field in required_fields:
                if field not in tweet or not tweet[field]:
                    return False
            
            # Check content length
            content = tweet['content']
            if not isinstance(content, str) or len(content.strip()) < processing_config.MIN_TEXT_LENGTH:
                return False
            
            # Check timestamp validity
            timestamp = tweet['timestamp']
            if not timestamp:
                return False
            
            # Check if tweet is not too old (more than 24 hours)
            if isinstance(timestamp, str):
                try:
                    timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                except:
                    return False
            
            if (datetime.now() - timestamp).days > 1:
                return False
            
            return True
            
        except Exception as e:
            self.logger.debug(f"Error in tweet validation: {e}")
            return False
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """Get processing statistics"""
        current_time = datetime.now()
        uptime = current_time - self.stats["start_time"]
        
        return {
            **self.stats,
            "uptime_seconds": uptime.total_seconds(),
            "tweets_per_second": self.stats["total_processed"] / max(uptime.total_seconds(), 1),
            "success_rate": (self.stats["validated"] + self.stats["deduplicated"]) / max(self.stats["total_processed"], 1),
            "cleaning_success_rate": self.stats["cleaned"] / max(self.stats["total_processed"], 1)
        }
    
    def get_deduplication_stats(self) -> Dict[str, Any]:
        """Get deduplication statistics"""
        return self.deduplicator.get_deduplication_stats()
    
    def reset_stats(self):
        """Reset processing statistics"""
        self.stats = {
            "total_processed": 0,
            "cleaned": 0,
            "deduplicated": 0,
            "validated": 0,
            "errors": 0,
            "start_time": datetime.now()
        }
        self.deduplicator.reset_stats()
        self.logger.info("Processing statistics reset")
    
    def cleanup(self):
        """Cleanup resources"""
        self.deduplicator.cleanup()
        self.logger.info("DataProcessor cleanup completed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.cleanup() 