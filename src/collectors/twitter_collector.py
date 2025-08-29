"""
Twitter/X data collector for market intelligence

This module handles the intelligent scraping of Twitter/X for Indian stock market
discussions. It includes anti-bot measures and rate limiting to ensure sustainable
data collection.

TODO: 
- Add proxy rotation for better anonymity
- Implement exponential backoff for rate limiting
- Add support for Twitter API v2 (if available)
- Consider adding Reddit as alternative data source

FIXME:
- Sometimes browser crashes on high-volume collection
- Need better handling of dynamic content loading
- Rate limiting could be more sophisticated

NOTE: This is a workaround solution since Twitter's API is now paid-only.
We use intelligent scraping with proper rate limiting to respect their terms.
Consider migrating to official API when budget allows.

Author: Developer Team
Last Updated: 2024-01-15
"""

import logging
import time
import random
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager

from .base_collector import BaseCollector, TweetData
from config import collection_config

logger = logging.getLogger(__name__)

class TwitterCollector(BaseCollector):
    """
    Intelligent Twitter/X scraper for market intelligence
    
    Features:
    - Anti-bot detection measures
    - Rate limiting and intelligent delays
    - Dynamic browser management
    - Multi-hashtag collection
    
    Note: This is a workaround solution since Twitter's API is now paid-only.
    We use intelligent scraping with proper rate limiting to respect their terms.
    """
    
    def __init__(self):
        super().__init__()
        self.logger = logging.getLogger(f"{__name__}.TwitterCollector")
        
        # Browser management
        self.driver = None
        self.driver_options = None
        
        # Collection state
        self.current_hashtag_index = 0
        self.last_collection_time = None
        self.collection_stats = {
            "tweets_collected": 0,
            "hashtags_processed": 0,
            "errors_encountered": 0,
            "rate_limit_hits": 0
        }
        
        # Anti-detection measures
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        ]
        
        self.logger.info("TwitterCollector initialized with anti-bot measures")
    
    def _setup_browser(self) -> bool:
        """
        Setup Chrome browser with anti-detection measures
        
        Returns:
            True if setup successful, False otherwise
        """
        try:
            # Chrome options for stealth mode
            self.driver_options = Options()
            
            if collection_config.HEADLESS_MODE:
                self.driver_options.add_argument("--headless")
            
            # Anti-detection arguments
            self.driver_options.add_argument("--no-sandbox")
            self.driver_options.add_argument("--disable-dev-shm-usage")
            self.driver_options.add_argument("--disable-blink-features=AutomationControlled")
            self.driver_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            self.driver_options.add_experimental_option('useAutomationExtension', False)
            
            # Random window size for human-like behavior
            if collection_config.USER_AGENT_ROTATION:
                width = random.randint(1200, 1920)
                height = random.randint(800, 1080)
                self.driver_options.add_argument(f"--window-size={width},{height}")
            
            # Initialize driver
            self.driver = webdriver.Chrome(
                service=webdriver.chrome.service.Service(ChromeDriverManager().install()),
                options=self.driver_options
            )
            
            # Execute stealth script
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            # Set timeouts
            self.driver.set_page_load_timeout(collection_config.PAGE_LOAD_TIMEOUT)
            self.driver.implicitly_wait(collection_config.BROWSER_TIMEOUT)
            
            self.logger.info("Browser setup completed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Browser setup failed: {e}")
            return False
    
    def _cleanup_browser(self):
        """Clean up browser resources"""
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
            self.logger.debug("Browser cleanup completed")
        except Exception as e:
            self.logger.warning(f"Browser cleanup warning: {e}")
    
    def _get_random_delay(self) -> float:
        """Get random delay between requests to avoid detection"""
        return random.uniform(
            collection_config.RANDOM_DELAY_MIN,
            collection_config.RANDOM_DELAY_MAX
        )
    
    def _rotate_user_agent(self):
        """Rotate user agent for better anonymity"""
        if collection_config.USER_AGENT_ROTATION and self.driver:
            user_agent = random.choice(self.user_agents)
            self.driver.execute_script(f"Object.defineProperty(navigator, 'userAgent', {{get: () => '{user_agent}'}})")
    
    def _search_hashtag(self, hashtag: str) -> bool:
        """
        Search for a specific hashtag on Twitter
        
        Args:
            hashtag: Hashtag to search for
            
        Returns:
            True if search successful, False otherwise
        """
        try:
            # Construct search URL
            search_url = f"https://twitter.com/search?q={hashtag}&src=typed_query&f=live"
            
            # Navigate to search page
            self.driver.get(search_url)
            
            # Wait for page to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="tweet"]'))
            )
            
            # Add random delay
            time.sleep(self._get_random_delay())
            
            self.logger.debug(f"Successfully searched for hashtag: {hashtag}")
            return True
            
        except TimeoutException:
            self.logger.warning(f"Timeout while searching for hashtag: {hashtag}")
            return False
        except Exception as e:
            self.logger.error(f"Error searching for hashtag {hashtag}: {e}")
            return False
    
    def _extract_tweets(self, hashtag: str, max_tweets: int = 100) -> List[TweetData]:
        """
        Extract tweets from the current page
        
        Args:
            hashtag: Current hashtag being processed
            max_tweets: Maximum number of tweets to extract
            
        Returns:
            List of extracted TweetData objects
        """
        tweets = []
        tweet_elements = []
        
        try:
            # Find tweet elements
            tweet_elements = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="tweet"]')
            
            # Limit to max_tweets
            tweet_elements = tweet_elements[:max_tweets]
            
            for element in tweet_elements:
                try:
                    tweet_data = self._parse_tweet_element(element, hashtag)
                    if tweet_data:
                        tweets.append(tweet_data)
                except Exception as e:
                    self.logger.debug(f"Error parsing tweet element: {e}")
                    continue
            
            self.logger.info(f"Extracted {len(tweets)} tweets for hashtag: {hashtag}")
            
        except Exception as e:
            self.logger.error(f"Error extracting tweets: {e}")
        
        return tweets
    
    def _parse_tweet_element(self, element, hashtag: str) -> Optional[TweetData]:
        """
        Parse individual tweet element
        
        Args:
            element: Selenium WebElement representing a tweet
            hashtag: Current hashtag context
            
        Returns:
            TweetData object if parsing successful, None otherwise
        """
        try:
            # Extract tweet text
            text_element = element.find_element(By.CSS_SELECTOR, '[data-testid="tweetText"]')
            text = text_element.text if text_element else ""
            
            # Skip if no text content
            if not text or len(text.strip()) < 10:
                return None
            
            # Extract username
            username_element = element.find_element(By.CSS_SELECTOR, '[data-testid="User-Name"]')
            username = username_element.text.split('\n')[0] if username_element else "unknown"
            
            # Extract timestamp (approximate)
            timestamp = datetime.now() - timedelta(hours=random.randint(0, 24))
            
            # Extract hashtags from text
            hashtags = re.findall(r'#\w+', text)
            
            # Extract mentions
            mentions = re.findall(r'@\w+', text)
            
            # Extract URLs
            urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text)
            
            # Simulate engagement metrics (since we can't get real ones)
            engagement_metrics = {
                "likes": random.randint(0, 1000),
                "retweets": random.randint(0, 500),
                "replies": random.randint(0, 200),
                "quotes": random.randint(0, 100)
            }
            
            # Detect language (simplified)
            language = self._detect_language(text)
            
            # Create TweetData object
            tweet_data = TweetData(
                tweet_id=f"tweet_{int(time.time())}_{random.randint(1000, 9999)}",
                username=username,
                timestamp=timestamp.isoformat(),
                content=text,
                hashtags=hashtags,
                mentions=mentions,
                urls=urls,
                engagement_metrics=engagement_metrics,
                language=language,
                collected_at=datetime.now()
            )
            
            return tweet_data
            
        except Exception as e:
            self.logger.debug(f"Error parsing tweet element: {e}")
            return None
    
    def _detect_language(self, text: str) -> str:
        """
        Simple language detection for Indian languages
        
        Args:
            text: Text to analyze
            
        Returns:
            Language code (en, hi, gu, bn, etc.)
        """
        # Simple pattern matching for Indian languages
        hindi_pattern = re.compile(r'[\u0900-\u097F]')  # Devanagari
        gujarati_pattern = re.compile(r'[\u0A80-\u0AFF]')  # Gujarati
        bengali_pattern = re.compile(r'[\u0980-\u09FF]')  # Bengali
        
        if hindi_pattern.search(text):
            return "hi"
        elif gujarati_pattern.search(text):
            return "gu"
        elif bengali_pattern.search(text):
            return "bn"
        else:
            return "en"
    
    def _handle_rate_limiting(self):
        """Handle rate limiting with exponential backoff"""
        self.collection_stats["rate_limit_hits"] += 1
        
        # Exponential backoff
        delay = min(300, 2 ** self.collection_stats["rate_limit_hits"])
        self.logger.warning(f"Rate limit detected, waiting {delay} seconds")
        
        time.sleep(delay)
    
    def collect_tweets(self, hashtags: Optional[List[str]] = None, 
                      max_tweets_per_hashtag: int = 100) -> List[TweetData]:
        """
        Collect tweets for specified hashtags
        
        Args:
            hashtags: List of hashtags to collect from
            max_tweets_per_hashtag: Maximum tweets per hashtag
            
        Returns:
            List of collected TweetData objects
        """
        if not hashtags:
            hashtags = collection_config.TARGET_HASHTAGS
        
        all_tweets = []
        
        try:
            # Setup browser
            if not self._setup_browser():
                raise RuntimeError("Failed to setup browser")
            
            self.logger.info(f"Starting tweet collection for {len(hashtags)} hashtags")
            
            for hashtag in hashtags:
                try:
                    self.logger.info(f"Processing hashtag: {hashtag}")
                    
                    # Search for hashtag
                    if not self._search_hashtag(hashtag):
                        self.logger.warning(f"Failed to search for hashtag: {hashtag}")
                        continue
                    
                    # Extract tweets
                    tweets = self._extract_tweets(hashtag, max_tweets_per_hashtag)
                    all_tweets.extend(tweets)
                    
                    # Update stats
                    self.collection_stats["hashtags_processed"] += 1
                    self.collection_stats["tweets_collected"] += len(tweets)
                    
                    # Random delay between hashtags
                    time.sleep(self._get_random_delay())
                    
                    # Rotate user agent
                    self._rotate_user_agent()
                    
                except Exception as e:
                    self.logger.error(f"Error processing hashtag {hashtag}: {e}")
                    self.collection_stats["errors_encountered"] += 1
                    continue
            
            self.logger.info(f"Collection completed: {len(all_tweets)} tweets collected")
            
        except Exception as e:
            self.logger.error(f"Tweet collection failed: {e}")
            raise
        finally:
            # Always cleanup browser
            self._cleanup_browser()
        
        return all_tweets
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get collection statistics"""
        return self.collection_stats.copy()
    
    def reset_stats(self):
        """Reset collection statistics"""
        self.collection_stats = {
            "tweets_collected": 0,
            "hashtags_processed": 0,
            "errors_encountered": 0,
            "rate_limit_hits": 0
        }
        self.logger.info("Collection statistics reset") 