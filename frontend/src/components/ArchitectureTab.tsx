import React from 'react';
import { Server, Database, Cloud, Globe, Smartphone, Cpu } from 'lucide-react';

type Props = {
  serviceStatus: Record<string, 'Unknown' | 'Healthy' | 'Down'>;
  onApiCall: (endpoint: string, data: any) => Promise<void>;
  loading: boolean;
};

export const ArchitectureTab: React.FC<Props> = ({ serviceStatus, onApiCall, loading }) => {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'Healthy': return '#10b981';
      case 'Down': return '#ef4444';
      default: return '#6b7280';
    }
  };

  const layers = [
    {
      title: 'User Interface Layer',
      icon: Globe,
      color: 'blue',
      services: [
        { name: 'Web Frontend', status: 'Healthy' },
        { name: 'Mobile App', status: 'Healthy' },
        { name: 'Voice Interface', status: 'Healthy' },
      ]
    },
    {
      title: 'AI Enhancement Layer',
      icon: Cpu,
      color: 'green',
      services: [
        { name: 'Concierge', status: serviceStatus.concierge || 'Unknown' },
        { name: 'A2A Coordinator', status: 'Healthy' },
        { name: 'MCP Server', status: serviceStatus.mcp || 'Unknown' },
        { name: 'Style Advisor', status: 'Healthy' },
        { name: 'Sentiment Analyzer', status: 'Healthy' },
        { name: 'Cart Optimizer', status: 'Healthy' },
      ]
    },
    {
      title: 'Original Boutique Services',
      icon: Server,
      color: 'yellow',
      services: [
        { name: 'Product Catalog', status: 'Healthy' },
        { name: 'Cart Service', status: 'Healthy' },
        { name: 'Checkout Service', status: 'Healthy' },
        { name: 'Payment Service', status: 'Healthy' },
        { name: 'Shipping Service', status: 'Healthy' },
        { name: 'Email Service', status: 'Healthy' },
      ]
    },
    {
      title: 'Infrastructure Layer',
      icon: Cloud,
      color: 'purple',
      services: [
        { name: 'Kubernetes Engine', status: 'Healthy' },
        { name: 'Load Balancer', status: 'Healthy' },
        { name: 'Ingress Controller', status: 'Healthy' },
        { name: 'Service Mesh', status: 'Healthy' },
      ]
    }
  ];

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-xl font-semibold mb-4 flex items-center">
          <Database className="h-6 w-6 mr-2 text-purple-500" />
          🏗️ Interactive Architecture Diagram
        </h3>

        <div className="space-y-6">
          {layers.map((layer, layerIdx) => (
            <div key={layerIdx} className="border rounded-lg p-4">
              <h4 className={`font-medium mb-3 flex items-center text-${layer.color}-600`}>
                <layer.icon className={`h-5 w-5 mr-2 text-${layer.color}-500`} />
                {layer.title}
              </h4>
              
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
                {layer.services.map((service, serviceIdx) => (
                  <div
                    key={serviceIdx}
                    className={`p-3 rounded-lg border cursor-pointer transition-all hover:shadow-md ${
                      layer.color === 'blue' ? 'bg-blue-50 border-blue-200 hover:bg-blue-100' :
                      layer.color === 'green' ? 'bg-green-50 border-green-200 hover:bg-green-100' :
                      layer.color === 'yellow' ? 'bg-yellow-50 border-yellow-200 hover:bg-yellow-100' :
                      'bg-purple-50 border-purple-200 hover:bg-purple-100'
                    }`}
                    onClick={() => {
                      if (service.name === 'Concierge') {
                        onApiCall('/concierge/health', {});
                      } else if (service.name === 'MCP Server') {
                        onApiCall('/mcp/health', {});
                      }
                    }}
                  >
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-medium text-gray-700">{service.name}</span>
                      <div
                        className="w-3 h-3 rounded-full"
                        style={{ backgroundColor: getStatusColor(service.status) }}
                      ></div>
                    </div>
                    <p className="text-xs text-gray-500 mt-1">{service.status}</p>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>

        {/* Data Flow Visualization */}
        <div className="mt-6 bg-gray-50 rounded-lg p-4">
          <h4 className="font-medium mb-3">Request Flow</h4>
          <div className="flex items-center justify-between text-sm">
            <div className="flex items-center space-x-2">
              <Globe className="h-4 w-4 text-blue-500" />
              <span>User Request</span>
            </div>
            <div className="text-gray-400">→</div>
            <div className="flex items-center space-x-2">
              <Server className="h-4 w-4 text-green-500" />
              <span>Load Balancer</span>
            </div>
            <div className="text-gray-400">→</div>
            <div className="flex items-center space-x-2">
              <Cpu className="h-4 w-4 text-green-500" />
              <span>AI Agents</span>
            </div>
            <div className="text-gray-400">→</div>
            <div className="flex items-center space-x-2">
              <Database className="h-4 w-4 text-yellow-500" />
              <span>Microservices</span>
            </div>
            <div className="text-gray-400">→</div>
            <div className="flex items-center space-x-2">
              <Smartphone className="h-4 w-4 text-blue-500" />
              <span>Response</span>
            </div>
          </div>
        </div>

        {/* Health Check Button */}
        <div className="mt-6">
          <button
            onClick={async () => {
              await onApiCall('/concierge/health', {});
              await onApiCall('/mcp/health', {});
              await onApiCall('/ai/gateway/health', {});
            }}
            disabled={loading}
            className="px-4 py-2 bg-purple-500 text-white rounded-lg hover:bg-purple-600 disabled:opacity-50"
          >
            {loading ? 'Checking...' : 'Run System Health Check'}
          </button>
        </div>
      </div>
    </div>
  );
};
