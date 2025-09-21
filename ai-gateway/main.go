package main

import (
    "encoding/json"
    "fmt"
    "log"
    "net/http"
    "net/http/httputil"
    "net/url"
    "os"
    "time"

    "google.golang.org/grpc"
    "google.golang.org/grpc/credentials/insecure"
)

type ServiceRegistry struct {
    services map[string]string
}

type AIGateway struct {
    registry *ServiceRegistry
    aiAgent  *AIAgentClient
}

type AIAgentClient struct {
    baseURL string
    client  *http.Client
}

func NewServiceRegistry() *ServiceRegistry {
    return &ServiceRegistry{
        services: map[string]string{
            "productcatalogservice": getEnv("PRODUCT_CATALOG_SERVICE_ADDR", "productcatalogservice:3550"),
            "cartservice":           getEnv("CART_SERVICE_ADDR", "cartservice:7070"),
            "currencyservice":       getEnv("CURRENCY_SERVICE_ADDR", "currencyservice:7000"),
            "recommendationservice": getEnv("RECOMMENDATION_SERVICE_ADDR", "recommendationservice:8080"),
            "checkoutservice":       getEnv("CHECKOUT_SERVICE_ADDR", "checkoutservice:5050"),
            "shippingservice":       getEnv("SHIPPING_SERVICE_ADDR", "shippingservice:50051"),
        },
    }
}

func NewAIGateway() *AIGateway {
    registry := NewServiceRegistry()
    aiAgent := &AIAgentClient{
        baseURL: getEnv("AI_AGENT_SERVICE_ADDR", "ai-agent-service:8080"),
        client:  &http.Client{Timeout: 30 * time.Second},
    }
    
    return &AIGateway{
        registry: registry,
        aiAgent:  aiAgent,
    }
}

func (gw *AIGateway) enhancedProductSearch(w http.ResponseWriter, r *http.Request) {
    query := r.URL.Query().Get("q")
    if query == "" {
        gw.proxyToOriginal(w, r, "productcatalogservice")
        return
    }

    products, err := gw.getProducts()
    if err != nil {
        http.Error(w, err.Error(), http.StatusInternalServerError)
        return
    }

    enhancedResults, err := gw.aiAgent.enhanceSearch(query, products)
    if err != nil {
        log.Printf("AI enhancement failed, falling back: %v", err)
        gw.proxyToOriginal(w, r, "productcatalogservice")
        return
    }

    w.Header().Set("Content-Type", "application/json")
    w.Header().Set("X-AI-Enhanced", "true")
    json.NewEncoder(w).Encode(enhancedResults)
}

func (gw *AIGateway) intelligentCartOptimization(w http.ResponseWriter, r *http.Request) {
    userID := r.Header.Get("X-User-ID")
    if userID == "" {
        userID = "anonymous"
    }

    originalCart, err := gw.getCart(userID)
    if err != nil {
        http.Error(w, err.Error(), http.StatusInternalServerError)
        return
    }

    optimization, err := gw.aiAgent.optimizeCart(userID, originalCart)
    if err != nil {
        log.Printf("Cart optimization failed: %v", err)
        w.Header().Set("Content-Type", "application/json")
        json.NewEncoder(w).Encode(originalCart)
        return
    }

    w.Header().Set("Content-Type", "application/json")
    w.Header().Set("X-Cart-Optimized", "true")
    json.NewEncoder(w).Encode(optimization)
}

func (gw *AIGateway) smartRecommendations(w http.ResponseWriter, r *http.Request) {
    userID := r.URL.Query().Get("user_id")
    productIDs := r.URL.Query()["product_ids"]

    baseRecs, err := gw.getRecommendations(userID, productIDs)
    if err != nil {
        http.Error(w, err.Error(), http.StatusInternalServerError)
        return
    }

    enhancedRecs, err := gw.aiAgent.enhanceRecommendations(userID, baseRecs)
    if err != nil {
        log.Printf("Recommendation enhancement failed: %v", err)
        w.Header().Set("Content-Type", "application/json")
        json.NewEncoder(w).Encode(baseRecs)
        return
    }

    w.Header().Set("Content-Type", "application/json")
    w.Header().Set("X-Recommendations-Enhanced", "true")
    json.NewEncoder(w).Encode(enhancedRecs)
}

func (gw *AIGateway) proxyToOriginal(w http.ResponseWriter, r *http.Request, serviceName string) {
    target, exists := gw.registry.services[serviceName]
    if !exists {
        http.Error(w, "Service not found", http.StatusNotFound)
        return
    }

    url, _ := url.Parse(fmt.Sprintf("http://%s", target))
    proxy := httputil.NewSingleHostReverseProxy(url)
    proxy.ServeHTTP(w, r)
}

func (gw *AIGateway) getProducts() ([]map[string]interface{}, error) {
    conn, err := grpc.Dial(gw.registry.services["productcatalogservice"], grpc.WithTransportCredentials(insecure.NewCredentials()))
    if err != nil {
        return nil, err
    }
    defer conn.Close()

    return []map[string]interface{}{}, nil
}

func (gw *AIGateway) getCart(userID string) (map[string]interface{}, error) {
    conn, err := grpc.Dial(gw.registry.services["cartservice"], grpc.WithTransportCredentials(insecure.NewCredentials()))
    if err != nil {
        return nil, err
    }
    defer conn.Close()

    return map[string]interface{}{}, nil
}

func (gw *AIGateway) getRecommendations(userID string, productIDs []string) ([]map[string]interface{}, error) {
    conn, err := grpc.Dial(gw.registry.services["recommendationservice"], grpc.WithTransportCredentials(insecure.NewCredentials()))
    if err != nil {
        return nil, err
    }
    defer conn.Close()

    return []map[string]interface{}{}, nil
}

func (ai *AIAgentClient) enhanceSearch(query string, products []map[string]interface{}) (map[string]interface{}, error) {
    payload := map[string]interface{}{
        "action": "enhance_search",
        "query":  query,
        "products": products,
    }
    return ai.makeRequest(payload)
}

func (ai *AIAgentClient) optimizeCart(userID string, cart map[string]interface{}) (map[string]interface{}, error) {
    payload := map[string]interface{}{
        "action": "optimize_cart",
        "user_id": userID,
        "cart": cart,
    }
    return ai.makeRequest(payload)
}

func (ai *AIAgentClient) enhanceRecommendations(userID string, recommendations []map[string]interface{}) (map[string]interface{}, error) {
    payload := map[string]interface{}{
        "action": "enhance_recommendations",
        "user_id": userID,
        "recommendations": recommendations,
    }
    return ai.makeRequest(payload)
}

func (ai *AIAgentClient) makeRequest(payload map[string]interface{}) (map[string]interface{}, error) {
    // Implementation for HTTP request to AI agent service
    return map[string]interface{}{}, nil
}

func getEnv(key, defaultValue string) string {
    if value := os.Getenv(key); value != "" {
        return value
    }
    return defaultValue
}

func main() {
    gateway := NewAIGateway()
    
    http.HandleFunc("/api/v1/products/search", gateway.enhancedProductSearch)
    http.HandleFunc("/api/v1/cart/optimize", gateway.intelligentCartOptimization)
    http.HandleFunc("/api/v1/recommendations/smart", gateway.smartRecommendations)
    
    http.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) {
        w.Header().Set("Content-Type", "application/json")
        json.NewEncoder(w).Encode(map[string]string{"status": "healthy", "service": "ai-gateway"})
    })

    port := getEnv("PORT", "8080")
    log.Printf("AI Gateway starting on port %s", port)
    log.Fatal(http.ListenAndServe(":"+port, nil))
}
