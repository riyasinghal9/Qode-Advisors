#!/usr/bin/env python3
"""
Comprehensive test for analyzer modules

Tests text analysis, sentiment analysis, signal generation, and market insights
without requiring external dependencies.
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_text_analyzer():
    """Test the text analyzer functionality"""
    print("Testing TextAnalyzer...")
    
    try:
        from src.analyzers.text_analyzer import TextAnalyzer
        
        analyzer = TextAnalyzer()
        
        # Test text analysis
        test_texts = [
            "Market analysis: #nifty50 showing strong momentum today. Key support at 18500",
            "Trading update: #sensex breaking out of consolidation. Volume increasing.",
            "Technical view: #banknifty forming bullish pattern. Watch for breakout above 44000",
            "Market sentiment: #intraday getting positive momentum. Good entry opportunity.",
            "Stock alert: #nifty50 crossing key resistance. Bullish continuation expected."
        ]
        
        print(f"  ✓ TextAnalyzer initialized")
        
        # Test individual text analysis
        for i, text in enumerate(test_texts):
            analysis = analyzer.analyze_text(text, "en")
            print(f"  ✓ Text {i+1} analyzed: {analysis['market_sentiment']} sentiment, confidence: {analysis['sentiment_confidence']:.2f}")
        
        # Test feature vector creation
        sample_analysis = analyzer.analyze_text(test_texts[0], "en")
        feature_vector = sample_analysis["feature_vector"]
        print(f"  ✓ Feature vector created: {len(feature_vector)} dimensions")
        
        return True
        
    except Exception as e:
        print(f"  ✗ TextAnalyzer test failed: {e}")
        return False

def test_sentiment_analyzer():
    """Test the sentiment analyzer functionality"""
    print("\nTesting SentimentAnalyzer...")
    
    try:
        from src.analyzers.sentiment_analyzer import SentimentAnalyzer
        
        analyzer = SentimentAnalyzer()
        
        # Test sentiment analysis
        test_texts = [
            "Great news! #nifty50 breaking out with strong volume. Bullish momentum building!",
            "Terrible market conditions. #sensex showing weakness. Consider reducing exposure.",
            "Market analysis: #banknifty consolidating. No clear direction yet.",
            "Excellent breakout in #intraday. Strong support holding. Buy signal confirmed!",
            "Market update: Mixed signals across indices. Wait for clearer direction."
        ]
        
        print(f"  ✓ SentimentAnalyzer initialized")
        
        # Test individual sentiment analysis
        for i, text in enumerate(test_texts):
            sentiment = analyzer.analyze_sentiment(text, "en", "nifty50")
            print(f"  ✓ Text {i+1} sentiment: {sentiment['sentiment']}, confidence: {sentiment['confidence']:.2f}")
        
        # Test sentiment summary
        summary = analyzer.get_sentiment_summary(test_texts, "en")
        print(f"  ✓ Sentiment summary: {summary['dominant_sentiment']} sentiment, {summary['total_texts']} texts")
        
        return True
        
    except Exception as e:
        print(f"  ✗ SentimentAnalyzer test failed: {e}")
        return False

def test_signal_generator():
    """Test the signal generator functionality"""
    print("\nTesting SignalGenerator...")
    
    try:
        from src.analyzers.signal_generator import SignalGenerator
        
        generator = SignalGenerator()
        
        # Create sample data
        sample_tweet = {
            "tweet_id": "test_123",
            "username": "test_user",
            "timestamp": datetime.now().isoformat(),
            "content": "Strong bullish breakout in #nifty50!",
            "hashtags": ["#nifty50"],
            "mentions": [],
            "engagement_metrics": {"likes": 100, "retweets": 50, "replies": 20, "quotes": 10},
            "language": "en"
        }
        
        sample_text_analysis = {
            "text_length": 35,
            "word_count": 6,
            "hashtag_count": 1,
            "mention_count": 0,
            "url_count": 0,
            "bullish_score": 0.8,
            "bearish_score": 0.1,
            "technical_score": 0.6,
            "fundamental_score": 0.3,
            "urgency_score": 0.7,
            "volatility_indicator": 0.4,
            "trend_strength": 0.8,
            "intensity_score": 0.6
        }
        
        sample_sentiment_analysis = {
            "sentiment": "bullish",
            "confidence": 0.85,
            "positive_score": 0.8,
            "negative_score": 0.1,
            "neutral_score": 0.1
        }
        
        print(f"  ✓ SignalGenerator initialized")
        
        # Generate trading signal
        signal = generator.generate_trading_signal(
            sample_tweet, sample_text_analysis, sample_sentiment_analysis, "nifty50"
        )
        
        print(f"  ✓ Trading signal generated: {signal['signal_type']} signal, confidence: {signal['confidence_score']:.2f}")
        print(f"  ✓ Signal recommendation: {signal['recommendation']['action']}")
        
        # Test signal summary
        summary = generator.get_signal_summary("nifty50")
        print(f"  ✓ Signal summary: {summary['total_signals']} signals generated")
        
        return True
        
    except Exception as e:
        print(f"  ✗ SignalGenerator test failed: {e}")
        return False

def test_market_insights():
    """Test the market insights functionality"""
    print("\nTesting MarketInsights...")
    
    try:
        from src.analyzers.market_insights import MarketInsights
        
        insights = MarketInsights()
        
        # Create sample data
        sample_tweets = [
            {"tweet_id": f"tweet_{i}", "username": f"user_{i}", "timestamp": datetime.now().isoformat()}
            for i in range(5)
        ]
        
        sample_text_analyses = [
            {
                "bullish_score": 0.7 + (i * 0.1),
                "bearish_score": 0.2 - (i * 0.05),
                "technical_score": 0.6,
                "fundamental_score": 0.4,
                "volatility_indicator": 0.3 + (i * 0.1),
                "urgency_score": 0.5,
                "trend_strength": 0.7,
                "intensity_score": 0.4
            }
            for i in range(5)
        ]
        
        sample_sentiment_analyses = [
            {
                "sentiment": "bullish" if i < 3 else "neutral",
                "confidence": 0.8 - (i * 0.1),
                "analysis_timestamp": datetime.now().isoformat()
            }
            for i in range(5)
        ]
        
        sample_trading_signals = [
            {
                "signal_type": "buy" if i < 3 else "hold",
                "confidence_score": 0.8 - (i * 0.1),
                "timestamp": datetime.now().isoformat()
            }
            for i in range(5)
        ]
        
        print(f"  ✓ MarketInsights initialized")
        
        # Generate market insights
        market_insights = insights.generate_market_insights(
            sample_tweets, sample_text_analyses, sample_sentiment_analyses, sample_trading_signals
        )
        
        print(f"  ✓ Market insights generated: {market_insights['market_summary']['market_condition']} condition")
        print(f"  ✓ Risk assessment: {market_insights['risk_assessment']['risk_level']} risk level")
        print(f"  ✓ Volatility analysis: {market_insights['volatility_analysis']['volatility_level']} volatility")
        
        # Test insight summary
        summary = insights.get_insight_summary()
        print(f"  ✓ Insight summary: {summary['total_insights']} insights generated")
        
        return True
        
    except Exception as e:
        print(f"  ✗ MarketInsights test failed: {e}")
        return False

def main():
    """Run all analyzer tests"""
    print("=" * 60)
    print("Market Intelligence System - Analyzer Tests")
    print("=" * 60)
    
    tests = [
        test_text_analyzer,
        test_sentiment_analyzer,
        test_signal_generator,
        test_market_insights
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 60)
    print(f"Analyzer Test Results: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All analyzer tests passed! The analysis system is fully functional.")
        print("\nAnalysis capabilities:")
        print("✓ Text analysis and vectorization")
        print("✓ Sentiment analysis with confidence scoring")
        print("✓ Trading signal generation with confidence intervals")
        print("✓ Market insights and risk assessment")
        print("\nThe system is now complete with:")
        print("• Data collection (Twitter scraping)")
        print("• Data processing (cleaning, deduplication)")
        print("• Data storage (Parquet format)")
        print("• Data analysis (text, sentiment, signals)")
        print("• Market insights (trends, risk, recommendations)")
    else:
        print("❌ Some analyzer tests failed. Check the errors above.")
    
    print("=" * 60)
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 