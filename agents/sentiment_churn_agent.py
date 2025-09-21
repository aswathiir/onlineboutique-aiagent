import asyncio
import time
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
import google.generativeai as genai
import requests
import json
from typing import Dict, List, Any
from dataclasses import dataclass
import threading
import queue

app = Flask(__name__)
genai.configure(api_key="your-gemini-api-key")

@dataclass
class UserSession:
    user_id: str
    start_time: datetime
    interactions: List[Dict[str, Any]]
    sentiment_scores: List[float]
    churn_indicators: List[str]
    current_sentiment: str
    churn_risk_score: float

class SentimentChurnAgent:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.active_sessions: Dict[str, UserSession] = {}
        self.intervention_queue = queue.Queue()
        self.a2a_coordinator = "http://a2a-coordinator-service:8080"
        
        # Start background monitoring
        threading.Thread(target=self._background_monitor, daemon=True).start()
        
    async def analyze_user_interaction(self, interaction_data: Dict[str, Any]) -> Dict[str, Any]:
        user_id = interaction_data.get('user_id', 'anonymous')
        interaction_type = interaction_data.get('type', 'unknown')
        content = interaction_data.get('content', '')
        timestamp = datetime.now()
        
        # Get or create session
        if user_id not in self.active_sessions:
            self.active_sessions[user_id] = UserSession(
                user_id=user_id,
                start_time=timestamp,
                interactions=[],
                sentiment_scores=[],
                churn_indicators=[],
                current_sentiment='neutral',
                churn_risk_score=0.0
            )
        
        session = self.active_sessions[user_id]
        
        # Analyze sentiment
        sentiment_analysis = await self._analyze_sentiment(content, interaction_type)
        
        # Update session
        session.interactions.append({
            'type': interaction_type,
            'content': content,
            'timestamp': timestamp.isoformat(),
            'sentiment': sentiment_analysis
        })
        
        session.sentiment_scores.append(sentiment_analysis['score'])
        session.current_sentiment = sentiment_analysis['category']
        
        # Assess churn risk
        churn_assessment = await self._assess_churn_risk(session)
        session.churn_risk_score = churn_assessment['risk_score']
        session.churn_indicators = churn_assessment['indicators']
        
        # Check if intervention needed
        intervention = await self._check_intervention_needed(session)
        
        return {
            'user_id': user_id,
            'sentiment_analysis': sentiment_analysis,
            'churn_assessment': churn_assessment,
            'intervention': intervention,
            'session_summary': {
                'duration_minutes': (timestamp - session.start_time).total_seconds() / 60,
                'interaction_count': len(session.interactions),
                'average_sentiment': sum(session.sentiment_scores) / len(session.sentiment_scores) if session.sentiment_scores else 0
            }
        }
    
    async def _analyze_sentiment(self, content: str, interaction_type: str) -> Dict[str, Any]:
        try:
            prompt = f"""
            Analyze the sentiment and emotional state of this customer interaction:
            
            Type: {interaction_type}
            Content: "{content}"
            
            Determine:
            1. Sentiment (positive, negative, neutral)
            2. Emotion (frustrated, confused, excited, hesitant, satisfied)
            3. Urgency level (low, medium, high)
            4. Confidence in purchase intent (0-1 scale)
            
            Respond with specific emotions and confidence scores.
            """
            
            response = self.model.generate_content(prompt)
            
            # Extract sentiment indicators
            sentiment_score = self._extract_sentiment_score(response.text)
            emotion = self._extract_primary_emotion(response.text)
            urgency = self._extract_urgency_level(response.text)
            
            return {
                'category': 'positive' if sentiment_score > 0.3 else 'negative' if sentiment_score < -0.3 else 'neutral',
                'score': sentiment_score,
                'emotion': emotion,
                'urgency': urgency,
                'ai_analysis': response.text[:200]
            }
            
        except Exception as e:
            return {
                'category': 'neutral',
                'score': 0.0,
                'emotion': 'unknown',
                'urgency': 'low',
                'error': str(e)
            }
    
    async def _assess_churn_risk(self, session: UserSession) -> Dict[str, Any]:
        risk_score = 0.0
        indicators = []
        
        # Time-based indicators
        session_duration = (datetime.now() - session.start_time).total_seconds() / 60
        if session_duration > 10 and len(session.interactions) < 3:
            risk_score += 0.3
            indicators.append('low_engagement')
        
        # Sentiment-based indicators
        recent_sentiments = session.sentiment_scores[-3:] if len(session.sentiment_scores) >= 3 else session.sentiment_scores
        if recent_sentiments and all(score < -0.2 for score in recent_sentiments):
            risk_score += 0.4
            indicators.append('negative_sentiment_trend')
        
        # Behavioral indicators
        recent_interactions = session.interactions[-5:]
        search_count = sum(1 for i in recent_interactions if i['type'] == 'search')
        if search_count > 3:
            risk_score += 0.2
            indicators.append('excessive_searching')
        
        # Cart abandonment indicators
        cart_actions = [i for i in recent_interactions if 'cart' in i.get('content', '').lower()]
        if len(cart_actions) > 0 and session_duration > 5:
            risk_score += 0.3
            indicators.append('cart_hesitation')
        
        return {
            'risk_score': min(risk_score, 1.0),
            'risk_level': 'low' if risk_score < 0.3 else 'medium' if risk_score < 0.6 else 'high',
            'indicators': indicators,
            'recommended_interventions': self._get_intervention_strategies(indicators)
        }
    
    async def _check_intervention_needed(self, session: UserSession) -> Dict[str, Any]:
        if session.churn_risk_score > 0.6:
            # High risk - immediate intervention
            return await self._trigger_proactive_intervention(session, 'high_churn_risk')
        elif session.current_sentiment == 'negative' and len(session.interactions) > 3:
            # Negative sentiment - supportive intervention
            return await self._trigger_proactive_intervention(session, 'negative_sentiment')
        elif session.churn_risk_score > 0.4:
            # Medium risk - gentle nudge
            return await self._trigger_proactive_intervention(session, 'medium_churn_risk')
        
        return {'intervention_needed': False}
    
    async def _trigger_proactive_intervention(self, session: UserSession, trigger_reason: str) -> Dict[str, Any]:
        interventions = {
            'high_churn_risk': {
                'type': 'urgent_assistance',
                'message': "I noticed you might need some help! I'm here to assist with any questions about our products or your order.",
                'actions': ['offer_chat', 'show_guarantees', 'provide_discount']
            },
            'negative_sentiment': {
                'type': 'empathetic_support',
                'message': "I understand shopping decisions can be tough. Would you like me to help you find exactly what you're looking for?",
                'actions': ['offer_personalized_help', 'show_reviews', 'suggest_alternatives']
            },
            'medium_churn_risk': {
                'type': 'gentle_nudge',
                'message': "Just so you know - items in your cart are popular and we have a 30-day return policy!",
                'actions': ['show_social_proof', 'highlight_guarantees']
            }
        }
        
        intervention = interventions.get(trigger_reason, interventions['medium_churn_risk'])
        
        # Log intervention
        self.intervention_queue.put({
            'user_id': session.user_id,
            'timestamp': datetime.now().isoformat(),
            'trigger_reason': trigger_reason,
            'intervention': intervention
        })
        
        return {
            'intervention_needed': True,
            'intervention_type': intervention['type'],
            'message': intervention['message'],
            'suggested_actions': intervention['actions'],
            'trigger_reason': trigger_reason
        }
    
    def _extract_sentiment_score(self, analysis_text: str) -> float:
        # Simple keyword-based sentiment scoring
        positive_words = ['happy', 'satisfied', 'excited', 'pleased', 'good', 'great', 'excellent']
        negative_words = ['frustrated', 'angry', 'disappointed', 'confused', 'bad', 'terrible', 'awful']
        
        text_lower = analysis_text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count + negative_count == 0:
            return 0.0
        
        return (positive_count - negative_count) / (positive_count + negative_count)
    
    def _extract_primary_emotion(self, analysis_text: str) -> str:
        emotions = ['frustrated', 'confused', 'excited', 'hesitant', 'satisfied', 'neutral']
        text_lower = analysis_text.lower()
        
        for emotion in emotions:
            if emotion in text_lower:
                return emotion
        
        return 'neutral'
    
    def _extract_urgency_level(self, analysis_text: str) -> str:
        if any(word in analysis_text.lower() for word in ['urgent', 'immediately', 'now', 'quickly']):
            return 'high'
        elif any(word in analysis_text.lower() for word in ['soon', 'later today', 'this week']):
            return 'medium'
        else:
            return 'low'
    
    def _get_intervention_strategies(self, indicators: List[str]) -> List[str]:
        strategies = []
        
        if 'low_engagement' in indicators:
            strategies.extend(['offer_guided_tour', 'show_popular_items'])
        if 'negative_sentiment_trend' in indicators:
            strategies.extend(['provide_reassurance', 'offer_human_support'])
        if 'excessive_searching' in indicators:
            strategies.extend(['suggest_filters', 'offer_personal_shopper'])
        if 'cart_hesitation' in indicators:
            strategies.extend(['show_guarantees', 'provide_social_proof'])
        
        return strategies
    
    def _background_monitor(self):
        """Background thread to monitor sessions and trigger interventions"""
        while True:
            try:
                # Clean up old sessions
                cutoff_time = datetime.now() - timedelta(hours=2)
                self.active_sessions = {
                    uid: session for uid, session in self.active_sessions.items()
                    if session.start_time > cutoff_time
                }
                
                # Process intervention queue
                while not self.intervention_queue.empty():
                    intervention = self.intervention_queue.get()
                    # Here you would send the intervention to the user interface
                    # For demo purposes, we'll just log it
                    print(f"Intervention triggered: {intervention}")
                
                time.sleep(10)  # Check every 10 seconds
                
            except Exception as e:
                print(f"Background monitor error: {e}")
                time.sleep(30)

sentiment_agent = SentimentChurnAgent()

@app.route('/process', methods=['POST'])
def process_request():
    try:
        data = request.json
        action = data.get('action')
        payload = data.get('payload', {})
        
        if action == 'analyze_interaction':
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(sentiment_agent.analyze_user_interaction(payload))
            
            return jsonify({
                'success': True,
                'data': result,
                'agent': 'sentiment_churn_agent'
            })
        else:
            return jsonify({'error': 'Unknown action'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'agent': 'sentiment_churn_agent'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
