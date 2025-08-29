# Quick Start Guide

## 🚀 Get Started in 5 Minutes

This guide will help you get the Market Intelligence System up and running quickly.

## Prerequisites

- **Python 3.8+** installed on your system
- **Chrome/Chromium** browser (for web scraping)
- **Git** (for cloning the repository)

## Step 1: Setup Environment

```bash
# Clone the repository
git clone <your-repo-url>
cd Qode-Advisors

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Test the System

```bash
# Run the system test to verify everything works
python test_system.py
```

You should see output like:
```
INFO - Starting Market Intelligence System tests...
INFO - ==================================================
INFO - Testing data processing pipeline...
INFO - Created 50 sample tweets
INFO - Processed 50 tweets
INFO - Testing data storage system...
INFO - Stored tweets in: data/tweets/2024/01/tweets_20240101_120000.parquet
INFO - Retrieved 20 tweets
INFO - System integration test completed successfully!
```

## Step 3: Run Data Collection

```bash
# Collect data for specific hashtags
python main.py collect -h "#nifty50" -h "#sensex" -m 100

# Run continuous collection
python main.py collect -h "#nifty50" -c

# Check system status
python main.py status
```

## Step 4: Analyze Data

```bash
# Analyze collected data
python main.py analyze --start-date 2024-01-01 --limit 50

# Analyze specific hashtags
python main.py analyze -h "#nifty50" -h "#sensex"
```

## Step 5: System Management

```bash
# Create backup
python main.py backup

# Clean up old data
python main.py cleanup --days 7

# View help
python main.py --help
```

## 🔧 Configuration

### Environment Variables

Copy `env.example` to `.env` and modify:

```bash
cp env.example .env
```

Edit `.env` with your preferences:
```bash
# Collection settings
MIN_TWEETS_TARGET=2000
COLLECTION_INTERVAL=300

# Performance settings
MAX_WORKERS=4
BATCH_SIZE=100
```

### Configuration File

Edit `config.py` for advanced settings:
- Target hashtags
- Rate limiting parameters
- Storage options
- Processing preferences

## 📊 What You Get

### Data Collection
- **2000+ tweets per 24 hours** from Indian market hashtags
- **Intelligent scraping** with anti-bot measures
- **Multi-language support** (English + Indian languages)

### Data Processing
- **Text cleaning** and normalization
- **Deduplication** using TF-IDF similarity
- **Quality validation** and filtering

### Data Storage
- **Parquet format** with compression
- **Time-based partitioning** for efficient queries
- **Automated backups** and retention management

### Analysis Ready
- **Clean, structured data** for analysis
- **Efficient retrieval** with filtering
- **Scalable architecture** for 10x more data

## 🚨 Important Notes

### Legal Compliance
- **No paid APIs** - uses only free, legal scraping
- **Rate limiting** - respects Twitter's terms of service
- **Data privacy** - handles data responsibly

### Performance
- **Memory efficient** - processes large datasets in batches
- **Async operations** - concurrent processing for speed
- **Caching** - intelligent caching for repeated operations

### Scalability
- **Designed for production** - handles 10x more data
- **Modular architecture** - easy to extend and modify
- **Configurable** - adapts to different requirements

## 🆘 Troubleshooting

### Common Issues

1. **Chrome Driver Issues**
   ```bash
   # The system automatically downloads Chrome driver
   # If you have issues, ensure Chrome is installed
   ```

2. **Memory Issues**
   ```bash
   # Reduce batch size in config.py
   BATCH_SIZE = 50  # Instead of 100
   ```

3. **Rate Limiting**
   ```bash
   # Increase delays in config.py
   RANDOM_DELAY_MIN = 5.0  # Instead of 2.0
   RANDOM_DELAY_MAX = 15.0  # Instead of 8.0
   ```

### Getting Help

- Check the logs in `logs/` directory
- Run with verbose logging: `python main.py --verbose`
- Review the comprehensive README.md
- Check PROJECT_STRUCTURE.md for architecture details

## 🎯 Next Steps

1. **Customize Configuration**: Modify `config.py` for your needs
2. **Add Analysis**: Extend the system with custom analysis modules
3. **Scale Up**: Deploy to production with multiple workers
4. **Integrate**: Connect with your trading systems and databases

## 📈 Performance Tips

- **Batch Processing**: Use appropriate batch sizes for your data volume
- **Caching**: Enable caching for repeated queries
- **Partitioning**: Use date-based partitioning for large datasets
- **Monitoring**: Watch logs and statistics for performance insights

---

**You're all set!** The Market Intelligence System is now ready to collect, process, and analyze Indian market data from Twitter/X. 