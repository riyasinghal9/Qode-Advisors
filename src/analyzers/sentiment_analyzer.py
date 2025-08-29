"""
Advanced sentiment analysis for market intelligence

Provides sophisticated sentiment analysis with market-specific context,
confidence scoring, and multi-language support for Indian markets.
"""

import logging
import re
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from collections import defaultdict, Counter

# Conditional imports
try:
    from textblob import TextBlob
    TEXTBLOB_AVAILABLE = True
except ImportError:
    TEXTBLOB_AVAILABLE = False

try:
    import nltk
    from nltk.sentiment import SentimentIntensityAnalyzer
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False

logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    """
    Advanced sentiment analysis for market intelligence
    
    Features:
    - Multi-language sentiment analysis
    - Market-specific sentiment patterns
    - Confidence scoring and validation
    - Real-time sentiment tracking
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.SentimentAnalyzer")
        
        # Initialize sentiment analyzers
        self.nltk_analyzer = None
        self.textblob_available = TEXTBLOB_AVAILABLE
        self.nltk_available = NLTK_AVAILABLE
        
        # Market-specific sentiment patterns
        self.market_patterns = self._load_market_patterns()
        self.indian_language_patterns = self._load_indian_language_patterns()
        
        # Sentiment scoring weights
        self.sentiment_weights = {
            "textblob": 0.3,
            "nltk": 0.3,
            "pattern_matching": 0.4
        }
        
        # Initialize NLTK if available
        if self.nltk_available:
            try:
                self.nltk_analyzer = SentimentIntensityAnalyzer()
                self.logger.info("NLTK sentiment analyzer initialized")
            except Exception as e:
                self.logger.warning(f"Failed to initialize NLTK analyzer: {e}")
                self.nltk_available = False
        
        self.logger.info("SentimentAnalyzer initialized")
    
    def _load_market_patterns(self) -> Dict[str, Dict[str, List[str]]]:
        """Load market-specific sentiment patterns"""
        return {
            "bullish": {
                "strong": [
                    "bullish breakout", "strong uptrend", "rally continues", "surge higher",
                    "buy signal", "long position", "support holds", "resistance breaks",
                    "momentum building", "volume surge", "breakout confirmed"
                ],
                "moderate": [
                    "trending up", "gaining strength", "positive momentum", "buying pressure",
                    "support level", "higher highs", "accumulation", "bullish pattern"
                ],
                "weak": [
                    "slightly up", "modest gain", "small rally", "minor uptick",
                    "gradual rise", "steady climb", "positive bias"
                ]
            },
            "bearish": {
                "strong": [
                    "bearish breakdown", "strong downtrend", "sell signal", "short position",
                    "support breaks", "resistance holds", "momentum fading", "volume decline",
                    "breakdown confirmed", "crash", "plunge"
                ],
                "moderate": [
                    "trending down", "losing strength", "negative momentum", "selling pressure",
                    "resistance level", "lower lows", "distribution", "bearish pattern"
                ],
                "weak": [
                    "slightly down", "modest loss", "small decline", "minor drop",
                    "gradual fall", "steady decline", "negative bias"
                ]
            },
            "neutral": {
                "consolidation": [
                    "sideways movement", "consolidating", "ranging", "choppy",
                    "no clear direction", "mixed signals", "uncertainty"
                ],
                "stable": [
                    "stable", "steady", "unchanged", "flat", "sideways",
                    "consolidation", "accumulation", "distribution"
                ]
            }
        }
    
    def _load_indian_language_patterns(self) -> Dict[str, Dict[str, List[str]]]:
        """Load sentiment patterns for Indian languages"""
        return {
            "hi": {  # Hindi
                "positive": ["अच्छा", "बढ़िया", "शानदार", "मजबूत", "लाभ", "फायदा"],
                "negative": ["बुरा", "कमजोर", "नुकसान", "हानि", "खतरा", "डर"],
                "neutral": ["ठीक", "सामान्य", "स्थिर", "बराबर", "मिश्रित"]
            },
            "gu": {  # Gujarati
                "positive": ["સારું", "શ્રેષ્ઠ", "મજબૂત", "લાભ", "ફાયદો"],
                "negative": ["ખરાબ", "નબળું", "નુકસાન", "હાનિ", "ખતરો"],
                "neutral": ["બરાબર", "સામાન્ય", "સ્થિર", "સમાન", "મિશ્ર"]
            },
            "bn": {  # Bengali
                "positive": ["ভালো", "চমৎকার", "শক্তিশালী", "লাভ", "সুবিধা"],
                "negative": ["খারাপ", "দুর্বল", "ক্ষতি", "হানি", "ঝুঁকি"],
                "neutral": ["ঠিক", "সাধারণ", "স্থির", "সমান", "মিশ্র"]
            }
        }
    
    def analyze_sentiment(self, text: str, language: str = "en", 
                         context: Optional[str] = None) -> Dict[str, Any]:
        """
        Comprehensive sentiment analysis for market text
        
        Args:
            text: Text to analyze
            language: Language of the text
            context: Market context (e.g., "nifty50", "sensex")
            
        Returns:
            Dictionary with sentiment analysis results
        """
        try:
            if not text or len(text.strip()) < 5:
                return self._empty_sentiment_result()
            
            # Multiple sentiment analysis approaches
            textblob_sentiment = self._analyze_textblob(text) if self.textblob_available else None
            nltk_sentiment = self._analyze_nltk(text) if self.nltk_available else None
            pattern_sentiment = self._analyze_pattern_matching(text, language, context)
            
            # Combine results with weighted scoring
            combined_sentiment = self._combine_sentiment_scores(
                textblob_sentiment, nltk_sentiment, pattern_sentiment
            )
            
            # Add metadata
            result = {
                **combined_sentiment,
                "analysis_timestamp": datetime.now().isoformat(),
                "language": language,
                "context": context,
                "text_length": len(text),
                "confidence_score": combined_sentiment["confidence"],
                "sentiment_sources": {
                    "textblob": textblob_sentiment is not None,
                    "nltk": nltk_sentiment is not None,
                    "pattern_matching": True
                }
            }
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in sentiment analysis: {e}")
            return self._empty_sentiment_result()
    
    def _analyze_textblob(self, text: str) -> Optional[Dict[str, Any]]:
        """Analyze sentiment using TextBlob"""
        try:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            subjectivity = blob.sentiment.subjectivity
            
            # Convert polarity to sentiment
            if polarity > 0.1:
                sentiment = "positive"
            elif polarity < -0.1:
                sentiment = "negative"
            else:
                sentiment = "neutral"
            
            return {
                "sentiment": sentiment,
                "polarity": polarity,
                "subjectivity": subjectivity,
                "confidence": abs(polarity) * (1 - subjectivity)
            }
            
        except Exception as e:
            self.logger.debug(f"TextBlob analysis failed: {e}")
            return None
    
    def _analyze_nltk(self, text: str) -> Optional[Dict[str, Any]]:
        """Analyze sentiment using NLTK"""
        try:
            if not self.nltk_analyzer:
                return None
            
            scores = self.nltk_analyzer.polarity_scores(text)
            
            # Determine sentiment from compound score
            compound = scores["compound"]
            if compound > 0.05:
                sentiment = "positive"
            elif compound < -0.05:
                sentiment = "negative"
            else:
                sentiment = "neutral"
            
            # Calculate confidence
            confidence = abs(compound)
            
            return {
                "sentiment": sentiment,
                "compound": compound,
                "positive": scores["pos"],
                "negative": scores["neg"],
                "neutral": scores["neu"],
                "confidence": confidence
            }
            
        except Exception as e:
            self.logger.debug(f"NLTK analysis failed: {e}")
            return None
    
    def _analyze_pattern_matching(self, text: str, language: str, 
                                 context: Optional[str] = None) -> Dict[str, Any]:
        """Analyze sentiment using pattern matching"""
        try:
            text_lower = text.lower()
            
            # Market-specific pattern matching
            bullish_score = self._calculate_pattern_score(text_lower, "bullish")
            bearish_score = self._calculate_pattern_score(text_lower, "bearish")
            neutral_score = self._calculate_pattern_score(text_lower, "neutral")
            
            # Indian language patterns
            if language in self.indian_language_patterns:
                indian_scores = self._analyze_indian_language(text_lower, language)
                bullish_score += indian_scores["positive"] * 0.5
                bearish_score += indian_scores["negative"] * 0.5
                neutral_score += indian_scores["neutral"] * 0.5
            
            # Determine sentiment
            if bullish_score > bearish_score and bullish_score > neutral_score:
                sentiment = "bullish"
                confidence = bullish_score / max(bullish_score + bearish_score + neutral_score, 1)
            elif bearish_score > bullish_score and bearish_score > neutral_score:
                sentiment = "bearish"
                confidence = bearish_score / max(bullish_score + bearish_score + neutral_score, 1)
            else:
                sentiment = "neutral"
                confidence = neutral_score / max(bullish_score + bearish_score + neutral_score, 1)
            
            # Context-specific adjustments
            if context:
                context_adjustment = self._apply_context_adjustment(text_lower, context)
                confidence = min(1.0, confidence + context_adjustment)
            
            return {
                "sentiment": sentiment,
                "bullish_score": bullish_score,
                "bearish_score": bearish_score,
                "neutral_score": neutral_score,
                "confidence": confidence
            }
            
        except Exception as e:
            self.logger.debug(f"Pattern matching analysis failed: {e}")
            return {"sentiment": "neutral", "bullish_score": 0, "bearish_score": 0, "neutral_score": 0, "confidence": 0}
    
    def _calculate_pattern_score(self, text: str, sentiment_type: str) -> float:
        """Calculate pattern score for a specific sentiment type"""
        try:
            total_score = 0.0
            patterns = self.market_patterns.get(sentiment_type, {})
            
            for strength, pattern_list in patterns.items():
                strength_weight = {"strong": 3.0, "moderate": 2.0, "weak": 1.0}.get(strength, 1.0)
                
                for pattern in pattern_list:
                    if pattern in text:
                        total_score += strength_weight
            
            return total_score
            
        except Exception as e:
            self.logger.debug(f"Pattern score calculation failed: {e}")
            return 0.0
    
    def _analyze_indian_language(self, text: str, language: str) -> Dict[str, float]:
        """Analyze sentiment in Indian languages"""
        try:
            patterns = self.indian_language_patterns.get(language, {})
            scores = {"positive": 0.0, "negative": 0.0, "neutral": 0.0}
            
            for sentiment, words in patterns.items():
                for word in words:
                    if word in text:
                        scores[sentiment] += 1.0
            
            return scores
            
        except Exception as e:
            self.logger.debug(f"Indian language analysis failed: {e}")
            return {"positive": 0.0, "negative": 0.0, "neutral": 0.0}
    
    def _apply_context_adjustment(self, text: str, context: str) -> float:
        """Apply context-specific sentiment adjustments"""
        try:
            adjustment = 0.0
            
            # Market-specific adjustments
            if context.lower() in ["nifty50", "sensex", "banknifty"]:
                # Look for market-specific indicators
                if any(word in text for word in ["index", "market", "stocks"]):
                    adjustment += 0.1
                
                # Look for technical terms
                if any(word in text for word in ["support", "resistance", "breakout", "breakdown"]):
                    adjustment += 0.15
            
            return adjustment
            
        except Exception as e:
            self.logger.debug(f"Context adjustment failed: {e}")
            return 0.0
    
    def _combine_sentiment_scores(self, textblob_result: Optional[Dict], 
                                 nltk_result: Optional[Dict], 
                                 pattern_result: Dict) -> Dict[str, Any]:
        """Combine sentiment scores from multiple sources"""
        try:
            # Initialize combined scores
            combined_scores = {
                "positive": 0.0,
                "negative": 0.0,
                "neutral": 0.0,
                "confidence": 0.0
            }
            
            # Add TextBlob scores
            if textblob_result:
                sentiment = textblob_result["sentiment"]
                confidence = textblob_result.get("confidence", 0.0)
                combined_scores[sentiment] += confidence * self.sentiment_weights["textblob"]
                combined_scores["confidence"] += confidence * self.sentiment_weights["textblob"]
            
            # Add NLTK scores
            if nltk_result:
                sentiment = nltk_result["sentiment"]
                confidence = nltk_result.get("confidence", 0.0)
                combined_scores[sentiment] += confidence * self.sentiment_weights["nltk"]
                combined_scores["confidence"] += confidence * self.sentiment_weights["nltk"]
            
            # Add pattern matching scores
            if pattern_result:
                sentiment = pattern_result["sentiment"]
                confidence = pattern_result.get("confidence", 0.0)
                combined_scores[sentiment] += confidence * self.sentiment_weights["pattern_matching"]
                combined_scores["confidence"] += confidence * self.sentiment_weights["pattern_matching"]
            
            # Determine final sentiment
            final_sentiment = max(combined_scores, key=lambda k: combined_scores[k] if k != "confidence" else 0)
            
            return {
                "sentiment": final_sentiment,
                "confidence": min(1.0, combined_scores["confidence"]),
                "positive_score": combined_scores["positive"],
                "negative_score": combined_scores["negative"],
                "neutral_score": combined_scores["neutral"]
            }
            
        except Exception as e:
            self.logger.debug(f"Score combination failed: {e}")
            return {"sentiment": "neutral", "confidence": 0.0, "positive_score": 0, "negative_score": 0, "neutral_score": 0}
    
    def _empty_sentiment_result(self) -> Dict[str, Any]:
        """Return empty sentiment analysis result"""
        return {
            "sentiment": "neutral",
            "confidence": 0.0,
            "positive_score": 0.0,
            "negative_score": 0.0,
            "neutral_score": 0.0,
            "analysis_timestamp": datetime.now().isoformat(),
            "language": "en",
            "context": None,
            "text_length": 0,
            "confidence_score": 0.0,
            "sentiment_sources": {"textblob": False, "nltk": False, "pattern_matching": False}
        }
    
    def get_sentiment_summary(self, texts: List[str], language: str = "en") -> Dict[str, Any]:
        """
        Get sentiment summary for multiple texts
        
        Args:
            texts: List of texts to analyze
            language: Language of the texts
            
        Returns:
            Summary of sentiment analysis
        """
        try:
            if not texts:
                return {"total_texts": 0, "sentiment_distribution": {}, "average_confidence": 0.0}
            
            sentiment_counts = {"positive": 0, "negative": 0, "neutral": 0}
            total_confidence = 0.0
            valid_analyses = 0
            
            for text in texts:
                analysis = self.analyze_sentiment(text, language)
                sentiment = analysis["sentiment"]
                confidence = analysis["confidence"]
                
                sentiment_counts[sentiment] += 1
                total_confidence += confidence
                valid_analyses += 1
            
            # Calculate percentages
            total = len(texts)
            sentiment_distribution = {
                sentiment: {"count": count, "percentage": (count / total) * 100}
                for sentiment, count in sentiment_counts.items()
            }
            
            average_confidence = total_confidence / max(valid_analyses, 1)
            
            return {
                "total_texts": total,
                "sentiment_distribution": sentiment_distribution,
                "average_confidence": average_confidence,
                "dominant_sentiment": max(sentiment_counts, key=sentiment_counts.get)
            }
            
        except Exception as e:
            self.logger.error(f"Error getting sentiment summary: {e}")
            return {"total_texts": 0, "sentiment_distribution": {}, "average_confidence": 0.0} 