"""
Trading signal generation for market intelligence

Combines multiple text features into composite trading signals with
confidence intervals for algorithmic trading applications.
"""

import logging
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import statistics

logger = logging.getLogger(__name__)

class SignalGenerator:
    """
    Advanced trading signal generation from market intelligence
    
    Features:
    - Composite signal generation from multiple features
    - Confidence interval calculation
    - Real-time signal updates
    - Market-specific signal weighting
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.SignalGenerator")
        
        # Signal configuration
        self.signal_weights = self._load_signal_weights()
        self.confidence_thresholds = self._load_confidence_thresholds()
        
        # Signal state
        self.signal_history = []
        self.current_signals = {}
        self.signal_cache = {}
        
        # Performance tracking
        self.signal_stats = {
            "signals_generated": 0,
            "high_confidence_signals": 0,
            "signal_updates": 0,
            "last_update": None
        }
        
        self.logger.info("SignalGenerator initialized")
    
    def _load_signal_weights(self) -> Dict[str, float]:
        """Load weights for different signal components"""
        return {
            "sentiment": 0.25,
            "market_sentiment": 0.30,
            "technical_indicators": 0.20,
            "engagement_metrics": 0.15,
            "temporal_factors": 0.10
        }
    
    def _load_confidence_thresholds(self) -> Dict[str, float]:
        """Load confidence thresholds for signal classification"""
        return {
            "very_high": 0.85,
            "high": 0.70,
            "medium": 0.50,
            "low": 0.30,
            "very_low": 0.15
        }
    
    def generate_trading_signal(self, tweet_data: Dict[str, Any], 
                               text_analysis: Dict[str, Any],
                               sentiment_analysis: Dict[str, Any],
                               market_context: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate comprehensive trading signal from tweet data and analysis
        
        Args:
            tweet_data: Raw tweet data
            text_analysis: Text analysis results
            sentiment_analysis: Sentiment analysis results
            market_context: Market context (e.g., "nifty50", "sensex")
            
        Returns:
            Dictionary with trading signal and confidence metrics
        """
        try:
            # Extract signal components
            sentiment_component = self._calculate_sentiment_component(sentiment_analysis)
            market_component = self._calculate_market_component(text_analysis, market_context)
            technical_component = self._calculate_technical_component(text_analysis)
            engagement_component = self._calculate_engagement_component(tweet_data)
            temporal_component = self._calculate_temporal_component(tweet_data)
            
            # Combine components into composite signal
            composite_signal = self._combine_signal_components(
                sentiment_component, market_component, technical_component,
                engagement_component, temporal_component
            )
            
            # Calculate confidence intervals
            confidence_intervals = self._calculate_confidence_intervals(composite_signal)
            
            # Generate signal metadata
            signal_metadata = self._generate_signal_metadata(
                tweet_data, text_analysis, sentiment_analysis
            )
            
            # Create final signal
            trading_signal = {
                "signal_id": self._generate_signal_id(),
                "timestamp": datetime.now().isoformat(),
                "tweet_id": tweet_data.get("tweet_id", "unknown"),
                "username": tweet_data.get("username", "unknown"),
                "market_context": market_context,
                "signal_type": composite_signal["signal_type"],
                "signal_strength": composite_signal["signal_strength"],
                "confidence_score": composite_signal["confidence_score"],
                "confidence_intervals": confidence_intervals,
                "signal_components": {
                    "sentiment": sentiment_component,
                    "market": market_component,
                    "technical": technical_component,
                    "engagement": engagement_component,
                    "temporal": temporal_component
                },
                "metadata": signal_metadata,
                "recommendation": self._generate_trading_recommendation(composite_signal)
            }
            
            # Update signal history and stats
            self._update_signal_history(trading_signal)
            
            return trading_signal
            
        except Exception as e:
            self.logger.error(f"Error generating trading signal: {e}")
            return self._empty_trading_signal()
    
    def _calculate_sentiment_component(self, sentiment_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate sentiment component of the trading signal"""
        try:
            sentiment = sentiment_analysis.get("sentiment", "neutral")
            confidence = sentiment_analysis.get("confidence", 0.0)
            
            # Convert sentiment to numerical score
            sentiment_scores = {
                "bullish": 1.0,
                "positive": 0.8,
                "neutral": 0.0,
                "negative": -0.8,
                "bearish": -1.0
            }
            
            sentiment_score = sentiment_scores.get(sentiment, 0.0)
            
            return {
                "sentiment": sentiment,
                "sentiment_score": sentiment_score,
                "confidence": confidence,
                "weighted_score": sentiment_score * confidence * self.signal_weights["sentiment"]
            }
            
        except Exception as e:
            self.logger.debug(f"Error calculating sentiment component: {e}")
            return {"sentiment": "neutral", "sentiment_score": 0.0, "confidence": 0.0, "weighted_score": 0.0}
    
    def _calculate_market_component(self, text_analysis: Dict[str, Any], 
                                  market_context: Optional[str]) -> Dict[str, Any]:
        """Calculate market sentiment component"""
        try:
            bullish_score = text_analysis.get("bullish_score", 0.0)
            bearish_score = text_analysis.get("bearish_score", 0.0)
            technical_score = text_analysis.get("technical_score", 0.0)
            fundamental_score = text_analysis.get("fundamental_score", 0.0)
            
            # Calculate overall market sentiment
            if bullish_score > bearish_score:
                market_sentiment = "bullish"
                market_score = bullish_score
            elif bearish_score > bullish_score:
                market_sentiment = "bearish"
                market_score = bearish_score
            else:
                market_sentiment = "neutral"
                market_score = 0.0
            
            # Context-specific adjustments
            context_multiplier = self._get_context_multiplier(market_context)
            
            return {
                "market_sentiment": market_sentiment,
                "market_score": market_score,
                "technical_score": technical_score,
                "fundamental_score": fundamental_score,
                "context_multiplier": context_multiplier,
                "weighted_score": market_score * context_multiplier * self.signal_weights["market_sentiment"]
            }
            
        except Exception as e:
            self.logger.debug(f"Error calculating market component: {e}")
            return {"market_sentiment": "neutral", "market_score": 0.0, "weighted_score": 0.0}
    
    def _calculate_technical_component(self, text_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate technical indicators component"""
        try:
            urgency_score = text_analysis.get("urgency_score", 0.0)
            volatility_indicator = text_analysis.get("volatility_indicator", 0.0)
            trend_strength = text_analysis.get("trend_strength", 0.0)
            intensity_score = text_analysis.get("intensity_score", 0.0)
            
            # Combine technical indicators
            technical_score = (urgency_score + volatility_indicator + trend_strength + intensity_score) / 4.0
            
            return {
                "urgency_score": urgency_score,
                "volatility_indicator": volatility_indicator,
                "trend_strength": trend_strength,
                "intensity_score": intensity_score,
                "technical_score": technical_score,
                "weighted_score": technical_score * self.signal_weights["technical_indicators"]
            }
            
        except Exception as e:
            self.logger.debug(f"Error calculating technical component: {e}")
            return {"technical_score": 0.0, "weighted_score": 0.0}
    
    def _calculate_engagement_component(self, tweet_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate engagement metrics component"""
        try:
            engagement_metrics = tweet_data.get("engagement_metrics", {})
            
            likes = engagement_metrics.get("likes", 0)
            retweets = engagement_metrics.get("retweets", 0)
            replies = engagement_metrics.get("replies", 0)
            quotes = engagement_metrics.get("quotes", 0)
            
            # Calculate engagement score (normalized)
            total_engagement = likes + retweets + replies + quotes
            
            # Normalize engagement (log scale to handle large numbers)
            if total_engagement > 0:
                engagement_score = min(1.0, np.log10(total_engagement + 1) / 4.0)  # Max around 10K engagement
            else:
                engagement_score = 0.0
            
            # Weight different engagement types
            weighted_engagement = (
                likes * 0.4 + retweets * 0.3 + replies * 0.2 + quotes * 0.1
            ) / max(total_engagement, 1)
            
            return {
                "total_engagement": total_engagement,
                "engagement_score": engagement_score,
                "weighted_engagement": weighted_engagement,
                "weighted_score": engagement_score * self.signal_weights["engagement_metrics"]
            }
            
        except Exception as e:
            self.logger.debug(f"Error calculating engagement component: {e}")
            return {"engagement_score": 0.0, "weighted_score": 0.0}
    
    def _calculate_temporal_component(self, tweet_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate temporal factors component"""
        try:
            timestamp = tweet_data.get("timestamp")
            if not timestamp:
                return {"temporal_score": 0.0, "weighted_score": 0.0}
            
            # Convert to datetime if string
            if isinstance(timestamp, str):
                try:
                    timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                except:
                    return {"temporal_score": 0.0, "weighted_score": 0.0}
            
            # Calculate time-based factors
            current_time = datetime.now()
            time_diff = current_time - timestamp
            
            # Recency score (newer tweets get higher scores)
            if time_diff.total_seconds() < 3600:  # Less than 1 hour
                recency_score = 1.0
            elif time_diff.total_seconds() < 86400:  # Less than 1 day
                recency_score = 0.7
            else:
                recency_score = 0.3
            
            # Market hours adjustment (if available)
            market_hours_score = self._calculate_market_hours_score(timestamp)
            
            # Combine temporal factors
            temporal_score = (recency_score + market_hours_score) / 2.0
            
            return {
                "recency_score": recency_score,
                "market_hours_score": market_hours_score,
                "temporal_score": temporal_score,
                "weighted_score": temporal_score * self.signal_weights["temporal_factors"]
            }
            
        except Exception as e:
            self.logger.debug(f"Error calculating temporal component: {e}")
            return {"temporal_score": 0.0, "weighted_score": 0.0}
    
    def _calculate_market_hours_score(self, timestamp: datetime) -> float:
        """Calculate market hours score (Indian market: 9:15 AM - 3:30 PM IST)"""
        try:
            # Convert to IST (UTC+5:30)
            ist_time = timestamp + timedelta(hours=5, minutes=30)
            
            hour = ist_time.hour
            minute = ist_time.minute
            
            # Market hours: 9:15 AM to 3:30 PM IST
            market_start = 9 * 60 + 15  # 9:15 AM in minutes
            market_end = 15 * 60 + 30   # 3:30 PM in minutes
            current_minutes = hour * 60 + minute
            
            if market_start <= current_minutes <= market_end:
                return 1.0  # During market hours
            elif 8 <= hour <= 17:
                return 0.5  # Near market hours
            else:
                return 0.2  # Outside market hours
                
        except Exception as e:
            self.logger.debug(f"Error calculating market hours score: {e}")
            return 0.5
    
    def _get_context_multiplier(self, market_context: Optional[str]) -> float:
        """Get context-specific multiplier for signal weighting"""
        if not market_context:
            return 1.0
        
        # Higher weight for major indices
        major_indices = ["nifty50", "sensex", "banknifty"]
        if market_context.lower() in major_indices:
            return 1.2
        
        # Medium weight for sector indices
        sector_indices = ["niftybank", "niftyit", "niftypharma", "niftyauto"]
        if market_context.lower() in sector_indices:
            return 1.0
        
        # Lower weight for individual stocks
        return 0.8
    
    def _combine_signal_components(self, sentiment_component: Dict, market_component: Dict,
                                  technical_component: Dict, engagement_component: Dict,
                                  temporal_component: Dict) -> Dict[str, Any]:
        """Combine all signal components into composite signal"""
        try:
            # Sum all weighted scores
            total_weighted_score = (
                sentiment_component["weighted_score"] +
                market_component["weighted_score"] +
                technical_component["weighted_score"] +
                engagement_component["weighted_score"] +
                temporal_component["weighted_score"]
            )
            
            # Determine signal type
            if total_weighted_score > 0.3:
                signal_type = "buy"
                signal_strength = min(1.0, total_weighted_score)
            elif total_weighted_score < -0.3:
                signal_type = "sell"
                signal_strength = min(1.0, abs(total_weighted_score))
            else:
                signal_type = "hold"
                signal_strength = 0.0
            
            # Calculate confidence score
            confidence_score = min(1.0, abs(total_weighted_score) * 1.5)
            
            return {
                "signal_type": signal_type,
                "signal_strength": signal_strength,
                "confidence_score": confidence_score,
                "total_weighted_score": total_weighted_score
            }
            
        except Exception as e:
            self.logger.debug(f"Error combining signal components: {e}")
            return {"signal_type": "hold", "signal_strength": 0.0, "confidence_score": 0.0, "total_weighted_score": 0.0}
    
    def _calculate_confidence_intervals(self, composite_signal: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate confidence intervals for the signal"""
        try:
            confidence_score = composite_signal["confidence_score"]
            
            # Calculate confidence intervals using statistical methods
            # For now, use simple thresholds
            confidence_level = "low"
            if confidence_score >= self.confidence_thresholds["very_high"]:
                confidence_level = "very_high"
            elif confidence_score >= self.confidence_thresholds["high"]:
                confidence_level = "high"
            elif confidence_score >= self.confidence_thresholds["medium"]:
                confidence_level = "medium"
            elif confidence_score >= self.confidence_thresholds["low"]:
                confidence_level = "low"
            else:
                confidence_level = "very_low"
            
            # Calculate margin of error (simplified)
            margin_of_error = (1.0 - confidence_score) * 0.5
            
            return {
                "confidence_level": confidence_level,
                "margin_of_error": margin_of_error,
                "lower_bound": max(0.0, confidence_score - margin_of_error),
                "upper_bound": min(1.0, confidence_score + margin_of_error)
            }
            
        except Exception as e:
            self.logger.debug(f"Error calculating confidence intervals: {e}")
            return {"confidence_level": "low", "margin_of_error": 0.5, "lower_bound": 0.0, "upper_bound": 1.0}
    
    def _generate_signal_metadata(self, tweet_data: Dict[str, Any], 
                                 text_analysis: Dict[str, Any],
                                 sentiment_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate metadata for the trading signal"""
        try:
            return {
                "hashtags": tweet_data.get("hashtags", []),
                "mentions": tweet_data.get("mentions", []),
                "language": tweet_data.get("language", "en"),
                "text_length": text_analysis.get("text_length", 0),
                "word_count": text_analysis.get("word_count", 0),
                "sentiment_sources": sentiment_analysis.get("sentiment_sources", {}),
                "analysis_methods": ["text_analysis", "sentiment_analysis", "signal_generation"]
            }
            
        except Exception as e:
            self.logger.debug(f"Error generating signal metadata: {e}")
            return {}
    
    def _generate_trading_recommendation(self, composite_signal: Dict[str, Any]) -> Dict[str, Any]:
        """Generate trading recommendation based on signal"""
        try:
            signal_type = composite_signal["signal_type"]
            confidence_score = composite_signal["confidence_score"]
            
            recommendations = {
                "buy": {
                    "action": "Consider buying",
                    "risk_level": "medium" if confidence_score > 0.7 else "high",
                    "timeframe": "short_term" if confidence_score > 0.8 else "medium_term"
                },
                "sell": {
                    "action": "Consider selling",
                    "risk_level": "medium" if confidence_score > 0.7 else "high",
                    "timeframe": "short_term" if confidence_score > 0.8 else "medium_term"
                },
                "hold": {
                    "action": "Hold current position",
                    "risk_level": "low",
                    "timeframe": "long_term"
                }
            }
            
            return recommendations.get(signal_type, recommendations["hold"])
            
        except Exception as e:
            self.logger.debug(f"Error generating trading recommendation: {e}")
            return {"action": "No recommendation", "risk_level": "unknown", "timeframe": "unknown"}
    
    def _generate_signal_id(self) -> str:
        """Generate unique signal ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        return f"signal_{timestamp}"
    
    def _update_signal_history(self, trading_signal: Dict[str, Any]):
        """Update signal history and statistics"""
        try:
            # Add to history
            self.signal_history.append(trading_signal)
            
            # Keep only recent signals (last 1000)
            if len(self.signal_history) > 1000:
                self.signal_history = self.signal_history[-1000:]
            
            # Update current signals
            signal_key = f"{trading_signal['market_context']}_{trading_signal['signal_type']}"
            self.current_signals[signal_key] = trading_signal
            
            # Update statistics
            self.signal_stats["signals_generated"] += 1
            if trading_signal["confidence_score"] > 0.7:
                self.signal_stats["high_confidence_signals"] += 1
            self.signal_stats["signal_updates"] += 1
            self.signal_stats["last_update"] = datetime.now()
            
        except Exception as e:
            self.logger.debug(f"Error updating signal history: {e}")
    
    def _empty_trading_signal(self) -> Dict[str, Any]:
        """Return empty trading signal"""
        return {
            "signal_id": "empty",
            "timestamp": datetime.now().isoformat(),
            "signal_type": "hold",
            "signal_strength": 0.0,
            "confidence_score": 0.0,
            "confidence_intervals": {"confidence_level": "very_low", "margin_of_error": 1.0},
            "recommendation": {"action": "No recommendation", "risk_level": "unknown", "timeframe": "unknown"}
        }
    
    def get_signal_summary(self, market_context: Optional[str] = None, 
                          time_window: Optional[timedelta] = None) -> Dict[str, Any]:
        """Get summary of generated signals"""
        try:
            if not time_window:
                time_window = timedelta(hours=24)
            
            cutoff_time = datetime.now() - time_window
            
            # Filter signals by time and context
            relevant_signals = [
                signal for signal in self.signal_history
                if datetime.fromisoformat(signal["timestamp"]) > cutoff_time
                and (market_context is None or signal["market_context"] == market_context)
            ]
            
            if not relevant_signals:
                return {"total_signals": 0, "signal_distribution": {}, "average_confidence": 0.0}
            
            # Calculate statistics
            signal_types = [signal["signal_type"] for signal in relevant_signals]
            signal_distribution = Counter(signal_types)
            
            confidence_scores = [signal["confidence_score"] for signal in relevant_signals]
            average_confidence = statistics.mean(confidence_scores)
            
            return {
                "total_signals": len(relevant_signals),
                "signal_distribution": dict(signal_distribution),
                "average_confidence": average_confidence,
                "time_window": str(time_window),
                "market_context": market_context
            }
            
        except Exception as e:
            self.logger.error(f"Error getting signal summary: {e}")
            return {"total_signals": 0, "signal_distribution": {}, "average_confidence": 0.0}
    
    def get_signal_stats(self) -> Dict[str, Any]:
        """Get signal generation statistics"""
        return self.signal_stats.copy() 