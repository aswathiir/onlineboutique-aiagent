import asyncio
import base64
import io
from PIL import Image
import speech_recognition as sr
import google.generativeai as genai
from flask import Flask, request, jsonify
import requests
import json
import logging
from typing import Dict, List, Any, Optional
import numpy as np

app = Flask(__name__)
genai.configure(api_key="your-gemini-api-key")

class MultimodalConciergeAgent:
    def __init__(self):
        self.vision_model = genai.GenerativeModel('gemini-1.5-pro-vision')
        self.text_model = genai.GenerativeModel('gemini-1.5-flash')
        self.speech_recognizer = sr.Recognizer()
        self.a2a_coordinator = "http://a2a-coordinator-service:8080"
        self.mcp_server = "http://mcp-server-service:8081"
        
    async def process_multimodal_query(self, query_data: Dict[str, Any]) -> Dict[str, Any]:
        user_id = query_data.get('user_id', 'anonymous')
        query_type = query_data.get('type', 'text')
        
        try:
            if query_type == 'image':
                return await self._process_image_query(query_data, user_id)
            elif query_type == 'voice':
                return await self._process_voice_query(query_data, user_id)
            elif query_type == 'text':
                return await self._process_text_query(query_data, user_id)
            else:
                return {'error': 'Unknown query type'}
                
        except Exception as e:
            logging.error(f"Multimodal query processing failed: {e}")
            return {'error': str(e), 'fallback': True}
    
    async def _process_image_query(self, query_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        image_b64 = query_data.get('image_data')
        additional_text = query_data.get('text', '')
        
        try:
            image_bytes = base64.b64decode(image_b64)
            image = Image.open(io.BytesIO(image_bytes))
            
            # Save temporary image for Gemini Vision
            temp_path = f"/tmp/query_image_{user_id}.jpg"
            image.save(temp_path)
            
            prompt = f"""
            Analyze this image for an e-commerce search query. The user {f'also said: "{additional_text}"' if additional_text else 'uploaded this image'}.
            
            1. Identify the main objects, style, colors, and characteristics
            2. Suggest similar products from our catalog (vintage items, kitchen goods, photography equipment, footwear, decor)
            3. Provide styling advice if applicable
            4. Recommend complementary items
            
            Be helpful and specific about product matches.
            """
            
            with open(temp_path, 'rb') as img_file:
                response = self.vision_model.generate_content([prompt, img_file])
            
            # Get actual products from MCP
            products_response = await self._get_products_via_mcp()
            
            # Analyze image for product matching
            similar_products = await self._find_similar_products(response.text, products_response)
            
            return {
                'type': 'image_search',
                'ai_analysis': response.text,
                'similar_products': similar_products,
                'styling_suggestions': await self._generate_styling_suggestions(similar_products),
                'confidence': 0.85
            }
            
        except Exception as e:
            return {'error': f'Image processing failed: {str(e)}'}
    
    async def _process_voice_query(self, query_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        audio_b64 = query_data.get('audio_data')
        
        try:
            # Decode audio
            audio_bytes = base64.b64decode(audio_b64)
            
            # Convert to text using speech recognition
            with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
                audio = self.speech_recognizer.record(source)
                transcribed_text = self.speech_recognizer.recognize_google(audio)
            
            # Process as text query
            text_query_data = {
                'type': 'text',
                'text': transcribed_text,
                'user_id': user_id,
                'original_input': 'voice'
            }
            
            text_result = await self._process_text_query(text_query_data, user_id)
            text_result['transcription'] = transcribed_text
            text_result['input_method'] = 'voice'
            
            return text_result
            
        except Exception as e:
            return {'error': f'Voice processing failed: {str(e)}'}
    
    async def _process_text_query(self, query_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        text_query = query_data.get('text', '')
        
        try:
            # Get user context from MCP
            user_cart = await self._get_user_cart_via_mcp(user_id)
            products = await self._get_products_via_mcp()
            recommendations = await self._get_recommendations_via_mcp(user_id)
            
            # Build context for AI
            context = f"""
            User Query: "{text_query}"
            User's Cart: {json.dumps(user_cart, indent=2)}
            Available Products: {len(products.get('products', []))} items
            Current Recommendations: {recommendations.get('recommended_product_ids', [])}
            
            Provide helpful, specific assistance as a knowledgeable shopping concierge.
            """
            
            response = self.text_model.generate_content(context)
            
            # Extract actionable items
            suggested_actions = await self._extract_actions(text_query, response.text)
            
            return {
                'type': 'text_assistance',
                'response': response.text,
                'suggested_actions': suggested_actions,
                'context_used': {
                    'cart_items': len(user_cart.get('items', [])),
                    'available_products': len(products.get('products', [])),
                    'has_recommendations': bool(recommendations.get('recommended_product_ids'))
                }
            }
            
        except Exception as e:
            return {'error': f'Text processing failed: {str(e)}'}
    
    async def _get_products_via_mcp(self) -> Dict[str, Any]:
        try:
            response = requests.post(f"{self.mcp_server}/tool/get_product_catalog", 
                                   json={"category_filter": ""})
            return response.json() if response.status_code == 200 else {"products": []}
        except:
            return {"products": []}
    
    async def _get_user_cart_via_mcp(self, user_id: str) -> Dict[str, Any]:
        try:
            response = requests.post(f"{self.mcp_server}/tool/get_user_cart",
                                   json={"user_id": user_id})
            return response.json() if response.status_code == 200 else {"items": []}
        except:
            return {"items": []}
    
    async def _get_recommendations_via_mcp(self, user_id: str) -> Dict[str, Any]:
        try:
            response = requests.post(f"{self.mcp_server}/tool/get_recommendations",
                                   json={"user_id": user_id})
            return response.json() if response.status_code == 200 else {"recommended_product_ids": []}
        except:
            return {"recommended_product_ids": []}
    
    async def _find_similar_products(self, ai_analysis: str, products_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        products = products_data.get('products', [])
        similar_products = []
        
        # Simple matching based on AI analysis keywords
        analysis_lower = ai_analysis.lower()
        for product in products:
            product_text = f"{product.get('name', '')} {' '.join(product.get('categories', []))}".lower()
            
            # Calculate similarity score
            common_words = set(analysis_lower.split()) & set(product_text.split())
            if len(common_words) > 0:
                similarity_score = len(common_words) / max(len(analysis_lower.split()), len(product_text.split()))
                if similarity_score > 0.1:
                    product['similarity_score'] = similarity_score
                    similar_products.append(product)
        
        return sorted(similar_products, key=lambda x: x.get('similarity_score', 0), reverse=True)[:5]
    
    async def _generate_styling_suggestions(self, products: List[Dict[str, Any]]) -> List[str]:
        if not products:
            return []
        
        categories = set()
        for product in products:
            categories.update(product.get('categories', []))
        
        suggestions = []
        if 'vintage' in categories:
            suggestions.append("Create a vintage aesthetic by pairing with neutral tones")
        if 'kitchen' in categories:
            suggestions.append("Complete your kitchen setup with matching accessories")
        if 'photography' in categories:
            suggestions.append("Build your photography kit with complementary equipment")
        
        return suggestions
    
    async def _extract_actions(self, query: str, response: str) -> List[str]:
        actions = []
        query_lower = query.lower()
        response_lower = response.lower()
        
        if any(word in query_lower for word in ['buy', 'purchase', 'add to cart']):
            actions.append('add_to_cart')
        if any(word in query_lower for word in ['compare', 'difference']):
            actions.append('show_comparison')
        if 'recommend' in query_lower or 'suggest' in query_lower:
            actions.append('show_recommendations')
        if any(word in response_lower for word in ['checkout', 'complete purchase']):
            actions.append('proceed_to_checkout')
        
        return actions

concierge_agent = MultimodalConciergeAgent()

@app.route('/process', methods=['POST'])
def process_request():
    try:
        data = request.json
        action = data.get('action')
        payload = data.get('payload', {})
        
        if action == 'multimodal_query':
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(concierge_agent.process_multimodal_query(payload))
            
            return jsonify({
                'success': True,
                'data': result,
                'agent': 'multimodal_concierge'
            })
        else:
            return jsonify({'error': 'Unknown action'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'agent': 'multimodal_concierge'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
