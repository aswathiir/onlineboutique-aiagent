FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY customer_service_agent.py .

ENV PORT=8080
EXPOSE 8080

# Create a simple web server
COPY <<EOF app.py
from flask import Flask, request, jsonify
from customer_service_agent import CustomerServiceAgent

app = Flask(__name__)
agent = CustomerServiceAgent()

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    query = data.get('query', '')
    user_id = data.get('user_id', 'demo-user')
    
    response = agent.process_customer_query(query, user_id)
    return jsonify({'response': response})

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
EOF

CMD ["python", "app.py"]
