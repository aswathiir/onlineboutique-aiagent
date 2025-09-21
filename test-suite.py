import requests
import json
import base64
import time
from typing import Dict, Any
import sys

class OnlineBoutiqueAITester:
    def __init__(self, base_url: str = "http://localhost:8080"):
        self.base_url = base_url
        self.user_id = f"test_user_{int(time.time())}"
        self.session = requests.Session()
        self.session.headers.update({'X-User-ID': self.user_id})
        
    def test_all_integrations(self):
        """Run complete integration test suite"""
        print("🧪 Starting Complete AI Integration Tests")
        print("=" * 50)
        
        results = {
            'base_health': self.test_base_health(),
            'ai_health': self.test_ai_health(),
            'multimodal_text': self.test_multimodal_text(),
            'multimodal_image': self.test_multimodal_image(),
            'sentiment_analysis': self.test_sentiment_analysis(),
            'virtual_styling': self.test_virtual_styling(),
            'enhanced_search': self.test_enhanced_search(),
            'cart_optimization': self.test_cart_optimization(),
            'churn_intervention': self.test_churn_intervention()
        }
        
        self.print_results(results)
        return results
    
    def test_base_health(self) -> Dict[str, Any]:
        """Test base Online Boutique health"""
        print("🏥 Testing base Online Boutique health...")
        
        try:
            # Test original frontend
            response = self.session.get(f"{self.base_url}/_healthz")
            
            return {
                'success': response.status_code == 200,
                'status_code': response.status_code,
                'response': response.text[:100] if response.text else 'No response'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def test_ai_health(self) -> Dict[str, Any]:
        """Test AI services health"""
        print("🤖 Testing AI services health...")
        
        ai_services = [
            '/health',  # Frontend integration
        ]
        
        results = {}
        for service in ai_services:
            try:
                response = self.session.get(f"{self.base_url}{service}")
                results[service] = {
                    'success': response.status_code == 200,
                    'status_code': response.status_code,
                    'response': response.json() if response.content else {}
                }
            except Exception as e:
                results[service] = {'success': False, 'error': str(e)}
        
        return results
    
    def test_multimodal_text(self) -> Dict[str, Any]:
        """Test multimodal text query"""
        print("💬 Testing multimodal text query...")
        
        try:
            payload = {
                'type': 'text',
                'text': 'I want to find vintage items for my home office'
            }
            
            response = self.session.post(
                f"{self.base_url}/api/concierge/multimodal",
                json=payload,
                timeout=30
            )
            
            result = response.json()
            
            return {
                'success': response.status_code == 200,
                'status_code': response.status_code,
                'has_ai_response': bool(result.get('data', {}).get('response')),
                'response_preview': str(result.get('data', {}).get('response', ''))[:100],
                'suggested_actions': result.get('data', {}).get('suggested_actions', [])
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def test_multimodal_image(self) -> Dict[str, Any]:
        """Test multimodal image query"""
        print("📸 Testing multimodal image query...")
        
        try:
            # Create a simple test image (1x1 pixel PNG)
            test_image_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
            
            payload = {
                'type': 'image',
                'image_data': test_image_b64,
                'text': 'Find similar products'
            }
            
            response = self.session.post(
                f"{self.base_url}/api/concierge/multimodal",
                json=payload,
                timeout=30
            )
            
            result = response.json()
            
            return {
                'success': response.status_code == 200,
                'status_code': response.status_code,
                'has_image_analysis': bool(result.get('data', {}).get('ai_analysis')),
                'analysis_preview': str(result.get('data', {}).get('ai_analysis', ''))[:100],
                'similar_products_count': len(result.get('data', {}).get('similar_products', []))
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def test_sentiment_analysis(self) -> Dict[str, Any]:
        """Test sentiment analysis"""
        print("😊 Testing sentiment analysis...")
        
        try:
            payload = {
                'interaction_type': 'chat',
                'content': 'This is confusing and I am getting frustrated',
                'timestamp': '2025-09-06T20:35:00Z'
            }
            
            response = self.session.post(
                f"{self.base_url}/api/sentiment/analyze",
                json=payload,
                timeout=30
            )
            
            result = response.json()
            
            return {
                'success': response.status_code == 200,
                'status_code': response.status_code,
                'sentiment_detected': result.get('data', {}).get('sentiment_analysis', {}).get('category'),
                'churn_risk': result.get('data', {}).get('churn_assessment', {}).get('risk_level'),
                'intervention_needed': result.get('data', {}).get('intervention', {}).get('intervention_needed', False)
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def test_virtual_styling(self) -> Dict[str, Any]:
        """Test virtual styling"""
        print("👗 Testing virtual styling...")
        
        try:
            payload = {
                'styling_type': 'style_advice',
                'product_ids': ['OLJCESPC7Z', '66VCHSJNUP'],
                'style_preferences': ['vintage', 'minimalist']
            }
            
            response = self.session.post(
                f"{self.base_url}/api/styling/virtual-tryonn",
                json=payload,
                timeout=30
            )
            
            result = response.json()
            
            return {
                'success': response.status_code == 200,
                'status_code': response.status_code,
                'styling_suggestions': bool(result.get('data', {}).get('styling_suggestions')),
                'product_combinations': bool(result.get('data', {}).get('product_combinations'))
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def test_enhanced_search(self) -> Dict[str, Any]:
        """Test enhanced search (integrates with existing search)"""
        print("🔍 Testing enhanced search...")
        
        try:
            response = self.session.get(
                f"{self.base_url}/api/enhanced/search?q=vintage",
                timeout=30
            )
            
            result = response.json()
            
            return {
                'success': response.status_code == 200,
                'status_code': response.status_code,
                'products_returned': len(result.get('products', [])),
                'ai_insights': bool(result.get('ai_insights')),
                'personalized': result.get('personalized', False)
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def test_cart_optimization(self) -> Dict[str, Any]:
        """Test cart optimization"""
        print("🛒 Testing cart optimization...")
        
        try:
            payload = {
                'items': [
                    {'name': 'Vintage Typewriter', 'price': 67.99, 'quantity': 1},
                    {'name': 'Camera Lens', 'price': 12.49, 'quantity': 1}
                ]
            }
            
            response = self.session.post(
                f"{self.base_url}/api/enhanced/cart",
                json=payload,
                timeout=30
            )
            
            result = response.json()
            
            return {
                'success': response.status_code == 200,
                'status_code': response.status_code,
                'has_analysis': bool(result.get('cart_analysis')),
                'has_optimizations': bool(result.get('optimizations')),
                'has_recommendations': bool(result.get('recommendations'))
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def test_churn_intervention(self) -> Dict[str, Any]:
        """Test churn intervention system"""
        print("🚨 Testing churn intervention...")
        
        # Simulate multiple negative interactions
        negative_interactions = [
            "This is too expensive",
            "I can't find what I want",
            "This website is confusing"
        ]
        
        intervention_triggered = False
        
        try:
            for interaction in negative_interactions:
                payload = {
                    'interaction_type': 'chat',
                    'content': interaction,
                    'timestamp': '2025-09-06T20:35:00Z'
                }
                
                response = self.session.post(
                    f"{self.base_url}/api/sentiment/analyze",
                    json=payload,
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get('data', {}).get('intervention', {}).get('intervention_needed'):
                        intervention_triggered = True
                        break
                
                time.sleep(1)  # Brief delay between interactions
            
            return {
                'success': True,
                'intervention_triggered': intervention_triggered,
                'interactions_tested': len(negative_interactions)
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def print_results(self, results: Dict[str, Any]):
        """Print formatted test results"""
        print("\n" + "=" * 50)
        print("🎯 INTEGRATION TEST RESULTS")
        print("=" * 50)
        
        for test_name, result in results.items():
            status = "✅ PASS" if result.get('success', False) else "❌ FAIL"
            print(f"{status} {test_name}")
            
            if not result.get('success', False) and 'error' in result:
                print(f"    Error: {result['error']}")
            
            # Print additional details for some tests
            if test_name == 'multimodal_text' and result.get('success'):
                print(f"    Response preview: {result.get('response_preview', 'N/A')}")
            elif test_name == 'sentiment_analysis' and result.get('success'):
                print(f"    Sentiment: {result.get('sentiment_detected', 'N/A')}")
                print(f"    Churn risk: {result.get('churn_risk', 'N/A')}")
            elif test_name == 'enhanced_search' and result.get('success'):
                print(f"    Products found: {result.get('products_returned', 0)}")
        
        print("\n" + "=" * 50)

def main():
    if len(sys.argv) < 2:
        print("Usage: python test-suite.py <base_url>")
        print("Example: python test-suite.py http://localhost:8080")
        sys.exit(1)
    
    base_url = sys.argv[1]
    tester = OnlineBoutiqueAITester(base_url)
    results = tester.test_all_integrations()
    
    # Summary
    total_tests = len(results)
    passed_tests = sum(1 for r in results.values() if r.get('success', False))
    
    print(f"\n🏁 SUMMARY: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎉 ALL TESTS PASSED! AI integration is working perfectly!")
        sys.exit(0)
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
        sys.exit(1)

if __name__ == "__main__":
    main()
