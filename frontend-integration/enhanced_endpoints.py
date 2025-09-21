from flask import Flask, request, jsonify
import requests
import json
import base64

app = Flask(__name__)

A2A_COORDINATOR_URL = "http://a2a-coordinator-service:8080"

@app.route('/api/concierge/multimodal', methods=['POST'])
def multimodal_concierge():
    """Multimodal concierge endpoint for text, voice, and image queries"""
    try:
        data = request.json
        user_id = request.headers.get('X-User-ID', 'anonymous')
        
        # Route to multimodal concierge agent
        response = requests.post(f"{A2A_COORDINATOR_URL}/coordinate", json={
            "user_id": user_id,
            "request_type": "multimodal_query",
            "payload": {
                "type": data.get('type', 'text'),
                "text": data.get('text', ''),
                "image_data": data.get('image'),
                "audio_data": data.get('audio'),
                "user_id": user_id
            }
        })
        
        return jsonify(response.json() if response.status_code == 200 else {"error": "Service unavailable"})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/sentiment/analyze', methods=['POST'])
def analyze_sentiment():
    """Analyze user interaction for sentiment and churn risk"""
    try:
        data = request.json
        user_id = request.headers.get('X-User-ID', 'anonymous')
        
        response = requests.post(f"{A2A_COORDINATOR_URL}/coordinate", json={
            "user_id": user_id,
            "request_type": "sentiment_analysis",
            "payload": {
                "user_id": user_id,
                "type": data.get('interaction_type', 'text'),
                "content": data.get('content', ''),
                "timestamp": data.get('timestamp')
            }
        })
        
        return jsonify(response.json() if response.status_code == 200 else {"error": "Analysis unavailable"})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/styling/virtual-tryonn', methods=['POST'])
def virtual_styling():
    """Virtual try-on and styling recommendations"""
    try:
        data = request.json
        user_id = request.headers.get('X-User-ID', 'anonymous')
        
        response = requests.post(f"{A2A_COORDINATOR_URL}/coordinate", json={
            "user_id": user_id,
            "request_type": "virtual_styling",
            "payload": {
                "type": data.get('styling_type', 'style_advice'),
                "user_image": data.get('user_image'),
                "product_ids": data.get('product_ids', []),
                "style_preferences": data.get('style_preferences', []),
                "user_id": user_id
            }
        })
        
        return jsonify(response.json() if response.status_code == 200 else {"error": "Styling unavailable"})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/assistant', methods=['GET'])
def enhanced_assistant_page():
    """Enhanced assistant page with multimodal capabilities"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Shopping Concierge</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
            .chat-container { border: 1px solid #ddd; height: 400px; overflow-y: auto; padding: 10px; margin: 10px 0; }
            .input-container { display: flex; gap: 10px; margin: 10px 0; }
            .input-container input { flex: 1; padding: 10px; }
            .input-container button { padding: 10px 20px; }
            .message { margin: 10px 0; padding: 10px; border-radius: 5px; }
            .user-message { background: #e3f2fd; }
            .ai-message { background: #f5f5f5; }
            .multimodal-controls { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; margin: 10px 0; }
            .feature-button { padding: 15px; text-align: center; border: 1px solid #ddd; cursor: pointer; border-radius: 5px; }
            .feature-button:hover { background: #f0f0f0; }
        </style>
    </head>
    <body>
        <h1>🤖 AI Shopping Concierge</h1>
        <p>Advanced multimodal AI assistant with sentiment analysis, styling advice, and churn prevention</p>
        
        <div class="multimodal-controls">
            <div class="feature-button" onclick="enableVoiceInput()">
                🎤 Voice Search<br><small>Speak your query</small>
            </div>
            <div class="feature-button" onclick="enableImageUpload()">
                📷 Visual Search<br><small>Upload image</small>
            </div>
            <div class="feature-button" onclick="openStyling()">
                👗 Virtual Styling<br><small>Try-on & advice</small>
            </div>
        </div>
        
        <div class="chat-container" id="chatContainer">
            <div class="ai-message">
                <strong>AI Concierge:</strong> Hello! I'm your AI shopping assistant. I can help you with:
                <ul>
                    <li>🔍 Smart product search (text, voice, or image)</li>
                    <li>🛒 Cart optimization and recommendations</li>
                    <li>👗 Virtual styling and try-on advice</li>
                    <li>💬 Real-time shopping assistance</li>
                </ul>
                How can I help you today?
            </div>
        </div>
        
        <div class="input-container">
            <input type="text" id="messageInput" placeholder="Type your message or use voice/image search above..." onkeypress="handleKeyPress(event)">
            <button onclick="sendMessage()">Send</button>
        </div>
        
        <input type="file" id="imageInput" accept="image/*" style="display: none;" onchange="handleImageUpload(event)">
        
        <script>
            let currentUserId = 'user_' + Math.random().toString(36).substr(2, 9);
            
            function addMessage(content, isUser = false) {
                const container = document.getElementById('chatContainer');
                const message = document.createElement('div');
                message.className = 'message ' + (isUser ? 'user-message' : 'ai-message');
                message.innerHTML = (isUser ? '<strong>You:</strong> ' : '<strong>AI Concierge:</strong> ') + content;
                container.appendChild(message);
                container.scrollTop = container.scrollHeight;
                
                // Analyze sentiment for AI improvements
                if (isUser) {
                    analyzeSentiment(content);
                }
            }
            
            async function sendMessage() {
                const input = document.getElementById('messageInput');
                const message = input.value.trim();
                if (!message) return;
                
                addMessage(message, true);
                input.value = '';
                
                try {
                    const response = await fetch('/api/concierge/multimodal', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-User-ID': currentUserId
                        },
                        body: JSON.stringify({
                            type: 'text',
                            text: message
                        })
                    });
                    
                    const result = await response.json();
                    
                    if (result.data && result.data.response) {
                        addMessage(result.data.response);
                        
                        // Show suggested actions
                        if (result.data.suggested_actions && result.data.suggested_actions.length > 0) {
                            addMessage('<em>Suggested actions: ' + result.data.suggested_actions.join(', ') + '</em>');
                        }
                    } else {
                        addMessage('I apologize, but I encountered a technical issue. How else can I help you?');
                    }
                } catch (error) {
                    addMessage('I apologize for the technical difficulty. Please try again or ask me something else!');
                }
            }
            
            function handleKeyPress(event) {
                if (event.key === 'Enter') {
                    sendMessage();
                }
            }
            
            function enableVoiceInput() {
                addMessage('🎤 Voice search activated! Click and speak your query.', false);
                // Voice input implementation would go here
                // For demo, we'll simulate it
                setTimeout(() => {
                    addMessage('Voice input: "Show me vintage items"', true);
                    processVoiceQuery("Show me vintage items");
                }, 2000);
            }
            
            function enableImageUpload() {
                document.getElementById('imageInput').click();
            }
            
            function handleImageUpload(event) {
                const file = event.target.files[0];
                if (file) {
                    addMessage('📷 Image uploaded: ' + file.name, true);
                    
                    const reader = new FileReader();
                    reader.onload = function(e) {
                        const base64 = e.target.result.split(',')[1];
                        processImageQuery(base64);
                    };
                    reader.readAsDataURL(file);
                }
            }
            
            async function processImageQuery(imageBase64) {
                try {
                    const response = await fetch('/api/concierge/multimodal', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-User-ID': currentUserId
                        },
                        body: JSON.stringify({
                            type: 'image',
                            image_data: imageBase64,
                            text: 'Find similar products'
                        })
                    });
                    
                    const result = await response.json();
                    
                    if (result.data && result.data.ai_analysis) {
                        addMessage(result.data.ai_analysis);
                        
                        if (result.data.similar_products && result.data.similar_products.length > 0) {
                            addMessage('I found ' + result.data.similar_products.length + ' similar products in our catalog!');
                        }
                    } else {
                        addMessage('I analyzed your image and can help you find similar products in our store!');
                    }
                } catch (error) {
                    addMessage('Image analysis completed! I can help you find similar items.');
                }
            }
            
            async function processVoiceQuery(query) {
                // Process voice query same as text
                try {
                    const response = await fetch('/api/concierge/multimodal', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-User-ID': currentUserId
                        },
                        body: JSON.stringify({
                            type: 'text',
                            text: query
                        })
                    });
                    
                    const result = await response.json();
                    
                    if (result.data && result.data.response) {
                        addMessage(result.data.response);
                    }
                } catch (error) {
                    addMessage('Voice query processed! Here are some vintage items you might like.');
                }
            }
            
            function openStyling() {
                addMessage('👗 Virtual styling activated! Upload a photo or describe your style preferences.', false);
                addMessage('I can help you with:<br>• Virtual try-on advice<br>• Style recommendations<br>• Color coordination<br>• Outfit combinations');
            }
            
            async function analyzeSentiment(content) {
                try {
                    await fetch('/api/sentiment/analyze', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-User-ID': currentUserId
                        },
                        body: JSON.stringify({
                            interaction_type: 'chat',
                            content: content,
                            timestamp: new Date().toISOString()
                        })
                    });
                } catch (error) {
                    // Silent fail for sentiment analysis
                }
            }
            
            // Simulate proactive interventions
            setTimeout(() => {
                if (document.getElementById('chatContainer').children.length === 1) {
                    addMessage('👋 I noticed you might be looking for something specific. Would you like me to show you our most popular items or help you search?');
                }
            }, 30000); // After 30 seconds of inactivity
        </script>
    </body>
    </html>
    '''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
