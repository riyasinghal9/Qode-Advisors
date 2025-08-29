# Project Structure Overview

## Directory Layout

```
Qode-Advisors/
├── README.md                    # Comprehensive project documentation
├── requirements.txt             # Python dependencies
├── config.py                    # Configuration settings
├── main.py                      # Main application entry point
├── test_system.py              # System test script
├── env.example                  # Environment configuration template
├── PROJECT_STRUCTURE.md         # This file
│
├── src/                         # Source code directory
│   ├── __init__.py             # Package initialization
│   │
│   ├── collectors/             # Data collection modules
│   │   ├── __init__.py         # Package initialization
│   │   ├── base_collector.py   # Abstract base collector
│   │   └── twitter_collector.py # Twitter/X data collector
│   │
│   ├── processors/             # Data processing modules
│   │   ├── __init__.py         # Package initialization
│   │   ├── data_processor.py   # Main data processor
│   │   ├── text_cleaner.py     # Text cleaning utilities
│   │   └── deduplicator.py     # Data deduplication
│   │
│   ├── storage/                # Data storage modules
│   │   ├── __init__.py         # Package initialization
│   │   ├── data_storage.py     # Storage interface
│   │   └── parquet_storage.py  # Parquet storage implementation
│   │
│   ├── analyzers/              # Data analysis modules (future)
│   │   └── __init__.py         # Package initialization
│   │
│   └── utils/                  # Utility modules
│       ├── __init__.py         # Package initialization
│       └── logging_setup.py    # Logging configuration
│
├── data/                        # Data storage directory
│   ├── tweets/                 # Tweet data files
│   ├── backups/                # Data backups
│   └── metadata/               # File metadata
│
├── logs/                        # Application logs
│   ├── market_intelligence.log # Main application log
│   └── errors.log              # Error log
│
└── tests/                       # Unit tests (future)
    └── __init__.py             # Test package initialization
```

## Module Descriptions

### Core Application Files

- **`main.py`**: Main application entry point with CLI interface
- **`config.py`**: Comprehensive configuration management
- **`test_system.py`**: System testing and demonstration script

### Data Collection (`src/collectors/`)

- **`base_collector.py`**: Abstract base class for all collectors
  - Rate limiting and anti-bot measures
  - Error handling and retry logic
  - Performance monitoring

- **`twitter_collector.py`**: Twitter/X data collector implementation
  - Selenium-based intelligent scraping
  - Anti-detection measures
  - Efficient data extraction

### Data Processing (`src/processors/`)

- **`data_processor.py`**: Main data processing coordinator
  - Orchestrates text cleaning and deduplication
  - Batch processing for large datasets
  - Performance optimization

- **`text_cleaner.py`**: Text cleaning and normalization
  - Unicode handling for Indian languages
  - URL and special character removal
  - Language-specific processing

- **`deduplicator.py`**: Data deduplication engine
  - Exact match deduplication
  - TF-IDF similarity-based deduplication
  - Memory-efficient batch processing

### Data Storage (`src/storage/`)

- **`data_storage.py`**: Unified storage interface
  - Multiple storage backend support
  - Async write operations
  - Caching and performance optimization

- **`parquet_storage.py`**: Parquet format storage implementation
  - Time-based partitioning
  - Compression and optimization
  - Data retention management

### Utilities (`src/utils/`)

- **`logging_setup.py`**: Comprehensive logging configuration
  - File rotation and management
  - Colored console output
  - Performance logging utilities

## Key Features

### 1. Data Collection
- **Intelligent Scraping**: Anti-bot measures and rate limiting
- **Multi-language Support**: Indian language handling (Hindi, Gujarati, Bengali, etc.)
- **Scalable Architecture**: Designed for 10x data volume

### 2. Data Processing
- **Text Cleaning**: Unicode normalization and language-specific processing
- **Deduplication**: Multiple strategies for data quality
- **Batch Processing**: Memory-efficient large dataset handling

### 3. Data Storage
- **Parquet Format**: Efficient columnar storage with compression
- **Time Partitioning**: Organized data storage by date
- **Backup & Recovery**: Automated backup and data retention

### 4. Performance & Scalability
- **Async Processing**: Concurrent operations for better performance
- **Memory Optimization**: Streaming and batch processing
- **Caching**: Intelligent caching for repeated operations

### 5. Monitoring & Logging
- **Comprehensive Logging**: File and console logging with rotation
- **Performance Metrics**: Execution time and resource usage tracking
- **Error Handling**: Robust error handling and recovery

## Configuration Management

The system uses a hierarchical configuration approach:

1. **Default Values**: Hardcoded sensible defaults in `config.py`
2. **Environment Variables**: Override defaults via environment variables
3. **Runtime Configuration**: Dynamic configuration updates

Key configuration areas:
- Collection parameters (hashtags, rate limits, targets)
- Processing options (text cleaning, deduplication)
- Storage settings (format, compression, retention)
- Performance tuning (batch sizes, worker counts)
- Logging configuration (levels, file paths)

## Data Flow

```
Twitter/X → Collector → Processor → Storage → Analysis
    ↓           ↓         ↓         ↓         ↓
  Raw Data → Cleaned → Deduplicated → Stored → Insights
```

1. **Collection**: Scrape tweets using intelligent anti-bot measures
2. **Processing**: Clean text, remove duplicates, validate quality
3. **Storage**: Store in efficient Parquet format with partitioning
4. **Analysis**: Generate insights and trading signals (future)

## Extensibility

The system is designed for easy extension:

- **New Collectors**: Implement `BaseCollector` interface
- **New Processors**: Add processing modules to the pipeline
- **New Storage Backends**: Implement storage interface
- **New Analyzers**: Add analysis modules for insights

## Testing Strategy

- **Unit Tests**: Individual component testing
- **Integration Tests**: End-to-end system testing
- **Performance Tests**: Load and scalability testing
- **Sample Data**: Test with realistic sample data

## Deployment Considerations

- **Dependencies**: All requirements specified in `requirements.txt`
- **Environment**: Configurable via environment variables
- **Logging**: Comprehensive logging for production monitoring
- **Error Handling**: Robust error handling for production use
- **Scalability**: Designed for horizontal scaling 