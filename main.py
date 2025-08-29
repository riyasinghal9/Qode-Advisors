#!/usr/bin/env python3
"""
Market Intelligence System - Main Application

Qode Advisors LLP Technical Assignment
Main entry point for the data collection and analysis system.
"""

import asyncio
import logging
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional

import click
import colorlog
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from config import (
    collection_config, 
    logging_config, 
    performance_config,
    BASE_DIR, 
    LOGS_DIR
)
from src.collectors import TwitterCollector
from src.processors import DataProcessor
from src.storage import DataStorage
from src.utils.logging_setup import setup_logging

# Initialize rich console
console = Console()

class MarketIntelligenceSystem:
    """
    Main system orchestrator for market intelligence data collection and analysis
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.collector = None
        self.processor = None
        self.storage = None
        
        # System state
        self.is_running = False
        self.start_time = None
        
        # Statistics
        self.stats = {
            "tweets_collected": 0,
            "tweets_processed": 0,
            "tweets_stored": 0,
            "errors": 0,
            "start_time": None
        }
        
        self.logger.info("Market Intelligence System initialized")
    
    async def initialize(self):
        """Initialize all system components"""
        try:
            self.logger.info("Initializing system components...")
            
            # Initialize collector
            self.collector = TwitterCollector()
            
            # Initialize processor
            self.processor = DataProcessor()
            
            # Initialize storage
            self.storage = DataStorage()
            
            # Start async writer
            asyncio.create_task(self.storage.start_async_writer())
            
            self.logger.info("System components initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Error initializing system: {e}")
            raise
    
    async def collect_data(self, hashtags: Optional[List[str]] = None, max_tweets: Optional[int] = None):
        """
        Collect market intelligence data
        
        Args:
            hashtags: List of hashtags to collect (uses config if None)
            max_tweets: Maximum tweets to collect (uses config if None)
        """
        if not hashtags:
            hashtags = collection_config.TARGET_HASHTAGS
        
        if not max_tweets:
            max_tweets = collection_config.MIN_TWEETS_TARGET
        
        try:
            self.logger.info(f"Starting data collection for {len(hashtags)} hashtags")
            self.logger.info(f"Target: {max_tweets} tweets")
            
            # Collect tweets
            collected_tweets = []
            async for tweet in self.collector.collect_data(hashtags, max_tweets):
                collected_tweets.append(tweet)
                self.stats["tweets_collected"] += 1
                
                # Log progress
                if self.stats["tweets_collected"] % 100 == 0:
                    self.logger.info(f"Collected {self.stats['tweets_collected']} tweets...")
            
            self.logger.info(f"Data collection completed: {len(collected_tweets)} tweets")
            return collected_tweets
            
        except Exception as e:
            self.logger.error(f"Error during data collection: {e}")
            self.stats["errors"] += 1
            raise
    
    async def process_data(self, tweets: List[Dict[str, Any]]):
        """
        Process collected tweet data
        
        Args:
            tweets: List of raw tweet dictionaries
        """
        if not tweets:
            self.logger.warning("No tweets to process")
            return []
        
        try:
            self.logger.info(f"Starting data processing for {len(tweets)} tweets")
            
            # Process tweets
            processed_tweets = await self.processor.process_tweets(tweets)
            
            self.stats["tweets_processed"] += len(processed_tweets)
            self.logger.info(f"Data processing completed: {len(processed_tweets)} tweets")
            
            return processed_tweets
            
        except Exception as e:
            self.logger.error(f"Error during data processing: {e}")
            self.stats["errors"] += 1
            raise
    
    async def store_data(self, tweets: List[Dict[str, Any]]):
        """
        Store processed tweet data
        
        Args:
            tweets: List of processed tweet dictionaries
        """
        if not tweets:
            self.logger.warning("No tweets to store")
            return None
        
        try:
            self.logger.info(f"Starting data storage for {len(tweets)} tweets")
            
            # Store tweets
            file_path = await self.storage.store_tweets(tweets)
            
            self.stats["tweets_stored"] += len(tweets)
            self.logger.info(f"Data storage completed: {file_path}")
            
            return file_path
            
        except Exception as e:
            self.logger.error(f"Error during data storage: {e}")
            self.stats["errors"] += 1
            raise
    
    async def run_collection_cycle(self, hashtags: Optional[List[str]] = None, max_tweets: Optional[int] = None):
        """
        Run a complete collection cycle
        
        Args:
            hashtags: List of hashtags to collect
            max_tweets: Maximum tweets to collect
        """
        try:
            self.logger.info("Starting collection cycle")
            
            # Step 1: Collect data
            raw_tweets = await self.collect_data(hashtags, max_tweets)
            
            if not raw_tweets:
                self.logger.warning("No tweets collected, skipping processing")
                return
            
            # Step 2: Process data
            processed_tweets = await self.process_data(raw_tweets)
            
            if not processed_tweets:
                self.logger.warning("No tweets processed, skipping storage")
                return
            
            # Step 3: Store data
            await self.storage.store_tweets(processed_tweets)
            
            self.logger.info("Collection cycle completed successfully")
            
        except Exception as e:
            self.logger.error(f"Error in collection cycle: {e}")
            self.stats["errors"] += 1
    
    async def run_continuous_collection(self, hashtags: Optional[List[str]] = None, max_tweets_per_cycle: Optional[int] = None):
        """
        Run continuous data collection
        
        Args:
            hashtags: List of hashtags to collect
            max_tweets_per_cycle: Maximum tweets per collection cycle
        """
        try:
            self.is_running = True
            self.start_time = datetime.now()
            self.stats["start_time"] = self.start_time
            
            self.logger.info("Starting continuous data collection")
            self.logger.info(f"Collection interval: {collection_config.COLLECTION_INTERVAL} seconds")
            
            cycle_count = 0
            
            while self.is_running:
                cycle_count += 1
                cycle_start = datetime.now()
                
                self.logger.info(f"Starting collection cycle {cycle_count}")
                
                try:
                    await self.run_collection_cycle(hashtags, max_tweets_per_cycle)
                    
                    # Calculate cycle time
                    cycle_time = (datetime.now() - cycle_start).total_seconds()
                    self.logger.info(f"Cycle {cycle_count} completed in {cycle_time:.2f} seconds")
                    
                except Exception as e:
                    self.logger.error(f"Error in cycle {cycle_count}: {e}")
                    self.stats["errors"] += 1
                
                # Wait for next cycle
                if self.is_running:
                    self.logger.info(f"Waiting {collection_config.COLLECTION_INTERVAL} seconds for next cycle...")
                    await asyncio.sleep(collection_config.COLLECTION_INTERVAL)
            
        except KeyboardInterrupt:
            self.logger.info("Continuous collection interrupted by user")
        except Exception as e:
            self.logger.error(f"Error in continuous collection: {e}")
            raise
        finally:
            self.is_running = False
            await self.cleanup()
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get current system statistics"""
        current_time = datetime.now()
        
        stats = {
            **self.stats,
            "is_running": self.is_running,
            "uptime_seconds": (current_time - self.start_time).total_seconds() if self.start_time else 0
        }
        
        # Add component stats
        if self.collector:
            stats["collector_stats"] = self.collector.get_stats()
        
        if self.processor:
            stats["processor_stats"] = self.processor.get_processing_stats()
        
        if self.storage:
            stats["storage_stats"] = self.storage.get_stats()
        
        return stats
    
    def display_stats(self):
        """Display system statistics in a formatted table"""
        stats = self.get_system_stats()
        
        # Create table
        table = Table(title="Market Intelligence System Statistics")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        
        # Add basic stats
        table.add_row("System Status", "Running" if stats["is_running"] else "Stopped")
        table.add_row("Tweets Collected", str(stats["tweets_collected"]))
        table.add_row("Tweets Processed", str(stats["tweets_processed"]))
        table.add_row("Tweets Stored", str(stats["tweets_stored"]))
        table.add_row("Errors", str(stats["errors"]))
        
        if stats["uptime_seconds"] > 0:
            uptime_hours = stats["uptime_seconds"] / 3600
            table.add_row("Uptime", f"{uptime_hours:.2f} hours")
        
        # Display table
        console.print(table)
    
    async def cleanup(self):
        """Cleanup system resources"""
        try:
            self.logger.info("Cleaning up system resources...")
            
            # Stop collection
            self.is_running = False
            
            # Cleanup components
            if self.collector:
                await self.collector.cleanup()
            
            if self.processor:
                self.processor.cleanup()
            
            if self.storage:
                await self.storage.cleanup()
            
            self.logger.info("System cleanup completed")
            
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.cleanup()

@click.group()
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
@click.option('--log-file', help='Log file path')
def cli(verbose, log_file):
    """Market Intelligence System - Qode Advisors LLP Technical Assignment"""
    # Setup logging
    log_level = logging.DEBUG if verbose else logging.INFO
    setup_logging(log_level, log_file)

@cli.command()
@click.option('--hashtags', '-h', multiple=True, help='Hashtags to collect')
@click.option('--max-tweets', '-m', type=int, help='Maximum tweets to collect')
@click.option('--continuous', '-c', is_flag=True, help='Run continuous collection')
def collect(hashtags, max_tweets, continuous):
    """Collect market intelligence data from Twitter/X"""
    async def run_collection():
        async with MarketIntelligenceSystem() as system:
            if continuous:
                await system.run_continuous_collection(hashtags, max_tweets)
            else:
                await system.run_collection_cycle(hashtags, max_tweets)
                system.display_stats()
    
    try:
        asyncio.run(run_collection())
    except KeyboardInterrupt:
        console.print("\n[yellow]Collection interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        sys.exit(1)

@cli.command()
@click.option('--start-date', help='Start date (YYYY-MM-DD)')
@click.option('--end-date', help='End date (YYYY-MM-DD)')
@click.option('--hashtags', '-h', multiple=True, help='Filter by hashtags')
@click.option('--limit', '-l', type=int, help='Maximum tweets to retrieve')
def analyze(start_date, end_date, hashtags, limit):
    """Analyze stored market intelligence data"""
    async def run_analysis():
        async with MarketIntelligenceSystem() as system:
            # Parse dates
            start_dt = None
            end_dt = None
            
            if start_date:
                start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            if end_date:
                end_dt = datetime.strptime(end_date, "%Y-%m-%d")
            
            # Retrieve data
            df = await system.storage.retrieve_tweets(
                start_date=start_dt,
                end_date=end_dt,
                hashtags=hashtags,
                limit=limit
            )
            
            if df.empty:
                console.print("[yellow]No data found for the specified criteria[/yellow]")
                return
            
            # Display basic statistics
            console.print(f"\n[green]Retrieved {len(df)} tweets[/green]")
            console.print(f"Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
            
            # Display hashtag distribution
            if 'hashtags' in df.columns:
                hashtag_counts = {}
                for hashtags_list in df['hashtags']:
                    if isinstance(hashtags_list, list):
                        for tag in hashtags_list:
                            hashtag_counts[tag] = hashtag_counts.get(tag, 0) + 1
                
                if hashtag_counts:
                    console.print("\n[cyan]Top Hashtags:[/cyan]")
                    sorted_tags = sorted(hashtag_counts.items(), key=lambda x: x[1], reverse=True)[:10]
                    for tag, count in sorted_tags:
                        console.print(f"  #{tag}: {count}")
    
    try:
        asyncio.run(run_analysis())
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        sys.exit(1)

@cli.command()
def status():
    """Show system status and statistics"""
    async def show_status():
        async with MarketIntelligenceSystem() as system:
            system.display_stats()
    
    try:
        asyncio.run(show_status())
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        sys.exit(1)

@cli.command()
@click.option('--days', '-d', type=int, help='Days of data to keep')
def cleanup(days):
    """Clean up old data files"""
    async def run_cleanup():
        async with MarketIntelligenceSystem() as system:
            removed_count = await system.storage.cleanup_old_data(days)
            console.print(f"[green]Cleanup completed: removed {removed_count} old files[/green]")
    
    try:
        asyncio.run(run_cleanup())
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        sys.exit(1)

@cli.command()
def backup():
    """Create a backup of the data"""
    async def run_backup():
        async with MarketIntelligenceSystem() as system:
            backup_path = await system.storage.backup_data()
            if backup_path:
                console.print(f"[green]Backup created at: {backup_path}[/green]")
            else:
                console.print("[yellow]Backup creation failed[/yellow]")
    
    try:
        asyncio.run(run_backup())
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        sys.exit(1)

if __name__ == "__main__":
    cli() 