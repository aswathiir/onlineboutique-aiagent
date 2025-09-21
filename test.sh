#!/bin/bash
set -e

echo "🚀 Testing Complete AI Integration with Online Boutique"

PROJECT_ID=${1:-"phrasal-bruin-470004-p3"}
export GEMINI_API_KEY=${2:-"AIzaSyDaQ7eLrVlzmll_T04GeaLnThax7Y_Ka1g"}


# Build all containers
echo "📦 Building containers..."
docker build -t gcr.io/${PROJECT_ID}/a2a-coordinator:latest ./a2a-coordinator
docker build -t gcr.io/${PROJECT_ID}/mcp-server:latest ./mcp-server
docker build -t gcr.io/${PROJECT_ID}/multimodal-concierge:latest ./agents/multimodal_concierge
docker build -t gcr.io/${PROJECT_ID}/sentiment-agent:latest ./agents/sentiment_churn_agent
docker build -t gcr.io/${PROJECT_ID}/styling-agent:latest ./agents/virtual_styling_agent
docker build -t gcr.io/${PROJECT_ID}/frontend-integration:latest ./frontend-integration

# Push to registry
echo "⬆️ Pushing to registry..."
docker push gcr.io/${PROJECT_ID}/a2a-coordinator:latest
docker push gcr.io/${PROJECT_ID}/mcp-server:latest
docker push gcr.io/${PROJECT_ID}/multimodal-concierge:latest
docker push gcr.io/${PROJECT_ID}/sentiment-agent:latest
docker push gcr.io/${PROJECT_ID}/styling-agent:latest
docker push gcr.io/${PROJECT_ID}/frontend-integration:latest

# Deploy base Online Boutique
echo "🛒 Deploying base Online Boutique..."
kubectl apply -f ./release/kubernetes-manifests.yaml

# Wait for base services
echo "⏳ Waiting for core services..."
kubectl wait --for=condition=available --timeout=300s deployment/frontend
kubectl wait --for=condition=available --timeout=300s deployment/productcatalogservice
kubectl wait --for=condition=available --timeout=300s deployment/cartservice

# Create secrets
echo "🔑 Creating secrets..."
kubectl create secret generic ai-secrets \
  --from-literal=gemini-api-key=${GEMINI_API_KEY} \
  --dry-run=client -o yaml | kubectl apply -f -

# Deploy AI enhancement layer
echo "🤖 Deploying AI agents..."
envsubst < k8s/integrated-deployment.yaml | kubectl apply -f -

# Wait for AI services
echo "⏳ Waiting for AI services..."
kubectl wait --for=condition=available --timeout=300s deployment/a2a-coordinator
kubectl wait --for=condition=available --timeout=300s deployment/mcp-server
kubectl wait --for=condition=available --timeout=300s deployment/frontend-integration

echo "✅ Deployment complete!"
echo ""
echo "🌐 Access URLs:"
kubectl get services
