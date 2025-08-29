"""
Parquet storage implementation for tweet data

Provides efficient storage and retrieval of tweet data using Parquet format.
Implements compression, partitioning, and data management features.
"""

import logging
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import json

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from pyarrow import fs

from config import storage_config, BASE_DIR, DATA_DIR

logger = logging.getLogger(__name__)

class ParquetStorage:
    """
    Efficient Parquet storage for tweet data
    
    Features:
    - Parquet format with compression
    - Time-based partitioning
    - Data retention management
    - Backup and recovery
    - Memory-efficient operations
    """
    
    def __init__(self, base_path: Optional[str] = None):
        self.logger = logging.getLogger(f"{__name__}.ParquetStorage")
        
        # Storage paths
        self.base_path = Path(base_path) if base_path else DATA_DIR
        self.tweets_path = self.base_path / "tweets"
        self.backup_path = self.base_path / "backups"
        self.metadata_path = self.base_path / "metadata"
        
        # Create directories
        self._create_directories()
        
        # Storage statistics
        self.stats = {
            "files_created": 0,
            "files_read": 0,
            "total_rows_stored": 0,
            "total_rows_retrieved": 0,
            "storage_size_bytes": 0,
            "last_backup": None
        }
        
        self.logger.info(f"ParquetStorage initialized at {self.base_path}")
    
    def _create_directories(self):
        """Create necessary storage directories"""
        try:
            self.tweets_path.mkdir(parents=True, exist_ok=True)
            self.backup_path.mkdir(parents=True, exist_ok=True)
            self.metadata_path.mkdir(parents=True, exist_ok=True)
            
            self.logger.debug("Storage directories created successfully")
            
        except Exception as e:
            self.logger.error(f"Error creating storage directories: {e}")
            raise
    
    def store_tweets(self, tweets: List[Dict[str, Any]], partition_by_date: bool = True) -> str:
        """
        Store tweets in Parquet format
        
        Args:
            tweets: List of tweet dictionaries
            partition_by_date: Whether to partition by date
            
        Returns:
            Path to the stored file
        """
        if not tweets:
            raise ValueError("No tweets provided for storage")
        
        try:
            # Convert to DataFrame
            df = pd.DataFrame(tweets)
            
            # Ensure timestamp column exists and is datetime
            if 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            # Add storage metadata
            df['stored_at'] = datetime.now()
            df['storage_version'] = '1.0'
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"tweets_{timestamp}.parquet"
            
            if partition_by_date:
                # Partition by date
                file_path = self._store_partitioned(df, timestamp)
            else:
                # Store as single file
                file_path = self._store_single_file(df, filename)
            
            # Update statistics
            self.stats["files_created"] += 1
            self.stats["total_rows_stored"] += len(tweets)
            
            # Save metadata
            self._save_metadata(file_path, len(tweets), df.columns.tolist())
            
            self.logger.info(f"Stored {len(tweets)} tweets in {file_path}")
            return str(file_path)
            
        except Exception as e:
            self.logger.error(f"Error storing tweets: {e}")
            raise
    
    def _store_partitioned(self, df: pd.DataFrame, timestamp: str) -> Path:
        """Store data partitioned by date"""
        try:
            # Extract date components
            df['year'] = df['timestamp'].dt.year
            df['month'] = df['timestamp'].dt.month
            df['day'] = df['timestamp'].dt.day
            
            # Create partition path
            partition_path = self.tweets_path / str(df['year'].iloc[0]) / f"{df['month'].iloc[0]:02d}"
            partition_path.mkdir(parents=True, exist_ok=True)
            
            # Generate filename
            filename = f"tweets_{timestamp}.parquet"
            file_path = partition_path / filename
            
            # Store with compression
            df.to_parquet(
                file_path,
                compression=storage_config.COMPRESSION,
                index=False,
                engine='pyarrow'
            )
            
            return file_path
            
        except Exception as e:
            self.logger.error(f"Error storing partitioned data: {e}")
            raise
    
    def _store_single_file(self, df: pd.DataFrame, filename: str) -> Path:
        """Store data as a single file"""
        try:
            file_path = self.tweets_path / filename
            
            # Store with compression
            df.to_parquet(
                file_path,
                compression=storage_config.COMPRESSION,
                index=False,
                engine='pyarrow'
            )
            
            return file_path
            
        except Exception as e:
            self.logger.error(f"Error storing single file: {e}")
            raise
    
    def retrieve_tweets(self, 
                       start_date: Optional[datetime] = None,
                       end_date: Optional[datetime] = None,
                       hashtags: Optional[List[str]] = None,
                       limit: Optional[int] = None) -> pd.DataFrame:
        """
        Retrieve tweets based on criteria
        
        Args:
            start_date: Start date for filtering
            end_date: End date for filtering
            hashtags: Filter by hashtags
            limit: Maximum number of tweets to retrieve
            
        Returns:
            DataFrame with retrieved tweets
        """
        try:
            # Find relevant files
            files = self._find_relevant_files(start_date, end_date)
            
            if not files:
                self.logger.warning("No files found for the specified criteria")
                return pd.DataFrame()
            
            # Read and combine data
            dfs = []
            total_rows = 0
            
            for file_path in files:
                try:
                    df = pd.read_parquet(file_path)
                    dfs.append(df)
                    total_rows += len(df)
                    
                    # Check if we've reached the limit
                    if limit and total_rows >= limit:
                        break
                        
                except Exception as e:
                    self.logger.warning(f"Error reading file {file_path}: {e}")
                    continue
            
            if not dfs:
                return pd.DataFrame()
            
            # Combine all DataFrames
            combined_df = pd.concat(dfs, ignore_index=True)
            
            # Apply filters
            combined_df = self._apply_filters(combined_df, start_date, end_date, hashtags, limit)
            
            # Update statistics
            self.stats["files_read"] += len(files)
            self.stats["total_rows_retrieved"] += len(combined_df)
            
            self.logger.info(f"Retrieved {len(combined_df)} tweets from {len(files)} files")
            return combined_df
            
        except Exception as e:
            self.logger.error(f"Error retrieving tweets: {e}")
            raise
    
    def _find_relevant_files(self, start_date: Optional[datetime], end_date: Optional[datetime]) -> List[Path]:
        """Find files relevant to the date range"""
        try:
            files = []
            
            # Walk through the tweets directory
            for root, dirs, filenames in os.walk(self.tweets_path):
                for filename in filenames:
                    if filename.endswith('.parquet'):
                        file_path = Path(root) / filename
                        
                        # Check if file is in date range
                        if self._is_file_in_range(file_path, start_date, end_date):
                            files.append(file_path)
            
            # Sort by modification time (newest first)
            files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            return files
            
        except Exception as e:
            self.logger.error(f"Error finding relevant files: {e}")
            return []
    
    def _is_file_in_range(self, file_path: Path, start_date: Optional[datetime], end_date: Optional[datetime]) -> bool:
        """Check if a file falls within the specified date range"""
        try:
            if not start_date and not end_date:
                return True
            
            # Extract date from filename or use file modification time
            filename = file_path.name
            if 'tweets_' in filename:
                # Try to extract date from filename
                try:
                    date_str = filename.split('_')[1].split('.')[0]
                    file_date = datetime.strptime(date_str, "%Y%m%d_%H%M%S")
                except:
                    # Fallback to file modification time
                    file_date = datetime.fromtimestamp(file_path.stat().st_mtime)
            else:
                # Use file modification time
                file_date = datetime.fromtimestamp(file_path.stat().st_mtime)
            
            # Check range
            if start_date and file_date < start_date:
                return False
            if end_date and file_date > end_date:
                return False
            
            return True
            
        except Exception as e:
            self.logger.debug(f"Error checking file date range: {e}")
            return True  # Include file if we can't determine date
    
    def _apply_filters(self, df: pd.DataFrame, 
                      start_date: Optional[datetime],
                      end_date: Optional[datetime],
                      hashtags: Optional[List[str]],
                      limit: Optional[int]) -> pd.DataFrame:
        """Apply filters to the DataFrame"""
        try:
            # Date filters
            if start_date:
                df = df[df['timestamp'] >= start_date]
            if end_date:
                df = df[df['timestamp'] <= end_date]
            
            # Hashtag filters
            if hashtags:
                hashtag_mask = df['hashtags'].apply(
                    lambda x: any(tag.lower() in [h.lower() for h in hashtags] for tag in x)
                    if isinstance(x, list) else False
                )
                df = df[hashtag_mask]
            
            # Limit
            if limit:
                df = df.head(limit)
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error applying filters: {e}")
            return df
    
    def _save_metadata(self, file_path: Path, row_count: int, columns: List[str]):
        """Save metadata about the stored file"""
        try:
            metadata = {
                "file_path": str(file_path),
                "row_count": row_count,
                "columns": columns,
                "stored_at": datetime.now().isoformat(),
                "compression": storage_config.COMPRESSION,
                "format": "parquet"
            }
            
            metadata_file = self.metadata_path / f"{file_path.stem}_metadata.json"
            
            with open(metadata_file, 'w') as f:
                json.dump(metadata, f, indent=2, default=str)
                
        except Exception as e:
            self.logger.debug(f"Error saving metadata: {e}")
    
    def get_storage_info(self) -> Dict[str, Any]:
        """Get information about stored data"""
        try:
            info = {
                "base_path": str(self.base_path),
                "total_files": 0,
                "total_size_bytes": 0,
                "oldest_file": None,
                "newest_file": None,
                "partitioning_enabled": True
            }
            
            # Walk through files
            for root, dirs, filenames in os.walk(self.tweets_path):
                for filename in filenames:
                    if filename.endswith('.parquet'):
                        file_path = Path(root) / filename
                        info["total_files"] += 1
                        info["total_size_bytes"] += file_path.stat().st_size
                        
                        # Track file dates
                        file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                        if not info["oldest_file"] or file_time < info["oldest_file"]:
                            info["oldest_file"] = file_time
                        if not info["newest_file"] or file_time > info["newest_file"]:
                            info["newest_file"] = file_time
            
            # Update stats
            self.stats["storage_size_bytes"] = info["total_size_bytes"]
            
            return info
            
        except Exception as e:
            self.logger.error(f"Error getting storage info: {e}")
            return {}
    
    def cleanup_old_data(self, days_to_keep: Optional[int] = None) -> int:
        """
        Clean up old data files
        
        Args:
            days_to_keep: Number of days to keep (uses config if None)
            
        Returns:
            Number of files removed
        """
        if days_to_keep is None:
            days_to_keep = storage_config.MAX_DAYS_RETENTION
        
        try:
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            removed_count = 0
            
            for root, dirs, filenames in os.walk(self.tweets_path):
                for filename in filenames:
                    if filename.endswith('.parquet'):
                        file_path = Path(root) / filename
                        file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                        
                        if file_time < cutoff_date:
                            try:
                                file_path.unlink()
                                removed_count += 1
                                self.logger.info(f"Removed old file: {file_path}")
                            except Exception as e:
                                self.logger.warning(f"Error removing file {file_path}: {e}")
            
            self.logger.info(f"Cleanup completed: removed {removed_count} old files")
            return removed_count
            
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
            return 0
    
    def backup_data(self) -> Optional[str]:
        """Create a backup of the data"""
        try:
            if not storage_config.BACKUP_ENABLED:
                return None
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"backup_{timestamp}"
            backup_path = self.backup_path / backup_name
            
            # Create backup
            backup_path.mkdir(parents=True, exist_ok=True)
            
            # Copy data files
            import shutil
            shutil.copytree(self.tweets_path, backup_path / "tweets", dirs_exist_ok=True)
            shutil.copytree(self.metadata_path, backup_path / "metadata", dirs_exist_ok=True)
            
            # Update backup info
            self.stats["last_backup"] = datetime.now()
            
            self.logger.info(f"Backup created at {backup_path}")
            return str(backup_path)
            
        except Exception as e:
            self.logger.error(f"Error creating backup: {e}")
            return None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        return {
            **self.stats,
            "storage_info": self.get_storage_info()
        }
    
    def cleanup(self):
        """Cleanup resources"""
        self.logger.info("ParquetStorage cleanup completed") 