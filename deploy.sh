#!/bin/bash
set -e

PROJECT_ID=${1:-"your-project-id"}
REGION=${2:-"us-central1"}

echo "🚀 Deploying Complete AI-Enhanced Online Boutique Stack..."

# Deploy original Online Boutique first
echo "📦 Deploying base Online Boutique services..."
kubectl apply -f ./release/kubernetes-manifests.yaml

# Wait for core services
echo "⏳ Waiting for core services..."
kubectl wait --for=condition=available --timeout=300s deployment/productcatalogservice
kubectl wait --for=condition=available --timeout=300s deployment/cartservice
kubectl wait --for=condition=available --timeout=300s deployment/frontend

# Create AI secrets
echo "🔑 Creating AI secrets..."
kubectl create secret generic ai-secrets \
  --from-literal=gemini-api-key=${GEMINI_API_KEY} \
  --dry-run=client -o yaml | kubectl apply -f -

# Deploy AI enhancement layer
echo "🤖 Deploying AI Enhancement Layer..."
envsubst < k8s/ai-agent-deployment.yaml | kubectl apply -f -
envsubst < k8s/ai-gateway-deployment.yaml | kubectl apply -f -

# Wait for AI services
echo "⏳ Waiting for AI services..."
kubectl wait --for=condition=available --timeout=300s deployment/ai-agent-service
kubectl wait --for=condition=available --timeout=300s deployment/ai-gateway

# Deploy real-time dashboard
echo "📊 Deploying Real-time Dashboard..."
kubectl apply -f k8s/ai-dashboard-deployment.yaml

echo "✅ Complete stack deployed!"
echo ""
echo "🌐 Access URLs:"
echo "Online Boutique: http://$(kubectl get service frontend-external -o jsonpath='{.status.loadBalancer.ingress[0].ip}')"
echo "AI Dashboard: http://$(kubectl get service ai-dashboard-service -o jsonpath='{.status.loadBalancer.ingress[0].ip}'):3000"
echo "AI Gateway: http://$(kubectl get service ai-gateway-service -o jsonpath='{.spec.clusterIP}'):8080"

kubectl get pods -o wide
