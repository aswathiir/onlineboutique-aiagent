import React, { useState, useEffect } from 'react';
import { Network, Zap, MessageCircle } from 'lucide-react';

type Props = {
  onApiCall: (endpoint: string, data: any) => Promise<void>;
  loading: boolean;
};

type Agent = {
  id: string;
  name: string;
  status: 'idle' | 'processing' | 'active';
  x: number;
  y: number;
};

export const A2ATab: React.FC<Props> = ({ onApiCall, loading }) => {
  const [agents] = useState<Agent[]>([
    { id: '1', name: 'Concierge', status: 'active', x: 150, y: 100 },
    { id: '2', name: 'Sentiment', status: 'idle', x: 350, y: 80 },
    { id: '3', name: 'Cart Optimizer', status: 'idle', x: 300, y: 200 },
    { id: '4', name: 'Style Advisor', status: 'processing', x: 100, y: 220 },
    { id: '5', name: 'MCP Server', status: 'active', x: 250, y: 150 },
    { id: '6', name: 'Trust Agent', status: 'idle', x: 400, y: 160 },
  ]);

  const [messages, setMessages] = useState<Array<{from: string, to: string, content: string, timestamp: number}>>([]);
  const [activeConnections, setActiveConnections] = useState<Array<{from: string, to: string}>>([]);

  useEffect(() => {
    const interval = setInterval(() => {
      // Simulate message passing
      const fromAgent = agents[Math.floor(Math.random() * agents.length)];
      const toAgent = agents[Math.floor(Math.random() * agents.length)];
      
      if (fromAgent.id !== toAgent.id) {
        const newMessage = {
          from: fromAgent.name,
          to: toAgent.name,
          content: `Coordination request: ${Math.random().toString(36).substring(2, 10)}`,
          timestamp: Date.now()
        };
        
        setMessages(prev => [...prev.slice(-4), newMessage]);
        setActiveConnections(prev => [...prev.slice(-2), { from: fromAgent.id, to: toAgent.id }]);
        
        setTimeout(() => {
          setActiveConnections(prev => prev.filter(conn => 
            !(conn.from === fromAgent.id && conn.to === toAgent.id)
          ));
        }, 2000);
      }
    }, 3000);

    return () => clearInterval(interval);
  }, [agents]);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return '#10b981';
      case 'processing': return '#f59e0b';
      default: return '#6b7280';
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-xl font-semibold mb-4 flex items-center">
          <Network className="h-6 w-6 mr-2 text-blue-500" />
          🔄 A2A Coordination Visualization
        </h3>

        {/* Agent Network Graph */}
        <div className="bg-gray-50 rounded-lg p-4 mb-6">
          <svg width="500" height="300" className="mx-auto">
            {/* Connections */}
            {activeConnections.map((conn, idx) => {
              const fromAgent = agents.find(a => a.id === conn.from);
              const toAgent = agents.find(a => a.id === conn.to);
              if (!fromAgent || !toAgent) return null;
              
              return (
                <line
                  key={idx}
                  x1={fromAgent.x}
                  y1={fromAgent.y}
                  x2={toAgent.x}
                  y2={toAgent.y}
                  stroke="#3b82f6"
                  strokeWidth="2"
                  className="animate-pulse"
                />
              );
            })}
            
            {/* Agent Nodes */}
            {agents.map(agent => (
              <g key={agent.id}>
                <circle
                  cx={agent.x}
                  cy={agent.y}
                  r="20"
                  fill={getStatusColor(agent.status)}
                  className={agent.status === 'processing' ? 'animate-pulse' : ''}
                />
                <text
                  x={agent.x}
                  y={agent.y + 35}
                  textAnchor="middle"
                  className="text-xs font-medium fill-gray-700"
                >
                  {agent.name}
                </text>
                <text
                  x={agent.x}
                  y={agent.y + 5}
                  textAnchor="middle"
                  className="text-xs fill-white font-bold"
                >
                  {agent.id}
                </text>
              </g>
            ))}
          </svg>
        </div>

        {/* Message Log */}
        <div className="bg-gray-50 rounded-lg p-4 mb-4">
          <h4 className="font-medium mb-3 flex items-center">
            <MessageCircle className="h-5 w-5 mr-2 text-green-500" />
            Recent Coordination Messages
          </h4>
          <div className="space-y-2 max-h-32 overflow-y-auto">
            {messages.map((msg, idx) => (
              <div key={idx} className="text-sm bg-white p-2 rounded border">
                <span className="font-medium text-blue-600">{msg.from}</span>
                <span className="text-gray-500"> → </span>
                <span className="font-medium text-green-600">{msg.to}</span>
                <span className="text-gray-600">: {msg.content}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Test Button */}
        <button
          onClick={() => {
            onApiCall('/concierge/query', { 
              type: 'text', 
              text: 'Coordinate with other agents to find the best vintage camera deal' 
            });
            // Simulate coordination activity
            setMessages(prev => [...prev, {
              from: 'Concierge',
              to: 'MCP Server',
              content: 'Request product catalog for vintage cameras',
              timestamp: Date.now()
            }]);
          }}
          disabled={loading}
          className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50 flex items-center"
        >
          <Zap className="h-4 w-4 mr-2" />
          {loading ? 'Coordinating...' : 'Trigger Agent Coordination'}
        </button>
      </div>
    </div>
  );
};
