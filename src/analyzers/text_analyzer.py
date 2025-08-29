"""
Text analysis and vectorization for market intelligence

Converts tweet text into numerical vectors using TF-IDF, word embeddings,
and custom feature engineering for algorithmic trading signals.
"""

import logging
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import re
from collections import Counter, defaultdict

# Conditional imports for optional dependencies
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.decomposition import TruncatedSVD
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    TfidfVectorizer = None
    TruncatedSVD = None

try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False

from config import analysis_config

logger = logging.getLogger(__name__)

class TextAnalyzer:
    """
    Advanced text analysis for market intelligence
    
    Features:
    - TF-IDF vectorization with dimensionality reduction
    - Custom feature engineering for market-specific signals
    - Memory-efficient processing for large datasets
    - Real-time vector generation
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.TextAnalyzer")
        
        # Initialize vectorizers
        self.tfidf_vectorizer = None
        self.dimension_reducer = None
        self.feature_names = []
        
        # Market-specific keywords and patterns
        self.market_keywords = self._load_market_keywords()
        self.sentiment_patterns = self._load_sentiment_patterns()
        
        # Analysis state
        self.is_fitted = False
        self.vector_cache = {}
        
        self.logger.info("TextAnalyzer initialized")
    
    def _load_market_keywords(self) -> Dict[str, List[str]]:
        """Load market-specific keywords for feature engineering"""
        return {
            "bullish": [
                "bullish", "breakout", "uptrend", "rally", "surge", "jump", "climb",
                "strong", "momentum", "support", "resistance", "buy", "long", "bull",
                "positive", "gain", "profit", "opportunity", "breakthrough"
            ],
            "bearish": [
                "bearish", "breakdown", "downtrend", "fall", "drop", "decline", "crash",
                "weak", "sell", "short", "bear", "negative", "loss", "risk", "support",
                "resistance", "breakdown", "correction"
            ],
            "technical": [
                "rsi", "macd", "bollinger", "fibonacci", "support", "resistance",
                "trendline", "channel", "pattern", "candlestick", "volume", "momentum",
                "oscillator", "indicator", "chart", "technical", "analysis"
            ],
            "fundamental": [
                "earnings", "revenue", "profit", "growth", "valuation", "pe_ratio",
                "dividend", "balance_sheet", "income_statement", "cash_flow",
                "fundamental", "analysis", "company", "financials"
            ],
            "market_sentiment": [
                "fear", "greed", "confidence", "optimism", "pessimism", "sentiment",
                "mood", "atmosphere", "tone", "emotion", "feeling", "outlook"
            ]
        }
    
    def _load_sentiment_patterns(self) -> Dict[str, List[str]]:
        """Load sentiment analysis patterns"""
        return {
            "positive": [
                r"\b(good|great|excellent|amazing|fantastic|wonderful|perfect|best)\b",
                r"\b(up|rise|gain|profit|success|win|victory|achievement)\b",
                r"\b(strong|powerful|robust|solid|stable|secure|reliable)\b"
            ],
            "negative": [
                r"\b(bad|terrible|awful|horrible|worst|disaster|failure|loss)\b",
                r"\b(down|fall|drop|decline|crash|defeat|loss|risk)\b",
                r"\b(weak|fragile|unstable|risky|dangerous|unreliable)\b"
            ],
            "neutral": [
                r"\b(okay|fine|normal|average|standard|regular|usual|typical)\b",
                r"\b(stable|steady|consistent|predictable|expected|planned)\b"
            ]
        }
    
    def analyze_text(self, text: str, language: str = "en") -> Dict[str, Any]:
        """
        Comprehensive text analysis for market intelligence
        
        Args:
            text: Tweet text to analyze
            language: Language of the text
            
        Returns:
            Dictionary with analysis results and features
        """
        try:
            if not text or len(text.strip()) < 10:
                return self._empty_analysis()
            
            # Basic text features
            basic_features = self._extract_basic_features(text)
            
            # Market-specific features
            market_features = self._extract_market_features(text)
            
            # Sentiment features
            sentiment_features = self._extract_sentiment_features(text)
            
            # Technical features
            technical_features = self._extract_technical_features(text)
            
            # Combine all features
            analysis_result = {
                "text_length": basic_features["length"],
                "word_count": basic_features["word_count"],
                "hashtag_count": basic_features["hashtag_count"],
                "mention_count": basic_features["mention_count"],
                "url_count": basic_features["url_count"],
                "language": language,
                "market_sentiment": market_features["overall_sentiment"],
                "bullish_score": market_features["bullish_score"],
                "bearish_score": market_features["bearish_score"],
                "technical_score": market_features["technical_score"],
                "fundamental_score": market_features["fundamental_score"],
                "sentiment_confidence": sentiment_features["confidence"],
                "urgency_score": technical_features["urgency_score"],
                "volatility_indicator": technical_features["volatility_indicator"],
                "trend_strength": technical_features["trend_strength"],
                "analysis_timestamp": datetime.now().isoformat(),
                "feature_vector": self._create_feature_vector(
                    basic_features, market_features, sentiment_features, technical_features
                )
            }
            
            return analysis_result
            
        except Exception as e:
            self.logger.error(f"Error analyzing text: {e}")
            return self._empty_analysis()
    
    def _extract_basic_features(self, text: str) -> Dict[str, Any]:
        """Extract basic text features"""
        try:
            # Text statistics
            words = text.split()
            hashtags = re.findall(r'#\w+', text)
            mentions = re.findall(r'@\w+', text)
            urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text)
            
            return {
                "length": len(text),
                "word_count": len(words),
                "hashtag_count": len(hashtags),
                "mention_count": len(mentions),
                "url_count": len(urls),
                "avg_word_length": np.mean([len(word) for word in words]) if words else 0
            }
        except Exception as e:
            self.logger.debug(f"Error extracting basic features: {e}")
            return {"length": 0, "word_count": 0, "hashtag_count": 0, "mention_count": 0, "url_count": 0, "avg_word_length": 0}
    
    def _extract_market_features(self, text: str) -> Dict[str, Any]:
        """Extract market-specific features"""
        try:
            text_lower = text.lower()
            
            # Count keyword occurrences
            bullish_count = sum(1 for keyword in self.market_keywords["bullish"] if keyword in text_lower)
            bearish_count = sum(1 for keyword in self.market_keywords["bearish"] if keyword in text_lower)
            technical_count = sum(1 for keyword in self.market_keywords["technical"] if keyword in text_lower)
            fundamental_count = sum(1 for keyword in self.market_keywords["fundamental"] if keyword in text_lower)
            
            # Calculate scores
            total_keywords = len(self.market_keywords["bullish"]) + len(self.market_keywords["bearish"])
            bullish_score = bullish_count / max(total_keywords, 1)
            bearish_score = bearish_count / max(total_keywords, 1)
            technical_score = technical_count / max(len(self.market_keywords["technical"]), 1)
            fundamental_score = fundamental_count / max(len(self.market_keywords["fundamental"]), 1)
            
            # Overall sentiment
            if bullish_count > bearish_count:
                overall_sentiment = "bullish"
            elif bearish_count > bullish_count:
                overall_sentiment = "bearish"
            else:
                overall_sentiment = "neutral"
            
            return {
                "bullish_score": bullish_score,
                "bearish_score": bearish_score,
                "technical_score": technical_score,
                "fundamental_score": fundamental_score,
                "overall_sentiment": overall_sentiment,
                "bullish_count": bullish_count,
                "bearish_count": bearish_count,
                "technical_count": technical_count,
                "fundamental_count": fundamental_count
            }
            
        except Exception as e:
            self.logger.debug(f"Error extracting market features: {e}")
            return {"bullish_score": 0, "bearish_score": 0, "technical_score": 0, "fundamental_score": 0, "overall_sentiment": "neutral"}
    
    def _extract_sentiment_features(self, text: str) -> Dict[str, Any]:
        """Extract sentiment analysis features"""
        try:
            text_lower = text.lower()
            
            # Pattern matching for sentiment
            positive_matches = sum(len(re.findall(pattern, text_lower)) for pattern in self.sentiment_patterns["positive"])
            negative_matches = sum(len(re.findall(pattern, text_lower)) for pattern in self.sentiment_patterns["negative"])
            neutral_matches = sum(len(re.findall(pattern, text_lower)) for pattern in self.sentiment_patterns["neutral"])
            
            total_matches = positive_matches + negative_matches + neutral_matches
            
            if total_matches == 0:
                sentiment = "neutral"
                confidence = 0.0
            else:
                if positive_matches > negative_matches:
                    sentiment = "positive"
                    confidence = positive_matches / total_matches
                elif negative_matches > positive_matches:
                    sentiment = "negative"
                    confidence = negative_matches / total_matches
                else:
                    sentiment = "neutral"
                    confidence = neutral_matches / total_matches
            
            return {
                "sentiment": sentiment,
                "confidence": confidence,
                "positive_matches": positive_matches,
                "negative_matches": negative_matches,
                "neutral_matches": neutral_matches
            }
            
        except Exception as e:
            self.logger.debug(f"Error extracting sentiment features: {e}")
            return {"sentiment": "neutral", "confidence": 0.0, "positive_matches": 0, "negative_matches": 0, "neutral_matches": 0}
    
    def _extract_technical_features(self, text: str) -> Dict[str, Any]:
        """Extract technical analysis features"""
        try:
            text_lower = text.lower()
            
            # Urgency indicators
            urgency_words = ["urgent", "immediate", "now", "quick", "fast", "rush", "hurry"]
            urgency_score = sum(1 for word in urgency_words if word in text_lower) / len(urgency_words)
            
            # Volatility indicators
            volatility_words = ["volatile", "unstable", "fluctuating", "swinging", "choppy", "wild"]
            volatility_indicator = sum(1 for word in volatility_words if word in text_lower) / len(volatility_words)
            
            # Trend strength indicators
            trend_words = ["strong", "weak", "trending", "consolidating", "sideways", "ranging"]
            trend_strength = sum(1 for word in trend_words if word in text_lower) / len(trend_words)
            
            # Exclamation and question marks (indicate intensity)
            intensity_score = (text.count('!') + text.count('?')) / max(len(text), 1)
            
            return {
                "urgency_score": urgency_score,
                "volatility_indicator": volatility_indicator,
                "trend_strength": trend_strength,
                "intensity_score": intensity_score
            }
            
        except Exception as e:
            self.logger.debug(f"Error extracting technical features: {e}")
            return {"urgency_score": 0, "volatility_indicator": 0, "trend_strength": 0, "intensity_score": 0}
    
    def _create_feature_vector(self, basic_features: Dict, market_features: Dict, 
                              sentiment_features: Dict, technical_features: Dict) -> List[float]:
        """Create a numerical feature vector for machine learning"""
        try:
            vector = [
                basic_features["length"] / 1000.0,  # Normalize text length
                basic_features["word_count"] / 100.0,  # Normalize word count
                basic_features["hashtag_count"] / 10.0,  # Normalize hashtag count
                basic_features["mention_count"] / 10.0,  # Normalize mention count
                market_features["bullish_score"],
                market_features["bearish_score"],
                market_features["technical_score"],
                market_features["fundamental_score"],
                sentiment_features["confidence"],
                technical_features["urgency_score"],
                technical_features["volatility_indicator"],
                technical_features["trend_strength"],
                technical_features["intensity_score"]
            ]
            
            return [float(x) for x in vector]
            
        except Exception as e:
            self.logger.debug(f"Error creating feature vector: {e}")
            return [0.0] * 13
    
    def _empty_analysis(self) -> Dict[str, Any]:
        """Return empty analysis result"""
        return {
            "text_length": 0,
            "word_count": 0,
            "hashtag_count": 0,
            "mention_count": 0,
            "url_count": 0,
            "language": "en",
            "market_sentiment": "neutral",
            "bullish_score": 0.0,
            "bearish_score": 0.0,
            "technical_score": 0.0,
            "fundamental_score": 0.0,
            "sentiment_confidence": 0.0,
            "urgency_score": 0.0,
            "volatility_indicator": 0.0,
            "trend_strength": 0.0,
            "analysis_timestamp": datetime.now().isoformat(),
            "feature_vector": [0.0] * 13
        }
    
    def fit_vectorizer(self, texts: List[str]) -> bool:
        """
        Fit the TF-IDF vectorizer on a corpus of texts
        
        Args:
            texts: List of texts to fit on
            
        Returns:
            True if successful, False otherwise
        """
        if not SKLEARN_AVAILABLE:
            self.logger.warning("sklearn not available, skipping vectorizer fitting")
            return False
        
        try:
            # Create and fit TF-IDF vectorizer
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=analysis_config.TFIDF_MAX_FEATURES,
                min_df=analysis_config.TFIDF_MIN_DF,
                max_df=analysis_config.TFIDF_MAX_DF,
                stop_words='english' if NLTK_AVAILABLE else None,
                ngram_range=(1, 2)
            )
            
            # Fit the vectorizer
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(texts)
            self.feature_names = self.tfidf_vectorizer.get_feature_names_out().tolist()
            
            # Dimensionality reduction
            if tfidf_matrix.shape[1] > analysis_config.EMBEDDING_DIMENSION:
                self.dimension_reducer = TruncatedSVD(
                    n_components=analysis_config.EMBEDDING_DIMENSION,
                    random_state=42
                )
                self.dimension_reducer.fit(tfidf_matrix)
            
            self.is_fitted = True
            self.logger.info(f"Vectorizer fitted on {len(texts)} texts with {len(self.feature_names)} features")
            return True
            
        except Exception as e:
            self.logger.error(f"Error fitting vectorizer: {e}")
            return False
    
    def vectorize_text(self, text: str) -> Optional[np.ndarray]:
        """
        Convert text to numerical vector using fitted vectorizer
        
        Args:
            text: Text to vectorize
            
        Returns:
            Numerical vector or None if vectorizer not fitted
        """
        if not self.is_fitted or not self.tfidf_vectorizer:
            return None
        
        try:
            # Transform text to TF-IDF vector
            tfidf_vector = self.tfidf_vectorizer.transform([text])
            
            # Apply dimensionality reduction if available
            if self.dimension_reducer:
                final_vector = self.dimension_reducer.transform(tfidf_vector)
            else:
                final_vector = tfidf_vector
            
            return final_vector.toarray()[0]
            
        except Exception as e:
            self.logger.error(f"Error vectorizing text: {e}")
            return None
    
    def get_feature_names(self) -> List[str]:
        """Get feature names from the fitted vectorizer"""
        return self.feature_names.copy() if self.feature_names else []
    
    def clear_cache(self):
        """Clear the feature vector cache"""
        self.vector_cache.clear()
        self.logger.debug("Feature vector cache cleared") 