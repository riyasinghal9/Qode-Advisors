"""
Market insights and intelligence generation

Provides comprehensive market analysis, trend detection, and insights
from collected market intelligence data for algorithmic trading.
"""

import logging
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import statistics

logger = logging.getLogger(__name__)

class MarketInsights:
    """
    Comprehensive market insights generation from market intelligence
    
    Features:
    - Trend analysis and pattern detection
    - Market sentiment aggregation
    - Risk assessment and volatility analysis
    - Real-time market intelligence
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.MarketInsights")
        
        # Analysis configuration
        self.analysis_windows = [1, 4, 24, 168]  # Hours: 1h, 4h, 24h, 1 week
        self.trend_thresholds = {
            "strong": 0.7,
            "moderate": 0.5,
            "weak": 0.3
        }
        
        # Analysis state
        self.insight_history = []
        self.current_insights = {}
        self.market_trends = {}
        
        # Performance tracking
        self.insight_stats = {
            "insights_generated": 0,
            "trends_detected": 0,
            "risk_alerts": 0,
            "last_update": None
        }
        
        self.logger.info("MarketInsights initialized")
    
    def generate_market_insights(self, tweets_data: List[Dict[str, Any]], 
                               text_analyses: List[Dict[str, Any]],
                               sentiment_analyses: List[Dict[str, Any]],
                               trading_signals: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate comprehensive market insights from all data sources
        
        Args:
            tweets_data: List of tweet data
            text_analyses: List of text analysis results
            sentiment_analyses: List of sentiment analysis results
            trading_signals: List of trading signals
            
        Returns:
            Dictionary with comprehensive market insights
        """
        try:
            if not tweets_data:
                return self._empty_market_insights()
            
            # Generate different types of insights
            sentiment_insights = self._analyze_sentiment_trends(sentiment_analyses)
            market_trends = self._analyze_market_trends(text_analyses)
            signal_insights = self._analyze_signal_patterns(trading_signals)
            risk_assessment = self._assess_market_risk(tweets_data, sentiment_analyses)
            volatility_analysis = self._analyze_volatility(text_analyses, trading_signals)
            
            # Combine insights
            comprehensive_insights = {
                "insight_id": self._generate_insight_id(),
                "timestamp": datetime.now().isoformat(),
                "analysis_period": "24h",
                "data_sources": {
                    "tweets_analyzed": len(tweets_data),
                    "text_analyses": len(text_analyses),
                    "sentiment_analyses": len(sentiment_analyses),
                    "trading_signals": len(trading_signals)
                },
                "sentiment_insights": sentiment_insights,
                "market_trends": market_trends,
                "signal_insights": signal_insights,
                "risk_assessment": risk_assessment,
                "volatility_analysis": volatility_analysis,
                "market_summary": self._generate_market_summary(
                    sentiment_insights, market_trends, signal_insights, risk_assessment
                ),
                "recommendations": self._generate_market_recommendations(
                    sentiment_insights, market_trends, signal_insights, risk_assessment
                )
            }
            
            # Update insight history
            self._update_insight_history(comprehensive_insights)
            
            return comprehensive_insights
            
        except Exception as e:
            self.logger.error(f"Error generating market insights: {e}")
            return self._empty_market_insights()
    
    def _analyze_sentiment_trends(self, sentiment_analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze sentiment trends over time"""
        try:
            if not sentiment_analyses:
                return {"trend": "neutral", "confidence": 0.0, "changes": []}
            
            # Group by time windows
            current_time = datetime.now()
            sentiment_by_window = defaultdict(list)
            
            for analysis in sentiment_analyses:
                timestamp = analysis.get("analysis_timestamp")
                if timestamp:
                    try:
                        analysis_time = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                        hours_ago = (current_time - analysis_time).total_seconds() / 3600
                        
                        # Assign to appropriate window
                        for window in self.analysis_windows:
                            if hours_ago <= window:
                                sentiment_by_window[window].append(analysis)
                                break
                    except:
                        continue
            
            # Analyze trends for each window
            window_trends = {}
            for window, analyses in sentiment_by_window.items():
                if analyses:
                    trend = self._calculate_sentiment_trend(analyses)
                    window_trends[f"{window}h"] = trend
            
            # Overall trend
            overall_trend = self._calculate_overall_sentiment_trend(sentiment_analyses)
            
            return {
                "overall_trend": overall_trend["trend"],
                "overall_confidence": overall_trend["confidence"],
                "window_trends": window_trends,
                "sentiment_distribution": self._get_sentiment_distribution(sentiment_analyses)
            }
            
        except Exception as e:
            self.logger.debug(f"Error analyzing sentiment trends: {e}")
            return {"trend": "neutral", "confidence": 0.0, "changes": []}
    
    def _analyze_market_trends(self, text_analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze market-specific trends"""
        try:
            if not text_analyses:
                return {"bullish_trend": 0.0, "bearish_trend": 0.0, "technical_trend": 0.0}
            
            # Aggregate market scores
            bullish_scores = [analysis.get("bullish_score", 0.0) for analysis in text_analyses]
            bearish_scores = [analysis.get("bearish_score", 0.0) for analysis in text_analyses]
            technical_scores = [analysis.get("technical_score", 0.0) for analysis in text_analyses]
            fundamental_scores = [analysis.get("fundamental_score", 0.0) for analysis in text_analyses]
            
            # Calculate trends
            bullish_trend = np.mean(bullish_scores) if bullish_scores else 0.0
            bearish_trend = np.mean(bearish_scores) if bearish_scores else 0.0
            technical_trend = np.mean(technical_scores) if technical_scores else 0.0
            fundamental_trend = np.mean(fundamental_scores) if fundamental_scores else 0.0
            
            # Determine dominant trend
            if bullish_trend > bearish_trend and bullish_trend > 0.3:
                dominant_trend = "bullish"
                trend_strength = bullish_trend
            elif bearish_trend > bullish_trend and bearish_trend > 0.3:
                dominant_trend = "bearish"
                trend_strength = bearish_trend
            else:
                dominant_trend = "neutral"
                trend_strength = 0.0
            
            return {
                "bullish_trend": bullish_trend,
                "bearish_trend": bearish_trend,
                "technical_trend": technical_trend,
                "fundamental_trend": fundamental_trend,
                "dominant_trend": dominant_trend,
                "trend_strength": trend_strength,
                "trend_confidence": min(1.0, trend_strength * 2)
            }
            
        except Exception as e:
            self.logger.debug(f"Error analyzing market trends: {e}")
            return {"bullish_trend": 0.0, "bearish_trend": 0.0, "technical_trend": 0.0}
    
    def _analyze_signal_patterns(self, trading_signals: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze patterns in trading signals"""
        try:
            if not trading_signals:
                return {"signal_distribution": {}, "confidence_trends": [], "recommendations": []}
            
            # Signal distribution
            signal_types = [signal.get("signal_type", "hold") for signal in trading_signals]
            signal_distribution = Counter(signal_types)
            
            # Confidence trends
            confidence_scores = [signal.get("confidence_score", 0.0) for signal in trading_signals]
            avg_confidence = np.mean(confidence_scores) if confidence_scores else 0.0
            
            # High confidence signals
            high_confidence_signals = [s for s in trading_signals if s.get("confidence_score", 0.0) > 0.7]
            
            # Signal recommendations
            recommendations = []
            for signal in high_confidence_signals:
                if signal.get("confidence_score", 0.0) > 0.8:
                    recommendations.append({
                        "signal_type": signal.get("signal_type", "hold"),
                        "confidence": signal.get("confidence_score", 0.0),
                        "market_context": signal.get("market_context", "unknown"),
                        "timestamp": signal.get("timestamp", "")
                    })
            
            return {
                "signal_distribution": dict(signal_distribution),
                "average_confidence": avg_confidence,
                "high_confidence_count": len(high_confidence_signals),
                "recommendations": recommendations[:5],  # Top 5 recommendations
                "signal_volume": len(trading_signals)
            }
            
        except Exception as e:
            self.logger.debug(f"Error analyzing signal patterns: {e}")
            return {"signal_distribution": {}, "confidence_trends": [], "recommendations": []}
    
    def _assess_market_risk(self, tweets_data: List[Dict[str, Any]], 
                           sentiment_analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Assess overall market risk"""
        try:
            if not tweets_data or not sentiment_analyses:
                return {"risk_level": "unknown", "risk_score": 0.0, "risk_factors": []}
            
            risk_factors = []
            risk_score = 0.0
            
            # Sentiment-based risk
            negative_sentiments = [s for s in sentiment_analyses if s.get("sentiment") in ["negative", "bearish"]]
            negative_ratio = len(negative_sentiments) / len(sentiment_analyses) if sentiment_analyses else 0.0
            
            if negative_ratio > 0.6:
                risk_factors.append("High negative sentiment")
                risk_score += 0.3
            elif negative_ratio > 0.4:
                risk_factors.append("Moderate negative sentiment")
                risk_score += 0.2
            
            # Volume-based risk
            total_engagement = sum(
                sum(tweet.get("engagement_metrics", {}).values())
                for tweet in tweets_data
            )
            
            if total_engagement > 10000:
                risk_factors.append("High market activity")
                risk_score += 0.2
            elif total_engagement < 1000:
                risk_factors.append("Low market activity")
                risk_score += 0.1
            
            # Volatility indicators
            volatility_indicators = [
                analysis.get("volatility_indicator", 0.0)
                for analysis in sentiment_analyses
                if "volatility_indicator" in analysis
            ]
            
            if volatility_indicators:
                avg_volatility = np.mean(volatility_indicators)
                if avg_volatility > 0.5:
                    risk_factors.append("High volatility indicators")
                    risk_score += 0.3
                elif avg_volatility > 0.3:
                    risk_factors.append("Moderate volatility indicators")
                    risk_score += 0.2
            
            # Determine risk level
            if risk_score > 0.7:
                risk_level = "high"
            elif risk_score > 0.4:
                risk_level = "medium"
            elif risk_score > 0.2:
                risk_level = "low"
            else:
                risk_level = "very_low"
            
            return {
                "risk_level": risk_level,
                "risk_score": min(1.0, risk_score),
                "risk_factors": risk_factors,
                "negative_sentiment_ratio": negative_ratio,
                "market_activity_level": "high" if total_engagement > 10000 else "medium" if total_engagement > 1000 else "low"
            }
            
        except Exception as e:
            self.logger.debug(f"Error assessing market risk: {e}")
            return {"risk_level": "unknown", "risk_score": 0.0, "risk_factors": []}
    
    def _analyze_volatility(self, text_analyses: List[Dict[str, Any]], 
                           trading_signals: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze market volatility indicators"""
        try:
            if not text_analyses:
                return {"volatility_level": "unknown", "volatility_score": 0.0, "indicators": []}
            
            # Extract volatility indicators
            volatility_scores = [analysis.get("volatility_indicator", 0.0) for analysis in text_analyses]
            urgency_scores = [analysis.get("urgency_score", 0.0) for analysis in text_analyses]
            intensity_scores = [analysis.get("intensity_score", 0.0) for analysis in text_analyses]
            
            # Calculate volatility metrics
            avg_volatility = np.mean(volatility_scores) if volatility_scores else 0.0
            avg_urgency = np.mean(urgency_scores) if urgency_scores else 0.0
            avg_intensity = np.mean(intensity_scores) if intensity_scores else 0.0
            
            # Signal volatility
            signal_volatility = 0.0
            if trading_signals:
                signal_types = [s.get("signal_type", "hold") for s in trading_signals]
                signal_changes = sum(1 for i in range(1, len(signal_types)) 
                                   if signal_types[i] != signal_types[i-1])
                signal_volatility = signal_changes / max(len(signal_types) - 1, 1)
            
            # Overall volatility score
            overall_volatility = (avg_volatility + avg_urgency + avg_intensity + signal_volatility) / 4.0
            
            # Determine volatility level
            if overall_volatility > 0.6:
                volatility_level = "high"
            elif overall_volatility > 0.4:
                volatility_level = "medium"
            elif overall_volatility > 0.2:
                volatility_level = "low"
            else:
                volatility_level = "very_low"
            
            return {
                "volatility_level": volatility_level,
                "volatility_score": overall_volatility,
                "indicators": {
                    "text_volatility": avg_volatility,
                    "urgency_level": avg_urgency,
                    "intensity_level": avg_intensity,
                    "signal_volatility": signal_volatility
                }
            }
            
        except Exception as e:
            self.logger.debug(f"Error analyzing volatility: {e}")
            return {"volatility_level": "unknown", "volatility_score": 0.0, "indicators": []}
    
    def _calculate_sentiment_trend(self, analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate sentiment trend for a group of analyses"""
        try:
            if not analyses:
                return {"trend": "neutral", "confidence": 0.0}
            
            # Count sentiments
            sentiment_counts = Counter(analysis.get("sentiment", "neutral") for analysis in analyses)
            
            # Determine dominant sentiment
            if sentiment_counts:
                dominant_sentiment = sentiment_counts.most_common(1)[0][0]
                confidence = sentiment_counts[dominant_sentiment] / len(analyses)
            else:
                dominant_sentiment = "neutral"
                confidence = 0.0
            
            return {
                "trend": dominant_sentiment,
                "confidence": confidence,
                "distribution": dict(sentiment_counts)
            }
            
        except Exception as e:
            self.logger.debug(f"Error calculating sentiment trend: {e}")
            return {"trend": "neutral", "confidence": 0.0}
    
    def _calculate_overall_sentiment_trend(self, analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate overall sentiment trend"""
        return self._calculate_sentiment_trend(analyses)
    
    def _get_sentiment_distribution(self, analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get sentiment distribution statistics"""
        try:
            if not analyses:
                return {"total": 0, "distribution": {}}
            
            sentiment_counts = Counter(analysis.get("sentiment", "neutral") for analysis in analyses)
            total = len(analyses)
            
            distribution = {
                sentiment: {
                    "count": count,
                    "percentage": (count / total) * 100
                }
                for sentiment, count in sentiment_counts.items()
            }
            
            return {
                "total": total,
                "distribution": distribution
            }
            
        except Exception as e:
            self.logger.debug(f"Error getting sentiment distribution: {e}")
            return {"total": 0, "distribution": {}}
    
    def _generate_market_summary(self, sentiment_insights: Dict, market_trends: Dict,
                               signal_insights: Dict, risk_assessment: Dict) -> Dict[str, Any]:
        """Generate overall market summary"""
        try:
            # Overall market sentiment
            overall_sentiment = sentiment_insights.get("overall_trend", "neutral")
            
            # Market direction
            market_direction = market_trends.get("dominant_trend", "neutral")
            
            # Risk assessment
            risk_level = risk_assessment.get("risk_level", "unknown")
            
            # Signal activity
            signal_activity = "high" if signal_insights.get("signal_volume", 0) > 50 else "medium" if signal_insights.get("signal_volume", 0) > 20 else "low"
            
            # Market condition
            if overall_sentiment == "bullish" and market_direction == "bullish" and risk_level == "low":
                market_condition = "bullish"
            elif overall_sentiment == "bearish" and market_direction == "bearish" and risk_level == "high":
                market_condition = "bearish"
            else:
                market_condition = "mixed"
            
            return {
                "market_condition": market_condition,
                "overall_sentiment": overall_sentiment,
                "market_direction": market_direction,
                "risk_level": risk_level,
                "signal_activity": signal_activity,
                "summary_timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.debug(f"Error generating market summary: {e}")
            return {"market_condition": "unknown", "overall_sentiment": "neutral"}
    
    def _generate_market_recommendations(self, sentiment_insights: Dict, market_trends: Dict,
                                       signal_insights: Dict, risk_assessment: Dict) -> List[Dict[str, Any]]:
        """Generate market recommendations"""
        try:
            recommendations = []
            
            # Sentiment-based recommendations
            overall_sentiment = sentiment_insights.get("overall_trend", "neutral")
            if overall_sentiment == "bullish":
                recommendations.append({
                    "type": "sentiment",
                    "recommendation": "Positive market sentiment detected",
                    "action": "Consider bullish positions with proper risk management",
                    "confidence": sentiment_insights.get("overall_confidence", 0.0)
                })
            elif overall_sentiment == "bearish":
                recommendations.append({
                    "type": "sentiment",
                    "recommendation": "Negative market sentiment detected",
                    "action": "Consider defensive positions or short opportunities",
                    "confidence": sentiment_insights.get("overall_confidence", 0.0)
                })
            
            # Risk-based recommendations
            risk_level = risk_assessment.get("risk_level", "unknown")
            if risk_level == "high":
                recommendations.append({
                    "type": "risk",
                    "recommendation": "High market risk detected",
                    "action": "Reduce position sizes and increase stop losses",
                    "confidence": 0.8
                })
            
            # Signal-based recommendations
            high_confidence_signals = signal_insights.get("high_confidence_count", 0)
            if high_confidence_signals > 10:
                recommendations.append({
                    "type": "signals",
                    "recommendation": "High volume of confident trading signals",
                    "action": "Monitor signal patterns for entry/exit opportunities",
                    "confidence": 0.7
                })
            
            return recommendations
            
        except Exception as e:
            self.logger.debug(f"Error generating market recommendations: {e}")
            return []
    
    def _generate_insight_id(self) -> str:
        """Generate unique insight ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        return f"insight_{timestamp}"
    
    def _update_insight_history(self, insights: Dict[str, Any]):
        """Update insight history and statistics"""
        try:
            # Add to history
            self.insight_history.append(insights)
            
            # Keep only recent insights (last 100)
            if len(self.insight_history) > 100:
                self.insight_history = self.insight_history[-100:]
            
            # Update statistics
            self.insight_stats["insights_generated"] += 1
            self.insight_stats["last_update"] = datetime.now()
            
            # Update current insights
            self.current_insights = insights
            
        except Exception as e:
            self.logger.debug(f"Error updating insight history: {e}")
    
    def _empty_market_insights(self) -> Dict[str, Any]:
        """Return empty market insights"""
        return {
            "insight_id": "empty",
            "timestamp": datetime.now().isoformat(),
            "analysis_period": "24h",
            "data_sources": {"tweets_analyzed": 0, "text_analyses": 0, "sentiment_analyses": 0, "trading_signals": 0},
            "sentiment_insights": {"trend": "neutral", "confidence": 0.0},
            "market_trends": {"bullish_trend": 0.0, "bearish_trend": 0.0, "technical_trend": 0.0},
            "signal_insights": {"signal_distribution": {}, "recommendations": []},
            "risk_assessment": {"risk_level": "unknown", "risk_score": 0.0},
            "volatility_analysis": {"volatility_level": "unknown", "volatility_score": 0.0},
            "market_summary": {"market_condition": "unknown", "overall_sentiment": "neutral"},
            "recommendations": []
        }
    
    def get_insight_summary(self, time_window: Optional[timedelta] = None) -> Dict[str, Any]:
        """Get summary of generated insights"""
        try:
            if not time_window:
                time_window = timedelta(hours=24)
            
            cutoff_time = datetime.now() - time_window
            
            # Filter insights by time
            relevant_insights = [
                insight for insight in self.insight_history
                if datetime.fromisoformat(insight["timestamp"]) > cutoff_time
            ]
            
            if not relevant_insights:
                return {"total_insights": 0, "market_conditions": {}, "risk_levels": {}}
            
            # Analyze patterns
            market_conditions = Counter(insight.get("market_summary", {}).get("market_condition", "unknown") 
                                      for insight in relevant_insights)
            risk_levels = Counter(insight.get("risk_assessment", {}).get("risk_level", "unknown") 
                                for insight in relevant_insights)
            
            return {
                "total_insights": len(relevant_insights),
                "market_conditions": dict(market_conditions),
                "risk_levels": dict(risk_levels),
                "time_window": str(time_window)
            }
            
        except Exception as e:
            self.logger.error(f"Error getting insight summary: {e}")
            return {"total_insights": 0, "market_conditions": {}, "risk_levels": {}}
    
    def get_insight_stats(self) -> Dict[str, Any]:
        """Get insight generation statistics"""
        return self.insight_stats.copy() 