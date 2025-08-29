"""
Base collector class for data collection operations
"""

import asyncio
import logging
import random
import time
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Generator
from dataclasses import dataclass
from datetime import datetime, timedelta

from config import collection_config, logging_config

logger = logging.getLogger(__name__)

@dataclass
class TweetData:
    """Data structure for collected tweet information"""
    tweet_id: str
    username: str
    timestamp: datetime
    content: str
    hashtags: List[str]
    mentions: List[str]
    engagement_metrics: Dict[str, int]
    language: str
    sentiment_score: Optional[float] = None
    collected_at: datetime = None
    
    def __post_init__(self):
        if self.collected_at is None:
            self.collected_at = datetime.now()

class BaseCollector(ABC):
    """
    Abstract base class for all data collectors
    
    Provides common functionality for:
    - Rate limiting and anti-bot measures
    - Error handling and retry logic
    - Data validation and logging
    - Performance monitoring
    """
    
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(f"{__name__}.{name}")
        self.stats = {
            "tweets_collected": 0,
            "errors": 0,
            "start_time": datetime.now(),
            "last_collection": None
        }
        
        # Rate limiting
        self.request_count = 0
        self.last_request_time = time.time()
        self.rate_limit_reset_time = time.time() + 3600  # 1 hour
        
        # Anti-bot measures
        self.user_agents = self._load_user_agents()
        self.current_user_agent = random.choice(self.user_agents)
        
        self.logger.info(f"Initialized {name} collector")
    
    def _load_user_agents(self) -> List[str]:
        """Load a list of user agents for rotation"""
        return [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:89.0) Gecko/20100101 Firefox/89.0"
        ]
    
    async def collect_data(self, hashtags: List[str], max_tweets: int = None) -> Generator[TweetData, None, None]:
        """
        Main collection method - coordinates the entire collection process
        
        Args:
            hashtags: List of hashtags to search for
            max_tweets: Maximum number of tweets to collect (None for unlimited)
        
        Yields:
            TweetData objects as they are collected
        """
        if max_tweets is None:
            max_tweets = collection_config.MIN_TWEETS_TARGET
            
        self.logger.info(f"Starting collection for {len(hashtags)} hashtags, target: {max_tweets} tweets")
        
        collected_count = 0
        start_time = time.time()
        
        try:
            for hashtag in hashtags:
                if collected_count >= max_tweets:
                    break
                    
                self.logger.info(f"Collecting data for hashtag: {hashtag}")
                
                async for tweet in self._collect_for_hashtag(hashtag, max_tweets - collected_count):
                    if tweet:
                        yield tweet
                        collected_count += 1
                        
                        # Update stats
                        self.stats["tweets_collected"] += 1
                        self.stats["last_collection"] = datetime.now()
                        
                        # Check if we've reached our target
                        if collected_count >= max_tweets:
                            break
                            
                        # Rate limiting
                        await self._rate_limit()
                        
        except Exception as e:
            self.logger.error(f"Error during collection: {e}")
            self.stats["errors"] += 1
            raise
        
        finally:
            elapsed_time = time.time() - start_time
            self.logger.info(f"Collection completed. Collected {collected_count} tweets in {elapsed_time:.2f} seconds")
    
    @abstractmethod
    async def _collect_for_hashtag(self, hashtag: str, max_tweets: int) -> Generator[TweetData, None, None]:
        """
        Abstract method to collect data for a specific hashtag
        
        Args:
            hashtag: The hashtag to search for
            max_tweets: Maximum tweets to collect for this hashtag
            
        Yields:
            TweetData objects
        """
        pass
    
    async def _rate_limit(self):
        """Implement intelligent rate limiting"""
        # Check if we need to reset rate limit
        if time.time() > self.rate_limit_reset_time:
            self.request_count = 0
            self.rate_limit_reset_time = time.time() + 3600
        
        # Check if we're at the limit
        if self.request_count >= collection_config.MAX_TWEETS_PER_HOUR:
            wait_time = self.rate_limit_reset_time - time.time()
            if wait_time > 0:
                self.logger.info(f"Rate limit reached, waiting {wait_time:.2f} seconds")
                await asyncio.sleep(wait_time)
                self.request_count = 0
                self.rate_limit_reset_time = time.time() + 3600
        
        # Random delay between requests
        delay = random.uniform(
            collection_config.RANDOM_DELAY_MIN,
            collection_config.RANDOM_DELAY_MAX
        )
        await asyncio.sleep(delay)
        
        self.request_count += 1
        self.last_request_time = time.time()
    
    def _rotate_user_agent(self):
        """Rotate user agent for anti-bot measures"""
        if collection_config.USER_AGENT_ROTATION:
            self.current_user_agent = random.choice(self.user_agents)
            self.logger.debug(f"Rotated user agent to: {self.current_user_agent[:50]}...")
    
    def _validate_tweet_data(self, tweet: TweetData) -> bool:
        """
        Validate collected tweet data
        
        Args:
            tweet: TweetData object to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not tweet.content or len(tweet.content.strip()) < 10:
            return False
            
        if not tweet.username:
            return False
            
        if not tweet.timestamp:
            return False
            
        # Check if tweet is too old (more than 24 hours)
        if datetime.now() - tweet.timestamp > timedelta(hours=24):
            return False
            
        return True
    
    def get_stats(self) -> Dict[str, Any]:
        """Get current collection statistics"""
        current_time = datetime.now()
        uptime = current_time - self.stats["start_time"]
        
        return {
            **self.stats,
            "uptime_seconds": uptime.total_seconds(),
            "tweets_per_hour": self.stats["tweets_collected"] / (uptime.total_seconds() / 3600) if uptime.total_seconds() > 0 else 0,
            "error_rate": self.stats["errors"] / max(self.stats["tweets_collected"], 1)
        }
    
    async def cleanup(self):
        """Cleanup resources"""
        self.logger.info(f"Cleaning up {self.name} collector")
        # Override in subclasses if needed
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        asyncio.create_task(self.cleanup()) 