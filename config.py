"""
Configuration settings for Market Intelligence System
Qode Advisors LLP Technical Assignment
"""

import os
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass

# Base paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
SRC_DIR = BASE_DIR / "src"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)
SRC_DIR.mkdir(exist_ok=True)

@dataclass
class CollectionConfig:
    """Configuration for data collection"""
    
    # Target hashtags for Indian market discussions
    TARGET_HASHTAGS: List[str] = None
    
    def __post_init__(self):
        if self.TARGET_HASHTAGS is None:
            self.TARGET_HASHTAGS = [
                "#nifty50",
                "#sensex", 
                "#intraday",
                "#banknifty",
                "#stockmarket",
                "#trading",
                "#investing",
                "#indianstocks"
            ]
    
    # Collection parameters
    MIN_TWEETS_TARGET: int = 2000  # Minimum tweets per 24 hours
    COLLECTION_INTERVAL: int = 300  # Seconds between collection cycles
    MAX_TWEETS_PER_HOUR: int = 500  # Rate limiting
    
    # Anti-bot measures
    RANDOM_DELAY_MIN: float = 2.0  # Minimum delay between requests
    RANDOM_DELAY_MAX: float = 8.0  # Maximum delay between requests
    USER_AGENT_ROTATION: bool = True
    PROXY_ROTATION: bool = False
    
    # Browser settings
    HEADLESS_MODE: bool = True
    BROWSER_TIMEOUT: int = 30
    PAGE_LOAD_TIMEOUT: int = 20

@dataclass
class ProcessingConfig:
    """Configuration for data processing"""
    
    # Text cleaning
    REMOVE_URLS: bool = True
    REMOVE_EMOJIS: bool = False
    REMOVE_SPECIAL_CHARS: bool = False
    NORMALIZE_UNICODE: bool = True
    
    # Language processing
    SUPPORTED_LANGUAGES: List[str] = None
    MIN_TEXT_LENGTH: int = 10
    MAX_TEXT_LENGTH: int = 1000
    
    # Deduplication
    DEDUPLICATION_ENABLED: bool = True
    SIMILARITY_THRESHOLD: float = 0.85
    
    def __post_init__(self):
        if self.SUPPORTED_LANGUAGES is None:
            self.SUPPORTED_LANGUAGES = ["en", "hi", "gu", "bn", "ta", "te", "ml", "kn"]

@dataclass
class StorageConfig:
    """Configuration for data storage"""
    
    # File formats
    STORAGE_FORMAT: str = "parquet"  # parquet, csv, json
    COMPRESSION: str = "snappy"  # snappy, gzip, brotli
    
    # Data retention
    MAX_DAYS_RETENTION: int = 30
    BACKUP_ENABLED: bool = True
    BACKUP_INTERVAL_HOURS: int = 24
    
    # Database settings (if using)
    USE_DATABASE: bool = False
    DATABASE_URL: str = "sqlite:///market_intelligence.db"

@dataclass
class AnalysisConfig:
    """Configuration for text analysis and signal generation"""
    
    # TF-IDF parameters
    TFIDF_MAX_FEATURES: int = 1000
    TFIDF_MIN_DF: float = 0.01
    TFIDF_MAX_DF: float = 0.95
    
    # Word embeddings
    USE_WORD_EMBEDDINGS: bool = True
    EMBEDDING_DIMENSION: int = 100
    MIN_WORD_FREQUENCY: int = 5
    
    # Signal generation
    SIGNAL_UPDATE_INTERVAL: int = 300  # seconds
    CONFIDENCE_THRESHOLD: float = 0.7
    SIGNAL_AGGREGATION_WINDOW: int = 3600  # 1 hour

@dataclass
class LoggingConfig:
    """Configuration for logging"""
    
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE: str = str(LOGS_DIR / "market_intelligence.log")
    MAX_LOG_SIZE_MB: int = 100
    LOG_BACKUP_COUNT: int = 5
    
    # Console logging
    CONSOLE_LOGGING: bool = True
    COLORED_LOGS: bool = True

@dataclass
class PerformanceConfig:
    """Configuration for performance optimization"""
    
    # Concurrency
    MAX_WORKERS: int = 4
    ASYNC_ENABLED: bool = True
    BATCH_SIZE: int = 100
    
    # Memory management
    MAX_MEMORY_USAGE_MB: int = 1024
    STREAMING_ENABLED: bool = True
    CHUNK_SIZE: int = 1000
    
    # Caching
    CACHE_ENABLED: bool = True
    CACHE_TTL_SECONDS: int = 3600

@dataclass
class VisualizationConfig:
    """Configuration for data visualization"""
    
    # Plot settings
    DEFAULT_THEME: str = "plotly_white"
    MAX_POINTS_PLOT: int = 10000
    SAMPLING_ENABLED: bool = True
    
    # Export formats
    EXPORT_FORMATS: List[str] = None
    EXPORT_DPI: int = 300
    
    def __post_init__(self):
        if self.EXPORT_FORMATS is None:
            self.EXPORT_FORMATS = ["html", "png", "pdf"]
    
    # Interactive features
    INTERACTIVE_PLOTS: bool = True
    ZOOM_ENABLED: bool = True

# Create configuration instances
collection_config = CollectionConfig()
processing_config = ProcessingConfig()
storage_config = StorageConfig()
analysis_config = AnalysisConfig()
logging_config = LoggingConfig()
performance_config = PerformanceConfig()
visualization_config = VisualizationConfig()

# Environment variables override
def load_env_config():
    """Load configuration from environment variables"""
    collection_config.MIN_TWEETS_TARGET = int(os.getenv("MIN_TWEETS_TARGET", collection_config.MIN_TWEETS_TARGET))
    collection_config.COLLECTION_INTERVAL = int(os.getenv("COLLECTION_INTERVAL", collection_config.COLLECTION_INTERVAL))
    logging_config.LOG_LEVEL = os.getenv("LOG_LEVEL", logging_config.LOG_LEVEL)
    performance_config.MAX_WORKERS = int(os.getenv("MAX_WORKERS", performance_config.MAX_WORKERS))

# Load environment configuration
load_env_config()

# Export all configurations
__all__ = [
    "collection_config",
    "processing_config", 
    "storage_config",
    "analysis_config",
    "logging_config",
    "performance_config",
    "visualization_config",
    "BASE_DIR",
    "DATA_DIR",
    "LOGS_DIR",
    "SRC_DIR"
] 