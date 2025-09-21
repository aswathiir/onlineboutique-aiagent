import React, { useState, useEffect } from 'react';
import { BarChart3, TrendingUp, Clock, CheckCircle } from 'lucide-react';

type Props = {
  onApiCall: (endpoint: string, data: any) => Promise<void>;
  loading: boolean;
  responseTime: string;
};

export const PerformanceTab: React.FC<Props> = ({ onApiCall, loading, responseTime }) => {
  const [metrics, setMetrics] = useState({
    responseTime: [] as number[],
    successRate: [] as number[],
    throughput: [] as number[],
  });

  useEffect(() => {
    const interval = setInterval(() => {
      setMetrics(prev => ({
        responseTime: [...prev.responseTime.slice(-9), parseFloat(responseTime) || Math.random() * 3],
        successRate: [...prev.successRate.slice(-9), 95 + Math.random() * 5],
        throughput: [...prev.throughput.slice(-9), 50 + Math.random() * 30],
      }));
    }, 2000);

    return () => clearInterval(interval);
  }, [responseTime]);

  const renderChart = (data: number[], color: string, label: string, unit: string) => (
    <div className="bg-gray-50 rounded-lg p-4">
      <h4 className="font-medium mb-3 text-gray-700">{label}</h4>
      <div className="flex items-end space-x-1 h-24">
        {data.map((value, idx) => (
          <div
            key={idx}
            className={`${color} rounded-t transition-all duration-500`}
            style={{
              height: `${Math.max(10, (value / Math.max(...data, 1)) * 80)}%`,
              width: '100%'
            }}
          ></div>
        ))}
      </div>
      <p className="text-sm text-gray-600 mt-2">
        Current: {data[data.length - 1]?.toFixed(1) || '0'}{unit}
      </p>
    </div>
  );

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-xl font-semibold mb-4 flex items-center">
          <BarChart3 className="h-6 w-6 mr-2 text-green-500" />
          📊 Performance Metrics Dashboard
        </h3>

        {/* Real-time Charts */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          {renderChart(metrics.responseTime, 'bg-blue-500', 'Response Time', 's')}
          {renderChart(metrics.successRate, 'bg-green-500', 'Success Rate', '%')}
          {renderChart(metrics.throughput, 'bg-purple-500', 'Requests/min', '')}
        </div>

        {/* Key Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <div className="bg-blue-50 rounded-lg p-4 text-center">
            <Clock className="h-8 w-8 text-blue-500 mx-auto mb-2" />
            <p className="text-2xl font-bold text-blue-600">{responseTime}s</p>
            <p className="text-sm text-gray-600">Avg Response</p>
          </div>
          
          <div className="bg-green-50 rounded-lg p-4 text-center">
            <CheckCircle className="h-8 w-8 text-green-500 mx-auto mb-2" />
            <p className="text-2xl font-bold text-green-600">99.2%</p>
            <p className="text-sm text-gray-600">Success Rate</p>
          </div>
          
          <div className="bg-purple-50 rounded-lg p-4 text-center">
            <TrendingUp className="h-8 w-8 text-purple-500 mx-auto mb-2" />
            <p className="text-2xl font-bold text-purple-600">847</p>
            <p className="text-sm text-gray-600">Requests/hr</p>
          </div>
          
          <div className="bg-yellow-50 rounded-lg p-4 text-center">
            <BarChart3 className="h-8 w-8 text-yellow-500 mx-auto mb-2" />
            <p className="text-2xl font-bold text-yellow-600">6</p>
            <p className="text-sm text-gray-600">Active Agents</p>
          </div>
        </div>

        {/* API Endpoint Performance */}
        <div className="bg-gray-50 rounded-lg p-4">
          <h4 className="font-medium mb-3">API Endpoint Performance</h4>
          <div className="space-y-2">
            {[
              { endpoint: '/concierge/query', avgTime: '1.2s', success: '99.8%' },
              { endpoint: '/events/session', avgTime: '0.8s', success: '99.9%' },
              { endpoint: '/trust/reviews', avgTime: '2.1s', success: '98.5%' },
              { endpoint: '/mcp/tools/*', avgTime: '0.5s', success: '99.9%' },
            ].map((api, idx) => (
              <div key={idx} className="flex justify-between items-center bg-white p-3 rounded">
                <code className="text-sm font-mono text-blue-600">{api.endpoint}</code>
                <div className="flex space-x-4 text-sm">
                  <span className="text-gray-600">{api.avgTime}</span>
                  <span className="text-green-600">{api.success}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Test Button */}
        <div className="mt-6">
          <button
            onClick={() => onApiCall('/concierge/query', { 
              type: 'text', 
              text: 'Performance test query - analyze system metrics' 
            })}
            disabled={loading}
            className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 disabled:opacity-50"
          >
            {loading ? 'Testing...' : 'Run Performance Test'}
          </button>
        </div>
      </div>
    </div>
  );
};
