import React from 'react';
import { LoadingSpinner } from './LoadingSpinner';

type Props = {
  method: 'GET' | 'POST' | 'PUT' | 'DELETE';
  path: string;
  description?: string;
  onTry: () => Promise<void> | void;
  loading?: boolean;
  status?: 'idle' | 'success' | 'error';
  response?: any;
};

export const ApiCard: React.FC<Props> = ({ method, path, description, onTry, loading, status, response }) => {
  const badgeColor = method === 'GET' ? 'bg-blue-600' : method === 'POST' ? 'bg-green-600' : method === 'PUT' ? 'bg-purple-600' : 'bg-red-600';
  const statusColor = status === 'success' ? 'text-green-500' : status === 'error' ? 'text-red-500' : 'text-gray-400';
  return (
    <div className="bg-gray-800 rounded-xl p-4">
      <div className="flex items-center justify-between mb-2">
        <code className="font-body text-blue-300">{path}</code>
        <span className={`font-body px-2 py-1 ${badgeColor} rounded text-xs text-caps tracking-wide text-white`}>{method}</span>
      </div>
      {description && <p className="font-body text-sm text-gray-300 mb-3">{description}</p>}
      <div className="flex items-center space-x-3">
        <button onClick={() => onTry()} disabled={!!loading} className="px-3 py-2 bg-blue-500 hover:bg-blue-600 text-white rounded disabled:opacity-50 flex items-center space-x-2">
          {loading && <LoadingSpinner size="sm" />}
          <span>{loading ? 'Trying…' : 'Try It Live'}</span>
        </button>
        <span className={`text-sm ${statusColor}`}>{status === 'success' ? 'OK' : status === 'error' ? 'Error' : ''}</span>
      </div>
      {response !== undefined && (
        <pre className="mt-3 text-xs bg-black/40 text-green-200 rounded p-3 overflow-auto max-h-64">
{JSON.stringify(response, null, 2)}
        </pre>
      )}
    </div>
  );
};
