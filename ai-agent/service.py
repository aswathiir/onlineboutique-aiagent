import os
import asyncio
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import logging

from flask import Flask, request, jsonify
import google.generativeai as genai
from concurrent.futures import ThreadPoolExecutor
import requests

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

genai.configure(api_key=os.getenv('GEMINI_API_KEY'))

@dataclass
class ProcessingResult:
    success: bool
    data: Dict[str, Any]
    processing_time: float
    confidence_score: float
    fallback_used: bool = False

class AIAgentService:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.executor = ThreadPoolExecutor(max_workers=4)
        
    def process_request(self, action: str, payload: Dict[str, Any]) -> ProcessingResult:
        start_time = datetime.now()
        
        try:
            if action == "enhance_search":
                result = self._enhance_search(payload)
            elif action == "optimize_cart":
                result = self._optimize_cart(payload)
            elif action == "enhance_recommendations":
                result = self._enhance_recommendations(payload)
            else:
                raise ValueError(f"Unknown action: {action}")
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return ProcessingResult(
                success=True,
                data=result,
                processing_time=processing_time,
                confidence_score=0.85
            )
            
        except Exception as e:
            logger.error(f"Processing failed for action {action}: {e}")
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return ProcessingResult(
                success=False,
                data=self._get_fallback_response(action, payload),
                processing_time=processing_time,
                confidence_score=0.0,
                fallback_used=True
            )
    
    def _enhance_search(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        query = payload.get('query', '')
        products = payload.get('products', [])
        
        if not query or not products:
            return {"enhanced_results": products, "improvements": []}
        
        prompt = f"""
        Search query: "{query}"
        Available products: {len(products)} items
        
        Analyze the search intent and rank products by relevance.
        Focus on matching user intent rather than just keywords.
        """
        
        try:
            response = self.model.generate_content(prompt)
            
            scored_products = []
            for product in products:
                relevance_score = self._calculate_relevance(query, product)
                if relevance_score > 0.3:
                    product['relevance_score'] = relevance_score
                    scored_products.append(product)
            
            scored_products.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
            
            return {
                "enhanced_results": scored_products[:10],
                "search_insights": response.text[:200],
                "total_matches": len(scored_products),
                "improvements": self._get_search_improvements(query, scored_products)
            }
            
        except Exception as e:
            logger.error(f"Search enhancement error: {e}")
            return {"enhanced_results": products[:10], "error": str(e)}
    
    def _optimize_cart(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        user_id = payload.get('user_id', '')
        cart = payload.get('cart', {})
        
        items = cart.get('items', [])
        if not items:
            return {"message": "Cart is empty", "optimizations": []}
        
        try:
            optimizations = self._generate_cart_optimizations(items)
            pricing_analysis = self._analyze_pricing(items)
            
            return {
                "original_cart": cart,
                "optimizations": optimizations,
                "pricing_analysis": pricing_analysis,
                "abandonment_risk": self._assess_abandonment_risk(items, pricing_analysis),
                "recommendations": self._get_cart_recommendations(items)
            }
            
        except Exception as e:
            logger.error(f"Cart optimization error: {e}")
            return {"original_cart": cart, "error": str(e)}
    
    def _enhance_recommendations(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        user_id = payload.get('user_id', '')
        recommendations = payload.get('recommendations', [])
        
        try:
            enhanced_recs = []
            for rec in recommendations:
                enhanced_rec = {
                    **rec,
                    "ai_reasoning": self._generate_recommendation_reasoning(rec),
                    "personalization_score": self._calculate_personalization_score(user_id, rec),
                    "confidence": 0.8
                }
                enhanced_recs.append(enhanced_rec)
            
            return {
                "enhanced_recommendations": enhanced_recs,
                "personalization_applied": bool(user_id),
                "total_recommendations": len(enhanced_recs)
            }
            
        except Exception as e:
            logger.error(f"Recommendation enhancement error: {e}")
            return {"enhanced_recommendations": recommendations, "error": str(e)}
    
    def _calculate_relevance(self, query: str, product: Dict[str, Any]) -> float:
        query_words = set(query.lower().split())
        product_text = f"{product.get('name', '')} {product.get('description', '')}".lower()
        product_words = set(product_text.split())
        
        intersection = query_words & product_words
        union = query_words | product_words
        
        if len(union) == 0:
            return 0.0
        
        jaccard_similarity = len(intersection) / len(union)
        return min(jaccard_similarity * 2, 1.0)
    
    def _generate_cart_optimizations(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        optimizations = []
        
        if len(items) >= 2:
            optimizations.append({
                "type": "bundle_discount",
                "description": "Bundle these items for 10% off",
                "savings": 0.10,
                "applicable_items": len(items)
            })
        
        total_value = sum(item.get('price', 0) * item.get('quantity', 1) for item in items)
        if total_value < 50:
            needed = 50 - total_value
            optimizations.append({
                "type": "free_shipping",
                "description": f"Add ${needed:.2f} more for free shipping",
                "threshold": 50,
                "current_value": total_value
            })
        
        return optimizations
    
    def _analyze_pricing(self, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        subtotal = sum(item.get('price', 0) * item.get('quantity', 1) for item in items)
        shipping = 8.99 if subtotal < 50 else 0
        tax = subtotal * 0.08
        total = subtotal + shipping + tax
        
        return {
            "subtotal": subtotal,
            "shipping": shipping,
            "tax": tax,
            "total": total,
            "free_shipping_eligible": subtotal >= 50
        }
    
    def _assess_abandonment_risk(self, items: List[Dict[str, Any]], pricing: Dict[str, Any]) -> Dict[str, Any]:
        risk_score = 0.0
        risk_factors = []
        
        if pricing["total"] > 200:
            risk_score += 0.3
            risk_factors.append("high_total")
        
        if pricing["shipping"] > 0:
            risk_score += 0.2
            risk_factors.append("shipping_cost")
        
        if len(items) > 5:
            risk_score += 0.1
            risk_factors.append("complex_cart")
        
        return {
            "risk_score": min(risk_score, 1.0),
            "risk_level": "low" if risk_score < 0.3 else "medium" if risk_score < 0.6 else "high",
            "risk_factors": risk_factors
        }
    
    def _get_cart_recommendations(self, items: List[Dict[str, Any]]) -> List[str]:
        recommendations = []
        
        categories = set()
        for item in items:
            categories.update(item.get('categories', []))
        
        if 'vintage' in categories:
            recommendations.append("Consider our vintage collection accessories")
        if 'kitchen' in categories:
            recommendations.append("Complete your kitchen setup with our essentials")
        
        return recommendations
    
    def _generate_recommendation_reasoning(self, recommendation: Dict[str, Any]) -> str:
        return f"Recommended based on compatibility with your selections"
    
    def _calculate_personalization_score(self, user_id: str, recommendation: Dict[str, Any]) -> float:
        return 0.7 if user_id else 0.5
    
    def _get_search_improvements(self, query: str, results: List[Dict[str, Any]]) -> List[str]:
        improvements = []
        
        if len(results) == 0:
            improvements.extend(["Try broader terms", "Check spelling"])
        elif len(results) > 20:
            improvements.append("Add specific details to narrow results")
        
        return improvements
    
    def _get_fallback_response(self, action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        fallbacks = {
            "enhance_search": {"enhanced_results": payload.get('products', [])[:10]},
            "optimize_cart": {"original_cart": payload.get('cart', {})},
            "enhance_recommendations": {"enhanced_recommendations": payload.get('recommendations', [])}
        }
        return fallbacks.get(action, {"message": "Service temporarily unavailable"})

app = Flask(__name__)
ai_service = AIAgentService()

@app.route('/process', methods=['POST'])
def process_request():
    try:
        data = request.json
        action = data.get('action')
        payload = data.get('payload', {})
        
        if not action:
            return jsonify({"error": "Action required"}), 400
        
        result = ai_service.process_request(action, payload)
        
        response = {
            "success": result.success,
            "data": result.data,
            "metadata": {
                "processing_time": result.processing_time,
                "confidence_score": result.confidence_score,
                "fallback_used": result.fallback_used,
                "timestamp": datetime.now().isoformat()
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Request processing error: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "metadata": {"timestamp": datetime.now().isoformat()}
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "ai-agent-service",
        "timestamp": datetime.now().isoformat()
    })

if __name__ == '__main__':
    port = int(os.getenv('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
