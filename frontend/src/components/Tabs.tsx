import React from 'react';

type Tab = { key: string; title: string };

type Props = {
  tabs: Tab[];
  active: string;
  onChange: (key: string) => void;
};

export const Tabs: React.FC<Props> = ({ tabs, active, onChange }) => {
  return (
    <div className="flex flex-wrap gap-2 mb-4">
      {tabs.map(t => (
        <button
          key={t.key}
          onClick={() => onChange(t.key)}
          className={`px-3 py-2 rounded-lg border text-sm font-medium ${
            active === t.key
              ? 'bg-blue-600 text-white border-blue-700'
              : 'bg-white text-gray-700 border-gray-200 hover:bg-gray-50'
          }`}
        >
          {t.title}
        </button>
      ))}
    </div>
  );
};
