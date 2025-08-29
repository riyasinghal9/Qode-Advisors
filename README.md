# Market Intelligence Data Collection & Analysis System

A robust, production-ready system for collecting, processing, and analyzing real-time market intelligence from Twitter/X for Indian stock market discussions.

## 🚀 Features

- **Real-time Data Collection**: Scrapes Twitter/X for Indian market hashtags (#nifty50, #sensex, #intraday, #banknifty)
- **Intelligent Scraping**: Handles rate limiting and anti-bot measures creatively
- **Efficient Processing**: Optimized data structures and concurrent processing
- **Advanced Analytics**: Text-to-signal conversion using TF-IDF and embeddings
- **Memory-Efficient Storage**: Parquet format with deduplication
- **Scalable Architecture**: Designed to handle 10x more data

## 📊 System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Data         │    │   Data          │    │   Analysis &    │
│   Collection   │───▶│   Processing    │───▶│   Visualization │
│   (Twitter)    │    │   & Storage     │    │   (Signals)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🛠️ Technical Stack

- **Python 3.8+**: Core programming language
- **Selenium**: Web scraping and automation
- **Pandas**: Data manipulation and analysis
- **PyArrow**: Parquet file handling
- **Scikit-learn**: TF-IDF and machine learning
- **Plotly**: Interactive visualizations
- **Asyncio**: Concurrent processing
- **Logging**: Comprehensive error handling

## 📁 Project Structure

```
Qode-Advisors/
├── src/
│   ├── collectors/          # Data collection modules
│   ├── processors/          # Data processing and cleaning
│   ├── analyzers/           # Text analysis and signal generation
│   ├── storage/             # Data storage and management
│   └── utils/               # Utility functions and helpers
├── data/                    # Data storage directory
├── logs/                    # Application logs
├── tests/                   # Unit tests
├── requirements.txt          # Python dependencies
├── config.py                # Configuration settings
├── main.py                  # Main application entry point
└── README.md                # This file
```

## 🚀 Quick Start

### 1. Environment Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd Qode-Advisors

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Edit `config.py` to set your preferences:
- Target hashtags
- Collection frequency
- Storage paths
- Rate limiting parameters

### 3. Run Data Collection

```bash
# Start data collection
python main.py --mode collect

# Run analysis on collected data
python main.py --mode analyze

# Generate insights and signals
python main.py --mode insights
```

## 📊 Data Collection Strategy

### Hashtag Targets
- `#nifty50` - Nifty 50 index discussions
- `#sensex` - Sensex index discussions  
- `#intraday` - Intraday trading discussions
- `#banknifty` - Bank Nifty discussions

### Collection Features
- **Minimum Target**: 2000+ tweets per 24 hours
- **Real-time Processing**: Continuous data collection
- **Anti-bot Measures**: Intelligent rate limiting and rotation
- **Data Quality**: Deduplication and validation

## 🔍 Data Processing Pipeline

1. **Collection**: Scrape tweets with engagement metrics
2. **Cleaning**: Normalize text, handle Unicode, remove duplicates
3. **Storage**: Efficient Parquet format with compression
4. **Analysis**: TF-IDF vectors and sentiment analysis
5. **Signals**: Generate trading signals with confidence intervals

## 📈 Signal Generation

The system converts textual data into quantitative trading signals:

- **Text Vectorization**: TF-IDF and word embeddings
- **Feature Engineering**: Custom market-specific features
- **Signal Aggregation**: Composite signals with confidence intervals
- **Real-time Updates**: Streaming signal generation

## 🚀 Performance Features

- **Concurrent Processing**: Async/await for I/O operations
- **Memory Optimization**: Streaming data processing
- **Scalable Storage**: Efficient data structures
- **Rate Limiting**: Intelligent request management

## 📝 Logging & Monitoring

- Comprehensive logging at all levels
- Error tracking and recovery
- Performance metrics and monitoring
- Data quality validation

## 🧪 Testing

```bash
# Run all tests
python -m pytest tests/

# Run with coverage
python -m pytest --cov=src tests/
```

## 📊 Sample Output

The system generates:
- Raw tweet data in Parquet format
- Processed text vectors and features
- Trading signals with confidence intervals
- Interactive visualizations and insights
- Performance metrics and logs

## 🔧 Configuration Options

Key configuration parameters in `config.py`:
- `COLLECTION_INTERVAL`: Data collection frequency
- `MAX_TWEETS_PER_HOUR`: Rate limiting parameters
- `STORAGE_PATH`: Data storage location
- `LOG_LEVEL`: Logging verbosity
- `ANALYSIS_PARAMS`: Text analysis parameters

## 🚨 Important Notes

- **No Paid APIs**: Uses only free, legal scraping methods
- **Rate Limiting**: Implements intelligent anti-bot measures
- **Data Privacy**: Respects Twitter's terms of service
- **Scalability**: Designed for production use with 10x data volume

## 🤝 Contributing

This is a technical assignment demonstrating:
- Python proficiency
- System design capabilities
- Financial market understanding
- Production-ready code quality

## 📄 License

This project is created for the Qode Advisors LLP technical assignment.

## 🆘 Support

For technical questions or issues, please refer to the code documentation and logs. 