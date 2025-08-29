"""
Data storage interface and coordination

Provides a unified interface for different storage backends and coordinates
data operations across the system.
"""

import logging
import asyncio
from typing import List, Dict, Any, Optional, Union
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

from .parquet_storage import ParquetStorage
from config import storage_config, performance_config

logger = logging.getLogger(__name__)

class DataStorage:
    """
    Unified data storage interface
    
    Features:
    - Multiple storage backends
    - Data coordination and management
    - Backup and recovery
    - Performance optimization
    - Data lifecycle management
    """
    
    def __init__(self, storage_type: str = "parquet"):
        self.logger = logging.getLogger(f"{__name__}.DataStorage")
        
        # Storage backend
        self.storage_type = storage_type
        self.storage_backend = self._initialize_storage_backend()
        
        # Storage coordination
        self.write_queue = asyncio.Queue(maxsize=1000)
        self.read_cache = {}
        self.cache_ttl = performance_config.CACHE_TTL_SECONDS
        
        # Performance tracking
        self.stats = {
            "write_operations": 0,
            "read_operations": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "errors": 0,
            "start_time": datetime.now()
        }
        
        self.logger.info(f"DataStorage initialized with {storage_type} backend")
    
    def _initialize_storage_backend(self):
        """Initialize the appropriate storage backend"""
        try:
            if self.storage_type == "parquet":
                return ParquetStorage()
            else:
                raise ValueError(f"Unsupported storage type: {self.storage_type}")
        except Exception as e:
            self.logger.error(f"Error initializing storage backend: {e}")
            raise
    
    async def store_tweets(self, tweets: List[Dict[str, Any]], 
                          partition_by_date: bool = True,
                          async_write: bool = True) -> str:
        """
        Store tweets in the storage backend
        
        Args:
            tweets: List of tweet dictionaries
            partition_by_date: Whether to partition by date
            async_write: Whether to write asynchronously
            
        Returns:
            Path to the stored file
        """
        if not tweets:
            raise ValueError("No tweets provided for storage")
        
        try:
            if async_write:
                # Queue for async processing
                await self.write_queue.put({
                    "tweets": tweets,
                    "partition_by_date": partition_by_date,
                    "timestamp": datetime.now()
                })
                
                # Return a placeholder path
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                return f"queued_tweets_{timestamp}"
            else:
                # Direct write
                return await self._write_tweets(tweets, partition_by_date)
                
        except Exception as e:
            self.logger.error(f"Error storing tweets: {e}")
            self.stats["errors"] += 1
            raise
    
    async def _write_tweets(self, tweets: List[Dict[str, Any]], partition_by_date: bool) -> str:
        """Write tweets to storage backend"""
        try:
            # Convert TweetData objects to dictionaries if needed
            processed_tweets = []
            for tweet in tweets:
                if hasattr(tweet, '__dict__'):
                    # Convert dataclass to dict
                    tweet_dict = tweet.__dict__.copy()
                    # Handle datetime objects
                    for key, value in tweet_dict.items():
                        if isinstance(value, datetime):
                            tweet_dict[key] = value.isoformat()
                    processed_tweets.append(tweet_dict)
                else:
                    processed_tweets.append(tweet)
            
            # Store in backend
            file_path = self.storage_backend.store_tweets(processed_tweets, partition_by_date)
            
            # Update stats
            self.stats["write_operations"] += 1
            
            # Clear cache for this data
            self._clear_cache()
            
            return file_path
            
        except Exception as e:
            self.logger.error(f"Error writing tweets: {e}")
            raise
    
    async def retrieve_tweets(self, 
                            start_date: Optional[datetime] = None,
                            end_date: Optional[datetime] = None,
                            hashtags: Optional[List[str]] = None,
                            limit: Optional[int] = None,
                            use_cache: bool = True) -> pd.DataFrame:
        """
        Retrieve tweets from storage
        
        Args:
            start_date: Start date for filtering
            end_date: End date for filtering
            hashtags: Filter by hashtags
            limit: Maximum number of tweets to retrieve
            use_cache: Whether to use cache
            
        Returns:
            DataFrame with retrieved tweets
        """
        try:
            # Check cache first
            cache_key = self._generate_cache_key(start_date, end_date, hashtags, limit)
            
            if use_cache and cache_key in self.read_cache:
                cache_entry = self.read_cache[cache_key]
                if (datetime.now() - cache_entry["timestamp"]).total_seconds() < self.cache_ttl:
                    self.stats["cache_hits"] += 1
                    self.logger.debug("Cache hit for tweet retrieval")
                    return cache_entry["data"].copy()
            
            # Cache miss
            self.stats["cache_misses"] += 1
            
            # Retrieve from storage
            df = self.storage_backend.retrieve_tweets(
                start_date=start_date,
                end_date=end_date,
                hashtags=hashtags,
                limit=limit
            )
            
            # Cache the result
            if use_cache and not df.empty:
                self.read_cache[cache_key] = {
                    "data": df.copy(),
                    "timestamp": datetime.now()
                }
                
                # Limit cache size
                if len(self.read_cache) > 100:
                    self._cleanup_cache()
            
            # Update stats
            self.stats["read_operations"] += 1
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error retrieving tweets: {e}")
            self.stats["errors"] += 1
            raise
    
    def _generate_cache_key(self, start_date: Optional[datetime], 
                           end_date: Optional[datetime],
                           hashtags: Optional[List[str]],
                           limit: Optional[int]) -> str:
        """Generate a cache key for the query parameters"""
        try:
            key_parts = []
            
            if start_date:
                key_parts.append(f"start_{start_date.strftime('%Y%m%d_%H%M')}")
            if end_date:
                key_parts.append(f"end_{end_date.strftime('%Y%m%d_%H%M')}")
            if hashtags:
                key_parts.append(f"tags_{'_'.join(sorted(hashtags))}")
            if limit:
                key_parts.append(f"limit_{limit}")
            
            return "_".join(key_parts) if key_parts else "all"
            
        except Exception as e:
            self.logger.debug(f"Error generating cache key: {e}")
            return "default"
    
    def _clear_cache(self):
        """Clear the read cache"""
        self.read_cache.clear()
        self.logger.debug("Read cache cleared")
    
    def _cleanup_cache(self):
        """Clean up old cache entries"""
        try:
            current_time = datetime.now()
            expired_keys = []
            
            for key, entry in self.read_cache.items():
                if (current_time - entry["timestamp"]).total_seconds() > self.cache_ttl:
                    expired_keys.append(key)
            
            for key in expired_keys:
                del self.read_cache[key]
            
            if expired_keys:
                self.logger.debug(f"Cleaned up {len(expired_keys)} expired cache entries")
                
        except Exception as e:
            self.logger.debug(f"Error cleaning up cache: {e}")
    
    async def start_async_writer(self):
        """Start the async writer process"""
        try:
            self.logger.info("Starting async writer process")
            
            while True:
                try:
                    # Get item from queue
                    item = await asyncio.wait_for(self.write_queue.get(), timeout=1.0)
                    
                    # Process the write operation
                    await self._write_tweets(
                        item["tweets"], 
                        item["partition_by_date"]
                    )
                    
                    # Mark as done
                    self.write_queue.task_done()
                    
                except asyncio.TimeoutError:
                    # No items in queue, continue
                    continue
                except Exception as e:
                    self.logger.error(f"Error in async writer: {e}")
                    self.stats["errors"] += 1
                    
        except Exception as e:
            self.logger.error(f"Async writer process failed: {e}")
            raise
    
    async def wait_for_writes(self):
        """Wait for all queued writes to complete"""
        try:
            await self.write_queue.join()
            self.logger.info("All queued writes completed")
        except Exception as e:
            self.logger.error(f"Error waiting for writes: {e}")
    
    def get_storage_info(self) -> Dict[str, Any]:
        """Get information about the storage system"""
        try:
            backend_info = self.storage_backend.get_storage_info()
            
            return {
                "storage_type": self.storage_type,
                "backend_info": backend_info,
                "cache_info": {
                    "cache_size": len(self.read_cache),
                    "cache_ttl_seconds": self.cache_ttl
                },
                "queue_info": {
                    "write_queue_size": self.write_queue.qsize(),
                    "write_queue_maxsize": self.write_queue.maxsize
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error getting storage info: {e}")
            return {}
    
    def get_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        current_time = datetime.now()
        uptime = current_time - self.stats["start_time"]
        
        return {
            **self.stats,
            "uptime_seconds": uptime.total_seconds(),
            "operations_per_second": (self.stats["write_operations"] + self.stats["read_operations"]) / max(uptime.total_seconds(), 1),
            "cache_hit_rate": self.stats["cache_hits"] / max(self.stats["cache_hits"] + self.stats["cache_misses"], 1),
            "storage_info": self.get_storage_info()
        }
    
    async def backup_data(self) -> Optional[str]:
        """Create a backup of the data"""
        try:
            return self.storage_backend.backup_data()
        except Exception as e:
            self.logger.error(f"Error creating backup: {e}")
            return None
    
    async def cleanup_old_data(self, days_to_keep: Optional[int] = None) -> int:
        """Clean up old data files"""
        try:
            return self.storage_backend.cleanup_old_data(days_to_keep)
        except Exception as e:
            self.logger.error(f"Error cleaning up old data: {e}")
            return 0
    
    def reset_stats(self):
        """Reset storage statistics"""
        self.stats = {
            "write_operations": 0,
            "read_operations": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "errors": 0,
            "start_time": datetime.now()
        }
        self.logger.info("Storage statistics reset")
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            # Wait for writes to complete
            await self.wait_for_writes()
            
            # Clear cache
            self._clear_cache()
            
            # Cleanup backend
            if hasattr(self.storage_backend, 'cleanup'):
                self.storage_backend.cleanup()
            
            self.logger.info("DataStorage cleanup completed")
            
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        asyncio.create_task(self.cleanup()) 