import asyncio
import base64
import io
from PIL import Image, ImageDraw, ImageFont
import google.generativeai as genai
from flask import Flask, request, jsonify
import requests
import json
from typing import Dict, List, Any
import random

app = Flask(__name__)
genai.configure(api_key="your-gemini-api-key")

class VirtualStylingAgent:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.vision_model = genai.GenerativeModel('gemini-1.5-pro-vision')
        self.style_templates = self._load_style_templates()
        
    def _load_style_templates(self) -> Dict[str, Any]:
        return {
            'vintage': {
                'color_palette': ['#8B7355', '#D2B48C', '#F5E6D3', '#E6E6FA'],
                'style_traits': ['nostalgic', 'timeless', 'classic', 'retro'],
                'recommended_categories': ['vintage', 'decor']
            },
            'modern': {
                'color_palette': ['#2C3E50', '#34495E', '#BDC3C7', '#ECF0F1'],
                'style_traits': ['sleek', 'minimalist', 'contemporary', 'clean'],
                'recommended_categories': ['kitchen', 'office']
            },
            'bohemian': {
                'color_palette': ['#D4A574', '#8B4513', '#DEB887', '#F4A460'],
                'style_traits': ['eclectic', 'artistic', 'free-spirited', 'colorful'],
                'recommended_categories': ['decor', 'vintage']
            }
        }
    
    async def process_styling_request(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        request_type = request_data.get('type', 'style_advice')
        user_id = request_data.get('user_id', 'anonymous')
        
        try:
            if request_type == 'virtual_try_on':
                return await self._process_virtual_try_on(request_data, user_id)
            elif request_type == 'style_generation':
                return await self._generate_style_recommendations(request_data, user_id)
            elif request_type == 'outfit_creation':
                return await self._create_outfit_suggestions(request_data, user_id)
            elif request_type == 'color_matching':
                return await self._analyze_color_coordination(request_data, user_id)
            else:
                return {'error': 'Unknown styling request type'}
                
        except Exception as e:
            return {'error': str(e), 'fallback': True}
    
    async def _process_virtual_try_on(self, request_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        user_image_b64 = request_data.get('user_image')
        product_ids = request_data.get('product_ids', [])
        
        try:
            if not user_image_b64:
                return await self._generate_virtual_styling_without_photo(product_ids, user_id)
            
            # Decode user image
            user_image_bytes = base64.b64decode(user_image_b64)
            user_image = Image.open(io.BytesIO(user_image_bytes))
            
            # Get product information
            products = await self._get_product_details(product_ids)
            
            # Generate virtual try-on visualization
            try_on_result = await self._create_virtual_try_on_visualization(user_image, products)
            
            return {
                'type': 'virtual_try_on',
                'visualization': try_on_result['visualization'],
                'style_analysis': try_on_result['analysis'],
                'recommendations': try_on_result['recommendations'],
                'confidence': 0.8
            }
            
        except Exception as e:
            return {'error': f'Virtual try-on failed: {str(e)}'}
    
    async def _generate_style_recommendations(self, request_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        style_preferences = request_data.get('style_preferences', [])
        current_items = request_data.get('current_items', [])
        budget_range = request_data.get('budget_range', 'moderate')
        
        try:
            # Get available products
            products_response = await self._get_all_products()
            products = products_response.get('products', [])
            
            # Analyze style preferences
            style_profile = await self._analyze_style_preferences(style_preferences, current_items)
            
            # Generate recommendations
            recommendations = await self._generate_personalized_recommendations(
                products, style_profile, budget_range
            )
            
            return {
                'type': 'style_recommendations',
                'style_profile': style_profile,
                'recommended_items': recommendations,
                'styling_tips': await self._generate_styling_tips(recommendations),
                'look_books': await self._create_look_books(recommendations)
            }
            
        except Exception as e:
            return {'error': f'Style recommendation failed: {str(e)}'}
    
    async def _create_outfit_suggestions(self, request_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        base_items = request_data.get('base_items', [])
        occasion = request_data.get('occasion', 'casual')
        season = request_data.get('season', 'current')
        
        try:
            # Get all available products
            products_response = await self._get_all_products()
            products = products_response.get('products', [])
            
            # Create outfit combinations
            outfits = await self._generate_outfit_combinations(products, base_items, occasion, season)
            
            return {
                'type': 'outfit_suggestions',
                'outfits': outfits,
                'styling_rationale': await self._explain_outfit_choices(outfits),
                'alternative_pieces': await self._suggest_alternatives(outfits, products)
            }
            
        except Exception as e:
            return {'error': f'Outfit creation failed: {str(e)}'}
    
    async def _analyze_color_coordination(self, request_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        color_image_b64 = request_data.get('color_reference')
        selected_items = request_data.get('selected_items', [])
        
        try:
            if color_image_b64:
                # Extract colors from reference image
                color_palette = await self._extract_color_palette_from_image(color_image_b64)
            else:
                # Use default color analysis
                color_palette = await self._analyze_item_colors(selected_items)
            
            # Generate color coordination advice
            coordination_advice = await self._generate_color_advice(color_palette, selected_items)
            
            return {
                'type': 'color_analysis',
                'extracted_colors': color_palette,
                'coordination_advice': coordination_advice,
                'complementary_items': await self._find_complementary_colored_items(color_palette)
            }
            
        except Exception as e:
            return {'error': f'Color analysis failed: {str(e)}'}
    
    async def _generate_virtual_styling_without_photo(self, product_ids: List[str], user_id: str) -> Dict[str, Any]:
        """Generate styling advice without user photo"""
        products = await self._get_product_details(product_ids)
        
        style_advice = await self._generate_general_styling_advice(products)
        
        return {
            'type': 'style_advice',
            'styling_suggestions': style_advice,
            'product_combinations': await self._suggest_product_combinations(products),
            'care_instructions': await self._generate_care_instructions(products)
        }
    
    async def _create_virtual_try_on_visualization(self, user_image: Image.Image, products: List[Dict]) -> Dict[str, Any]:
        """Create a simple visualization for virtual try-on"""
        # For demo purposes, create a text-based visualization
        # In production, this would use advanced computer vision
        
        try:
            visualization_description = f"Virtual styling visualization with {len(products)} items"
            
            # Generate AI analysis of how items would look
            product_descriptions = [f"{p.get('name', 'Unknown')}: {p.get('description', '')}" for p in products]
            
            prompt = f"""
            Create a detailed description of how these items would look together:
            {json.dumps(product_descriptions, indent=2)}
            
            Consider:
            1. Color coordination
            2. Style compatibility  
            3. Overall aesthetic
            4. Styling suggestions
            """
            
            analysis_response = self.model.generate_content(prompt)
            
            # Generate recommendations based on the styling
            recommendations = await self._generate_styling_recommendations_from_analysis(analysis_response.text, products)
            
            return {
                'visualization': visualization_description,
                'analysis': analysis_response.text,
                'recommendations': recommendations
            }
            
        except Exception as e:
            return {
                'visualization': 'Basic styling preview',
                'analysis': f'Analysis unavailable: {str(e)}',
                'recommendations': []
            }
    
    async def _get_product_details(self, product_ids: List[str]) -> List[Dict[str, Any]]:
        """Get product details from MCP server"""
        try:
            # This would call the MCP server to get product details
            # For demo, return mock data
            return [
                {
                    'id': pid,
                    'name': f'Product {pid}',
                    'description': f'Description for product {pid}',
                    'categories': ['general']
                } for pid in product_ids
            ]
        except:
            return []
    
    async def _get_all_products(self) -> Dict[str, Any]:
        """Get all products from MCP server"""
        try:
            # Mock product data for demo
            return {
                'products': [
                    {
                        'id': 'OLJCESPC7Z',
                        'name': 'Vintage Typewriter',
                        'description': 'Classic office decoration',
                        'categories': ['vintage', 'office'],
                        'colors': ['black', 'silver']
                    },
                    {
                        'id': '66VCHSJNUP',
                        'name': 'Vintage Camera Lens',
                        'description': 'Photography accessory',
                        'categories': ['photography', 'vintage'],
                        'colors': ['black', 'silver']
                    }
                ]
            }
        except:
            return {'products': []}
    
    async def _analyze_style_preferences(self, preferences: List[str], current_items: List[str]) -> Dict[str, Any]:
        """Analyze user style preferences"""
        style_keywords = {
            'vintage': ['retro', 'classic', 'antique', 'nostalgic'],
            'modern': ['contemporary', 'sleek', 'minimalist', 'clean'],
            'bohemian': ['eclectic', 'artistic', 'colorful', 'free-spirited']
        }
        
        detected_styles = []
        for style, keywords in style_keywords.items():
            if any(pref.lower() in keywords or pref.lower() == style for pref in preferences):
                detected_styles.append(style)
        
        if not detected_styles:
            detected_styles = ['modern']  # Default
        
        return {
            'primary_styles': detected_styles,
            'style_confidence': 0.8,
            'recommended_categories': self._get_categories_for_styles(detected_styles)
        }
    
    def _get_categories_for_styles(self, styles: List[str]) -> List[str]:
        """Get recommended categories for style preferences"""
        categories = set()
        for style in styles:
            if style in self.style_templates:
                categories.update(self.style_templates[style]['recommended_categories'])
        return list(categories)
    
    async def _generate_personalized_recommendations(self, products: List[Dict], 
                                                   style_profile: Dict[str, Any], 
                                                   budget_range: str) -> List[Dict[str, Any]]:
        """Generate personalized product recommendations"""
        recommended_categories = style_profile.get('recommended_categories', [])
        
        recommendations = []
        for product in products:
            product_categories = product.get('categories', [])
            if any(cat in recommended_categories for cat in product_categories):
                recommendations.append({
                    **product,
                    'recommendation_reason': f'Matches your {style_profile["primary_styles"][0]} style preference',
                    'style_score': 0.9
                })
        
        return recommendations[:5]  # Top 5 recommendations
    
    async def _generate_styling_tips(self, recommendations: List[Dict[str, Any]]) -> List[str]:
        """Generate styling tips for recommended items"""
        tips = []
        
        categories = set()
        for item in recommendations:
            categories.update(item.get('categories', []))
        
        if 'vintage' in categories:
            tips.append("Mix vintage pieces with modern accessories for a balanced look")
        if 'kitchen' in categories:
            tips.append("Group kitchen items by color or material for a cohesive aesthetic")
        if 'photography' in categories:
            tips.append("Display photography equipment as functional art in your workspace")
        
        return tips
    
    async def _create_look_books(self, recommendations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Create look books from recommendations"""
        look_books = []
        
        # Group by style
        vintage_items = [r for r in recommendations if 'vintage' in r.get('categories', [])]
        modern_items = [r for r in recommendations if 'kitchen' in r.get('categories', [])]
        
        if vintage_items:
            look_books.append({
                'theme': 'Vintage Collection',
                'items': vintage_items,
                'description': 'Create a nostalgic atmosphere with classic pieces'
            })
        
        if modern_items:
            look_books.append({
                'theme': 'Modern Essentials',
                'items': modern_items,
                'description': 'Clean lines and functional beauty for contemporary living'
            })
        
        return look_books

styling_agent = VirtualStylingAgent()

@app.route('/process', methods=['POST'])
def process_request():
    try:
        data = request.json
        action = data.get('action')
        payload = data.get('payload', {})
        
        if action == 'styling_request':
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(styling_agent.process_styling_request(payload))
            
            return jsonify({
                'success': True,
                'data': result,
                'agent': 'virtual_styling_agent'
            })
        else:
            return jsonify({'error': 'Unknown action'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'agent': 'virtual_styling_agent'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
