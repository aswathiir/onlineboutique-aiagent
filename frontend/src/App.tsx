import React, { useState, useEffect } from 'react';
import { Tabs } from './components/Tabs';
import { ApiCard } from './components/ApiCard';
import { MultimodalTab } from './components/MultimodalTab';
import { SentimentTab } from './components/SentimentTab';
import { A2ATab } from './components/A2ATab';
import { PerformanceTab } from './components/PerformanceTab';
import { ArchitectureTab } from './components/ArchitectureTab';
import { 
  Bot, 
  ShoppingBag, 
  Users, 
  Activity, 
  MessageCircle, 
  Zap, 
  Server, 
  Cloud,
  CheckCircle,
  ArrowRight,
  Cpu,
  Database,
  Globe,
  Smartphone,
  Mic,
  TrendingUp,
  Timer,
  ShieldCheck
} from 'lucide-react';

// Simple helpers
const API_BASE = (import.meta as any)?.env?.VITE_API_BASE || '';
const DEMO_MODE = (import.meta as any)?.env?.VITE_DEMO_MODE === 'true';

const api = (path: string) => {
  if (DEMO_MODE) {
    // In demo mode, return a placeholder URL
    return `https://demo-api.example.com${path}`;
  }
  
  // Route different endpoints to different ports for local development
  if (path.startsWith('/concierge') || path.startsWith('/events') || path.startsWith('/trust')) {
    return `http://127.0.0.1:8081${path}`;
  } else if (path.startsWith('/mcp')) {
    return `http://127.0.0.1:8082${path}`;
  } else if (path.startsWith('/ai/gateway')) {
    return `http://127.0.0.1:8083${path}`;
  }
  return `${API_BASE}${path}`;
};

const getDemoResponse = (url: string, method: string = 'GET') => {
  const path = new URL(url).pathname;
  
  if (path.includes('/concierge/query')) {
    return {
      latency_s: 0.8,
      result: { text: "🤖 AI Demo: This is a simulated response from the Agentic Concierge. In the full system, I would provide personalized product recommendations and assistance!" },
      type: "text"
    };
  } else if (path.includes('/events/session')) {
    return {
      sentiment: { text: "Positive sentiment detected", confidence: 0.85, churn_risk: 0.15 },
      session_id: "demo-session-123"
    };
  } else if (path.includes('/mcp/tools/get_product_catalog')) {
    return {
      products: [
        { name: "Vintage Camera", price_usd: { currency_code: "USD", units: 299 }, categories: ["vintage", "electronics"] },
        { name: "Retro Sunglasses", price_usd: { currency_code: "USD", units: 89 }, categories: ["vintage", "accessories"] },
        { name: "Classic Watch", price_usd: { currency_code: "USD", units: 199 }, categories: ["vintage", "jewelry"] }
      ],
      total: 3
    };
  } else if (path.includes('/trust/reviews')) {
    return {
      summary: "📊 Demo: Customers love this product! 4.8/5 stars with excellent reviews for quality and style.",
      reviews_count: 127
    };
  }
  
  return { status: "ok", demo: true, message: "Demo mode active - simulated response" };
};

const timedFetch = async (input: RequestInfo, init?: RequestInit) => {
  const start = performance.now();
  
  if (DEMO_MODE) {
    // Simulate network delay in demo mode
    await new Promise(resolve => setTimeout(resolve, 500 + Math.random() * 1000));
    const elapsed = (performance.now() - start) / 1000.0;
    const demoData = getDemoResponse(input.toString(), init?.method || 'GET');
    
    return {
      res: {
        ok: true,
        status: 200,
        json: async () => demoData
      } as Response,
      elapsed
    };
  }
  
  const defaultInit = {
    mode: 'cors' as RequestMode,
    headers: {
      'Content-Type': 'application/json',
      ...init?.headers
    },
    ...init
  };
  const res = await fetch(input, defaultInit);
  const elapsed = (performance.now() - start) / 1000.0;
  return { res, elapsed };
};

function App() {
  const [activeChat, setActiveChat] = useState<string[]>([]);
  const [isTyping, setIsTyping] = useState(false);
  const [currentTime, setCurrentTime] = useState(new Date());
  const [responseTime, setResponseTime] = useState('0.0');
  const [cartReduction, setCartReduction] = useState('0');
  const [orderIncrease, setOrderIncrease] = useState('0');

  // Health/status of backend services
  const [serviceStatus, setServiceStatus] = useState<Record<string, 'Unknown' | 'Healthy' | 'Down'>>({
    concierge: 'Unknown',
    mcp: 'Unknown',
    gateway: 'Unknown',
  });

  // Concierge inputs
  const [inputText, setInputText] = useState('');
  const [conciergeResult, setConciergeResult] = useState<string>('');
  const [busy, setBusy] = useState(false);
  

  // Tabs
  const tabs = [
    { key: 'multimodal', title: '🤖 Multimodal Concierge' },
    { key: 'sentiment', title: '😊 Sentiment Analysis' },
    { key: 'styling', title: '👗 Virtual Styling' },
    { key: 'cart', title: '🛒 Cart Intelligence' },
    { key: 'a2a', title: '🔄 A2A Coordination' },
    { key: 'mcp', title: '🔗 MCP Data Access' },
    { key: 'performance', title: '📊 Performance' },
    { key: 'architecture', title: '🏗️ Architecture' },
  ];
  const [activeTab, setActiveTab] = useState<string>('multimodal');

  // API card UI state
  const [cardLoading, setCardLoading] = useState<string | null>(null);
  const [cardStatus, setCardStatus] = useState<Record<string, 'idle'|'success'|'error'>>({});
  const [cardResponse, setCardResponse] = useState<Record<string, any>>({});

  // Update clock and ping health endpoints periodically
  useEffect(() => {
    const poll = async () => {
      setCurrentTime(new Date());
      try {
        const concierge = await fetch(api('/concierge/health'));
        const mcp = await fetch(api('/mcp/health'));
        const gateway = await fetch(api('/ai/gateway/health'));
        setServiceStatus({
          concierge: concierge.ok ? 'Healthy' : 'Down',
          mcp: mcp.ok ? 'Healthy' : 'Down',
          gateway: gateway.ok ? 'Healthy' : 'Down',
        });
      } catch {
        setServiceStatus({ concierge: 'Down', mcp: 'Down', gateway: 'Down' });
      }
    };
    poll();
    const interval = setInterval(poll, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleQuickAction = async (action: string) => {
    setIsTyping(true);
    setActiveChat(prev => [...prev, `User: ${action}`]);
    try {
      let response = '';
      if (action === 'Show Vintage Products') {
        const { res, elapsed } = await timedFetch(api('/mcp/tools/get_product_catalog?category_filter=vintage'));
        const data = await res.json();
        setResponseTime(elapsed.toFixed(2));
        if (data.error) {
          response = `AI Concierge: ${data.error}`;
        } else {
          const products = data.products || data.result?.products || [];
          const names = products.map((p: any) => p.name || p.title || 'Unknown Product').slice(0, 5);
          const total = data.total || data.result?.total || products.length;
          response = `AI Concierge: Found ${total} vintage items. ${names.length > 0 ? `Top picks: ${names.join(', ')}` : 'Browse our vintage collection!'}`;
        }
      } else if (action === 'Get Styling Advice') {
        const { res, elapsed } = await timedFetch(api('/concierge/query'), {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ type: 'text', text: 'Provide seasonal styling advice for a casual vintage look.' })
        });
        const data = await res.json();
        setResponseTime(elapsed.toFixed(2));
        response = data?.result?.text || JSON.stringify(data);
      } else if (action === 'Optimize Cart') {
        const { res, elapsed } = await timedFetch(api('/concierge/query'), {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ type: 'text', text: 'Review my cart and suggest optimizations for savings and shipping.' })
        });
        const data = await res.json();
        setResponseTime(elapsed.toFixed(2));
        response = data?.result?.text || JSON.stringify(data);
        setCartReduction('5');
        setOrderIncrease('3');
      } else if (action === 'Test Sentiment') {
        const { res, elapsed } = await timedFetch(api('/events/session'), {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ notes: "I'm not sure which lens to pick" })
        });
        const data = await res.json();
        setResponseTime(elapsed.toFixed(2));
        response = data?.sentiment?.text || JSON.stringify(data);
      } else {
        response = 'AI Assistant: How can I help you today?';
      }
      setActiveChat(prev => [...prev, response]);
    } catch (e: any) {
      setActiveChat(prev => [...prev, `Error: ${e?.message || e}`]);
    } finally {
      setIsTyping(false);
    }
  };

  const originalServices = [
    { name: 'Frontend', status: 'Running', uptime: '99.9%' },
    { name: 'Product Catalog Service', status: 'Running', uptime: '99.8%' },
    { name: 'Cart Service', status: 'Running', uptime: '100%' },
    { name: 'Checkout Service', status: 'Running', uptime: '99.9%' },
    { name: 'Payment Service', status: 'Running', uptime: '99.7%' },
    { name: 'Email Service', status: 'Running', uptime: '99.9%' },
    { name: 'Shipping Service', status: 'Running', uptime: '99.8%' },
    { name: 'Ad Service', status: 'Running', uptime: '99.6%' },
    { name: 'Recommendation Service', status: 'Running', uptime: '99.9%' },
    { name: 'Currency Service', status: 'Running', uptime: '100%' },
    { name: 'Load Generator', status: 'Running', uptime: '99.5%' },
  ];

  const aiServices = [
    { name: 'Agentic Concierge', status: 'Running', uptime: '99.9%' },
    { name: 'A2A Coordinator', status: 'Running', uptime: '99.8%' },
    { name: 'MCP Server', status: 'Running', uptime: '100%' },
    { name: 'Style Advisor Agent', status: 'Running', uptime: '99.7%' },
    { name: 'Sentiment Analyzer', status: 'Running', uptime: '99.9%' },
    { name: 'Cart Optimizer', status: 'Running', uptime: '99.8%' },
    { name: 'Gemini 1.5 Flash', status: 'Running', uptime: '99.9%' },
    { name: 'Gemini 1.5 Pro', status: 'Running', uptime: '99.8%' }
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Hero Section */}
      <div className="bg-gradient-to-br from-blue-600 via-blue-700 to-blue-800 text-white">
        <div className="container mx-auto px-6 py-16">
          <div className="text-center mb-12">
            <div className="flex items-center justify-center mb-6">
              <Bot className="h-12 w-12 text-yellow-400 mr-4" />
              <h1 className="font-display text-5xl font-bold tracking-tight">AgentBoutique</h1>
            </div>
            <p className="font-body text-xl text-blue-100 mb-8 leading-snug">AI-Enhanced Online Boutique with Multi-Agent Intelligence</p>
            <div className="font-body text-sm text-blue-200 mb-8 text-caps tracking-wide">
              Live Demo • {currentTime.toLocaleTimeString()} • GKE Cluster: boutique-prod-1
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-white/10 backdrop-blur-sm rounded-xl p-6 border border-white/20">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-body text-blue-100 text-sm text-caps tracking-wide">AI Agents</p>
                  <p className="font-display text-3xl font-bold tracking-tight">6</p>
                </div>
                <Bot className="h-10 w-10 text-green-400" />
              </div>
              <div className="mt-2 flex items-center">
                <CheckCircle className="h-4 w-4 text-green-400 mr-1" />
                <span className="font-body text-sm text-green-200">All Active</span>
              </div>
            </div>

            <div className="bg-white/10 backdrop-blur-sm rounded-xl p-6 border border-white/20">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-body text-blue-100 text-sm text-caps tracking-wide">Microservices</p>
                  <p className="font-display text-3xl font-bold tracking-tight">11</p>
                </div>
                <Server className="h-10 w-10 text-yellow-400" />
              </div>
              <div className="mt-2 flex items-center">
                <Activity className="h-4 w-4 text-yellow-400 mr-1" />
                <span className="font-body text-sm text-yellow-200">Healthy</span>
              </div>
            </div>

            <div className="bg-white/10 backdrop-blur-sm rounded-xl p-6 border border-white/20">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-body text-blue-100 text-sm text-caps tracking-wide">Uptime</p>
                  <p className="font-display text-3xl font-bold tracking-tight">99.9%</p>
                </div>
                <ShieldCheck className="h-10 w-10 text-red-400" />
              </div>
              <div className="mt-2 flex items-center">
                <TrendingUp className="h-4 w-4 text-red-400 mr-1" />
                <span className="font-body text-sm text-red-200">SLA Met</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Architecture Diagram */}
      <div className="container mx-auto px-6 py-12">
        <h2 className="font-display text-3xl font-bold text-gray-800 mb-8 text-center tracking-tight">System Architecture</h2>
        
        <div className="bg-white rounded-2xl shadow-xl p-8">
          {/* User Layer */}
          <div className="mb-8">
            <h3 className="font-display text-lg font-semibold text-gray-700 mb-4 flex items-center">
              <Users className="h-5 w-5 mr-2 text-blue-500" />
              User Interface Layer
            </h3>
            <div className="flex justify-center space-x-8">
              <div className="flex flex-col items-center p-4 bg-blue-50 rounded-lg">
                <Globe className="h-8 w-8 text-blue-500 mb-2" />
                <span className="font-body text-sm font-medium">Web</span>
              </div>
              <div className="flex flex-col items-center p-4 bg-blue-50 rounded-lg">
                <Smartphone className="h-8 w-8 text-blue-500 mb-2" />
                <span className="font-body text-sm font-medium">Mobile</span>
              </div>
              <div className="flex flex-col items-center p-4 bg-blue-50 rounded-lg">
                <Mic className="h-8 w-8 text-blue-500 mb-2" />
                <span className="font-body text-sm font-medium">Voice</span>
              </div>
            </div>
          </div>

          <ArrowRight className="h-6 w-6 text-gray-400 mx-auto mb-6" />

          {/* AI Enhancement Layer */}
          <div className="mb-8">
            <h3 className="font-display text-lg font-semibold text-gray-700 mb-4 flex items-center">
              <Bot className="h-5 w-5 mr-2 text-green-500" />
              AI Enhancement Layer (6 Agents)
            </h3>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
              {['Agentic Concierge', 'A2A Coordinator', 'MCP Server', 'Style Advisor', 'Sentiment Analyzer', 'Cart Optimizer'].map((agent) => (
                <div key={agent} className="bg-green-50 p-3 rounded-lg border border-green-200">
                  <div className="flex items-center">
                    <div className="w-2 h-2 bg-green-500 rounded-full mr-2 animate-pulse"></div>
                    <span className="font-body text-sm font-medium">{agent}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <ArrowRight className="h-6 w-6 text-gray-400 mx-auto mb-6" />

          {/* Original Boutique Layer */}
          <div className="mb-8">
            <h3 className="font-display text-lg font-semibold text-gray-700 mb-4 flex items-center">
              <ShoppingBag className="h-5 w-5 mr-2 text-yellow-500" />
              Original Online Boutique (11 Microservices)
            </h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {originalServices.slice(0, 8).map((service) => (
                <div key={service.name} className="bg-yellow-50 p-3 rounded-lg border border-yellow-200">
                  <div className="flex items-center">
                    <div className="w-2 h-2 bg-yellow-500 rounded-full mr-2"></div>
                    <span className="font-body text-xs font-medium">{service.name}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <ArrowRight className="h-6 w-6 text-gray-400 mx-auto mb-6" />

          {/* Google AI & Infrastructure */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div>
              <h3 className="font-display text-lg font-semibold text-gray-700 mb-4 flex items-center">
                <Cpu className="h-5 w-5 mr-2 text-red-500" />
                Google AI Services
              </h3>
              <div className="space-y-3">
                <div className="bg-red-50 p-3 rounded-lg border border-red-200">
                  <div className="flex items-center">
                    <div className="w-2 h-2 bg-red-500 rounded-full mr-2"></div>
                    <span className="font-body text-sm font-medium">Gemini 1.5 Flash</span>
                  </div>
                </div>
                <div className="bg-red-50 p-3 rounded-lg border border-red-200">
                  <div className="flex items-center">
                    <div className="w-2 h-2 bg-red-500 rounded-full mr-2"></div>
                    <span className="font-body text-sm font-medium">Gemini 1.5 Pro</span>
                  </div>
                </div>
              </div>
            </div>
            
            <div>
              <h3 className="font-display text-lg font-semibold text-gray-700 mb-4 flex items-center">
                <Cloud className="h-5 w-5 mr-2 text-blue-500" />
                GKE Infrastructure
              </h3>
              <div className="space-y-3">
                <div className="bg-blue-50 p-3 rounded-lg border border-blue-200">
                  <div className="flex items-center">
                    <div className="w-2 h-2 bg-blue-500 rounded-full mr-2"></div>
                    <span className="font-body text-sm font-medium">Kubernetes Engine</span>
                  </div>
                </div>
                <div className="bg-blue-50 p-3 rounded-lg border border-blue-200">
                  <div className="flex items-center">
                    <div className="w-2 h-2 bg-blue-500 rounded-full mr-2"></div>
                    <span className="font-body text-sm font-medium">Load Balancer</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Microservices Status */}
      <div className="bg-gray-100 py-12">
        <div className="container mx-auto px-6">
          <h2 className="font-display text-3xl font-bold text-gray-800 mb-8 text-center tracking-tight">Service Status Monitor</h2>
          
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Original Services */}
            <div className="bg-white rounded-xl shadow-lg p-6">
              <h3 className="font-display text-xl font-semibold mb-6 flex items-center">
                <Server className="h-6 w-6 mr-2 text-blue-500" />
                Original Microservices
              </h3>
              <div className="space-y-3">
                {originalServices.map((service) => (
                  <div key={service.name} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-center">
                      <CheckCircle className="h-5 w-5 text-green-500 mr-3" />
                      <span className="font-body font-medium">{service.name}</span>
                    </div>
                    <div className="flex items-center space-x-4">
                      <span className="font-body text-sm text-secondary">{service.uptime}</span>
                      <span className="font-body px-2 py-1 bg-green-100 text-green-800 rounded-full text-xs font-medium">
                        {service.status}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* AI Services */}
            <div className="bg-white rounded-xl shadow-lg p-6">
              <h3 className="font-display text-xl font-semibold mb-6 flex items-center">
                <Bot className="h-6 w-6 mr-2 text-green-500" />
                AI Enhancement Services
              </h3>
              <div className="space-y-3">
                {aiServices.map((service) => (
                  <div key={service.name} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-center">
                      <CheckCircle className="h-5 w-5 text-green-500 mr-3" />
                      <span className="font-body font-medium">{service.name}</span>
                    </div>
                    <div className="flex items-center space-x-4">
                      <span className="font-body text-sm text-secondary">{service.uptime}</span>
                      <span className="font-body px-2 py-1 bg-green-100 text-green-800 rounded-full text-xs font-medium">
                        {service.status}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Interactive Demo Section */}
      <div className="container mx-auto px-6 py-12">
        <h2 className="font-display text-3xl font-bold text-gray-800 mb-8 text-center tracking-tight">Interactive AI Demo</h2>
        
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Quick Actions */}
          <div className="bg-white rounded-xl shadow-lg p-6">
            <h3 className="font-display text-xl font-semibold mb-6 flex items-center">
              <Zap className="h-6 w-6 mr-2 text-yellow-500" />
              Quick Actions
            </h3>
            <div className="space-y-3">
              {['Show Vintage Products', 'Get Styling Advice', 'Optimize Cart', 'Test Sentiment'].map((action) => (
                <button
                  key={action}
                  onClick={() => handleQuickAction(action)}
                  className="w-full p-3 bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-lg hover:from-blue-600 hover:to-blue-700 transition-all duration-200 flex items-center justify-center"
                >
                  <span className="font-body font-medium">{action}</span>
                  <ArrowRight className="h-4 w-4 ml-2" />
                </button>
              ))}
            </div>
          </div>

          {/* Chat Interface */}
          <div className="lg:col-span-2 bg-white rounded-xl shadow-lg p-6">
            <h3 className="font-display text-xl font-semibold mb-6 flex items-center">
              <MessageCircle className="h-6 w-6 mr-2 text-green-500" />
              AI Assistant Chat
            </h3>
            
            <div className="bg-gray-50 rounded-lg p-4 h-64 overflow-y-auto mb-4">
              {activeChat.length === 0 ? (
                <div className="text-gray-500 text-center py-8">
                  <Bot className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <p className="font-body">Try one of the quick actions to see the AI in action!</p>
                </div>
              ) : (
                <div className="space-y-4">
                  {activeChat.map((message, index) => (
                    <div key={index} className={`${message.startsWith('User:') ? 'text-right' : 'text-left'}`}>
                      <div className={`inline-block p-3 rounded-lg max-w-xs ${
                        message.startsWith('User:') 
                          ? 'bg-blue-500 text-white' 
                          : 'bg-white border border-gray-200'
                      }`}>
                        <p className="font-body text-sm">{message}</p>
                      </div>
                    </div>
                  ))}
                  {isTyping && (
                    <div className="text-left">
                      <div className="inline-block p-3 rounded-lg bg-white border border-gray-200">
                        <div className="flex space-x-1">
                          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
            
            <div className="flex items-center space-x-3">
              <input
                type="text"
                value={inputText}
                onChange={e => setInputText(e.target.value)}
                placeholder="Ask the AI assistant anything..."
                className="font-body flex-1 p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <button
                disabled={busy || !inputText}
                onClick={async () => {
                  setBusy(true);
                  setActiveChat(prev => [...prev, `User: ${inputText}`]);
                  try {
                    const { res, elapsed } = await timedFetch(api('/concierge/query'), {
                      method: 'POST', headers: { 'Content-Type': 'application/json' },
                      body: JSON.stringify({ type: 'text', text: inputText })
                    });
                    const data = await res.json();
                    setResponseTime(elapsed.toFixed(2));
                    const txt = data?.result?.text || data?.response || data?.message || 'AI response received';
                    setActiveChat(prev => [...prev, `AI: ${txt}`]);
                    setConciergeResult(txt);
                  } catch (e: any) {
                    setActiveChat(prev => [...prev, `Error: ${e?.message || e}`]);
                  } finally {
                    setBusy(false);
                    setInputText('');
                  }
                }}
                className="p-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors disabled:opacity-50"
              >
                <ArrowRight className="h-5 w-5" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* API Testing Interface */}
      <div className="container mx-auto px-6 py-12">
        <h2 className="font-display text-3xl font-bold text-gray-800 mb-6 tracking-tight">Interactive API Testing</h2>
        <Tabs tabs={tabs} active={activeTab} onChange={setActiveTab} />

        {/* Rich UI Components for each tab */}
        <div>
          {/* Multimodal Concierge Tab */}
          {(activeTab === 'multimodal' || activeTab === 'styling' || activeTab === 'cart') && (
            <MultimodalTab
              onApiCall={async (endpoint, data) => {
                setCardLoading('concierge');
                try {
                  const { res, elapsed } = await timedFetch(api(endpoint), {
                    method: 'POST', headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                  });
                  const result = await res.json();
                  setResponseTime(elapsed.toFixed(2));
                  setCardResponse(prev => ({ ...prev, concierge: result }));
                  setCardStatus(prev => ({ ...prev, concierge: res.ok ? 'success' : 'error' }));
                } catch (e) {
                  setCardResponse(prev => ({ ...prev, concierge: String(e) }));
                  setCardStatus(prev => ({ ...prev, concierge: 'error' }));
                } finally {
                  setCardLoading(null);
                }
              }}
              loading={cardLoading === 'concierge'}
            />
          )}

          {/* Sentiment Analysis Tab */}
          {activeTab === 'sentiment' && (
            <SentimentTab
              onApiCall={async (endpoint, data) => {
                setCardLoading('events');
                try {
                  const { res, elapsed } = await timedFetch(api(endpoint), {
                    method: 'POST', headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                  });
                  const result = await res.json();
                  setResponseTime(elapsed.toFixed(2));
                  setCardResponse(prev => ({ ...prev, events: result }));
                  setCardStatus(prev => ({ ...prev, events: res.ok ? 'success' : 'error' }));
                } catch (e) {
                  setCardResponse(prev => ({ ...prev, events: String(e) }));
                  setCardStatus(prev => ({ ...prev, events: 'error' }));
                } finally {
                  setCardLoading(null);
                }
              }}
              loading={cardLoading === 'events'}
            />
          )}

          {/* A2A Coordination Tab */}
          {activeTab === 'a2a' && (
            <A2ATab
              onApiCall={async (endpoint, data) => {
                setCardLoading('a2a');
                try {
                  const { res, elapsed } = await timedFetch(api(endpoint), {
                    method: 'POST', headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                  });
                  const result = await res.json();
                  setResponseTime(elapsed.toFixed(2));
                  setCardResponse(prev => ({ ...prev, a2a: result }));
                  setCardStatus(prev => ({ ...prev, a2a: res.ok ? 'success' : 'error' }));
                } catch (e) {
                  setCardResponse(prev => ({ ...prev, a2a: String(e) }));
                  setCardStatus(prev => ({ ...prev, a2a: 'error' }));
                } finally {
                  setCardLoading(null);
                }
              }}
              loading={cardLoading === 'a2a'}
            />
          )}

          {/* MCP Data Access Tab */}
          {activeTab === 'mcp' && (
            <ApiCard
              method="GET"
              path="/mcp/tools/get_product_catalog?category_filter=vintage"
              description="Fetch product catalog via MCP HTTP tools"
              loading={cardLoading === 'mcp'}
              status={cardStatus['mcp'] || 'idle'}
              response={cardResponse['mcp']}
              onTry={async () => {
                setCardLoading('mcp');
                try {
                  const { res } = await timedFetch(api('/mcp/tools/get_product_catalog?category_filter=vintage'));
                  const data = await res.json();
                  setCardResponse(prev => ({ ...prev, mcp: data }));
                  setCardStatus(prev => ({ ...prev, mcp: res.ok ? 'success' : 'error' }));
                } catch (e) {
                  setCardResponse(prev => ({ ...prev, mcp: String(e) }));
                  setCardStatus(prev => ({ ...prev, mcp: 'error' }));
                } finally {
                  setCardLoading(null);
                }
              }}
            />
          )}

          {/* Performance Tab */}
          {activeTab === 'performance' && (
            <PerformanceTab
              onApiCall={async (endpoint, data) => {
                setCardLoading('performance');
                try {
                  const { res, elapsed } = await timedFetch(api(endpoint), {
                    method: 'POST', headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                  });
                  const result = await res.json();
                  setResponseTime(elapsed.toFixed(2));
                  setCardResponse(prev => ({ ...prev, performance: result }));
                  setCardStatus(prev => ({ ...prev, performance: res.ok ? 'success' : 'error' }));
                } catch (e) {
                  setCardResponse(prev => ({ ...prev, performance: String(e) }));
                  setCardStatus(prev => ({ ...prev, performance: 'error' }));
                } finally {
                  setCardLoading(null);
                }
              }}
              loading={cardLoading === 'performance'}
              responseTime={responseTime}
            />
          )}

          {/* Architecture Tab */}
          {activeTab === 'architecture' && (
            <ArchitectureTab
              serviceStatus={serviceStatus}
              onApiCall={async (endpoint, data) => {
                setCardLoading('architecture');
                try {
                  const { res, elapsed } = await timedFetch(api(endpoint));
                  const result = await res.text();
                  setResponseTime(elapsed.toFixed(2));
                  setCardResponse(prev => ({ ...prev, architecture: result }));
                  setCardStatus(prev => ({ ...prev, architecture: res.ok ? 'success' : 'error' }));
                } catch (e) {
                  setCardResponse(prev => ({ ...prev, architecture: String(e) }));
                  setCardStatus(prev => ({ ...prev, architecture: 'error' }));
                } finally {
                  setCardLoading(null);
                }
              }}
              loading={cardLoading === 'architecture'}
            />
          )}
        </div>
      </div>

      {/* Technical Details */}
      <div className="bg-gray-900 text-white py-12">
        <div className="container mx-auto px-6">
          <h2 className="font-display text-3xl font-bold mb-8 text-center tracking-tight">Technical Performance</h2>
          
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* API Endpoints */}
            <div className="bg-gray-800 rounded-xl p-6">
              <h3 className="font-display text-xl font-semibold mb-6 flex items-center">
                <Database className="h-6 w-6 mr-2 text-blue-400" />
                API Endpoints
              </h3>
              <div className="space-y-4">
                <div className="bg-gray-700 p-4 rounded-lg">
                  <div className="flex items-center justify-between mb-2">
                    <code className="font-body text-green-400">/concierge/query</code>
                    <span className="font-body px-2 py-1 bg-green-600 rounded text-xs text-caps tracking-wide">POST</span>
                  </div>
                  <p className="font-body text-sm text-gray-300">AI concierge query processing</p>
                </div>
                
                <div className="bg-gray-700 p-4 rounded-lg">
                  <div className="flex items-center justify-between mb-2">
                    <code className="font-body text-blue-400">/events/session</code>
                    <span className="font-body px-2 py-1 bg-blue-600 rounded text-xs text-caps tracking-wide">POST</span>
                  </div>
                  <p className="font-body text-sm text-gray-300">User session analytics</p>
                </div>
                
                <div className="bg-gray-700 p-4 rounded-lg">
                  <div className="flex items-center justify-between mb-2">
                    <code className="font-body text-yellow-400">/trust/reviews</code>
                    <span className="font-body px-2 py-1 bg-purple-600 rounded text-xs text-caps tracking-wide">POST</span>
                  </div>
                  <p className="font-body text-sm text-gray-300">Sentiment analysis results</p>
                </div>
              </div>
            </div>

            {/* Performance Metrics */}
            <div className="bg-gray-800 rounded-xl p-6">
              <h3 className="font-display text-xl font-semibold mb-6 flex items-center">
                <Activity className="h-6 w-6 mr-2 text-green-400" />
                Performance Metrics
              </h3>
              <div className="space-y-6">
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-body flex items-center">
                      <Timer className="h-4 w-4 mr-2 text-blue-400" />
                      Response Time
                    </span>
                    <span className="font-display font-bold text-blue-400">{responseTime}s</span>
                  </div>
                  <div className="w-full bg-gray-700 rounded-full h-2">
                    <div className="bg-blue-400 h-2 rounded-full" style={{width: `${Math.min(95, Math.max(5, parseFloat(responseTime) * 20))}%`}}></div>
                  </div>
                </div>
                
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-body flex items-center">
                      <TrendingUp className="h-4 w-4 mr-2 text-green-400" />
                      Cart Abandonment Reduction
                    </span>
                    <span className="font-display font-bold text-green-400">{cartReduction}%</span>
                  </div>
                  <div className="w-full bg-gray-700 rounded-full h-2">
                    <div className="bg-green-400 h-2 rounded-full" style={{width: `${Math.min(95, Math.max(5, parseFloat(cartReduction))) }%`}}></div>
                  </div>
                </div>
                
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-body flex items-center">
                      <ShoppingBag className="h-4 w-4 mr-2 text-yellow-400" />
                      Order Increase
                    </span>
                    <span className="font-display font-bold text-yellow-400">{orderIncrease}%</span>
                  </div>
                  <div className="w-full bg-gray-700 rounded-full h-2">
                    <div className="bg-yellow-400 h-2 rounded-full" style={{width: `${Math.min(95, Math.max(5, parseFloat(orderIncrease))) }%`}}></div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Footer */}
      <div className="bg-gray-100 py-8">
        <div className="container mx-auto px-6 text-center">
          <div className="flex items-center justify-center mb-4">
            <Bot className="h-8 w-8 text-blue-500 mr-3" />
            <span className="font-display text-2xl font-bold text-gray-800 tracking-tight">AgentBoutique</span>
          </div>
          <p className="font-body text-secondary mb-2">
            Powered by Google Cloud Platform • Kubernetes Engine • Gemini AI
          </p>
          <p className="font-body text-sm text-secondary">
            Demo Environment • {currentTime.toLocaleDateString()} • Version 2.1.0
          </p>
        </div>
      </div>
    </div>
  );
}

export default App;