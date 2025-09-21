import React, { useState, useEffect } from 'react';
import { Heart, AlertTriangle, TrendingUp, Users } from 'lucide-react';

type Props = {
  onApiCall: (endpoint: string, data: any) => Promise<void>;
  loading: boolean;
};

export const SentimentTab: React.FC<Props> = ({ onApiCall, loading }) => {
  const [sentiment, setSentiment] = useState(75);
  const [churnRisk, setChurnRisk] = useState(25);
  const [emotions, setEmotions] = useState(['satisfied', 'curious']);

  useEffect(() => {
    const interval = setInterval(() => {
      setSentiment(prev => Math.max(0, Math.min(100, prev + (Math.random() - 0.5) * 10)));
      setChurnRisk(prev => Math.max(0, Math.min(100, prev + (Math.random() - 0.5) * 8)));
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  const getSentimentColor = (value: number) => {
    if (value >= 70) return 'text-green-500';
    if (value >= 40) return 'text-yellow-500';
    return 'text-red-500';
  };

  const getChurnColor = (value: number) => {
    if (value <= 30) return 'text-green-500';
    if (value <= 60) return 'text-yellow-500';
    return 'text-red-500';
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-xl font-semibold mb-4 flex items-center">
          <Heart className="h-6 w-6 mr-2 text-pink-500" />
          😊 Sentiment Analysis Dashboard
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Sentiment Gauge */}
          <div className="bg-gray-50 rounded-lg p-4">
            <h4 className="font-medium mb-3 flex items-center">
              <TrendingUp className="h-5 w-5 mr-2 text-blue-500" />
              Customer Sentiment
            </h4>
            <div className="relative">
              <div className="w-32 h-32 mx-auto">
                <svg className="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                  <circle
                    cx="50"
                    cy="50"
                    r="40"
                    stroke="#e5e7eb"
                    strokeWidth="8"
                    fill="none"
                  />
                  <circle
                    cx="50"
                    cy="50"
                    r="40"
                    stroke={sentiment >= 70 ? '#10b981' : sentiment >= 40 ? '#f59e0b' : '#ef4444'}
                    strokeWidth="8"
                    fill="none"
                    strokeDasharray={`${sentiment * 2.51} 251`}
                    className="transition-all duration-1000"
                  />
                </svg>
                <div className="absolute inset-0 flex items-center justify-center">
                  <span className={`text-2xl font-bold ${getSentimentColor(sentiment)}`}>
                    {sentiment.toFixed(0)}%
                  </span>
                </div>
              </div>
              <p className="text-center text-sm text-gray-600 mt-2">
                {sentiment >= 70 ? 'Positive' : sentiment >= 40 ? 'Neutral' : 'Negative'}
              </p>
            </div>
          </div>

          {/* Churn Risk Thermometer */}
          <div className="bg-gray-50 rounded-lg p-4">
            <h4 className="font-medium mb-3 flex items-center">
              <AlertTriangle className="h-5 w-5 mr-2 text-orange-500" />
              Churn Risk
            </h4>
            <div className="flex items-center justify-center">
              <div className="w-8 h-32 bg-gray-200 rounded-full relative overflow-hidden">
                <div 
                  className={`absolute bottom-0 w-full transition-all duration-1000 ${
                    churnRisk <= 30 ? 'bg-green-500' : churnRisk <= 60 ? 'bg-yellow-500' : 'bg-red-500'
                  }`}
                  style={{ height: `${churnRisk}%` }}
                ></div>
              </div>
              <div className="ml-4">
                <span className={`text-2xl font-bold ${getChurnColor(churnRisk)}`}>
                  {churnRisk.toFixed(0)}%
                </span>
                <p className="text-sm text-gray-600">
                  {churnRisk <= 30 ? 'Low Risk' : churnRisk <= 60 ? 'Medium Risk' : 'High Risk'}
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Emotion Tags */}
        <div className="mt-6">
          <h4 className="font-medium mb-3 flex items-center">
            <Users className="h-5 w-5 mr-2 text-purple-500" />
            Detected Emotions
          </h4>
          <div className="flex flex-wrap gap-2">
            {emotions.map((emotion, idx) => (
              <span
                key={idx}
                className="px-3 py-1 bg-purple-100 text-purple-800 rounded-full text-sm font-medium"
              >
                {emotion}
              </span>
            ))}
          </div>
        </div>

        {/* Test Button */}
        <div className="mt-6">
          <button
            onClick={() => {
              onApiCall('/events/session', { 
                notes: 'Customer seems confused about product options',
                events: [{ type: 'pause', ms: 5000 }]
              });
              // Simulate emotion update
              setEmotions(['confused', 'hesitant']);
              setSentiment(45);
              setChurnRisk(65);
            }}
            disabled={loading}
            className="px-4 py-2 bg-pink-500 text-white rounded-lg hover:bg-pink-600 disabled:opacity-50"
          >
            {loading ? 'Analyzing...' : 'Test Sentiment Analysis'}
          </button>
        </div>
      </div>
    </div>
  );
};
