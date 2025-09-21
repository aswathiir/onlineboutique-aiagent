import React, { useState } from 'react';
import { Upload, Mic, Camera, Send } from 'lucide-react';

type Props = {
  onApiCall: (endpoint: string, data: any) => Promise<void>;
  loading: boolean;
};

export const MultimodalTab: React.FC<Props> = ({ onApiCall, loading }) => {
  const [textInput, setTextInput] = useState('');
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [isRecording, setIsRecording] = useState(false);

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = () => setImagePreview(reader.result as string);
      reader.readAsDataURL(file);
    }
  };

  const simulateRecording = () => {
    setIsRecording(true);
    setTimeout(() => setIsRecording(false), 3000);
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-xl font-semibold mb-4 flex items-center">
          <Camera className="h-6 w-6 mr-2 text-blue-500" />
          🤖 Multimodal Concierge Interface
        </h3>
        
        {/* Text Input */}
        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-2">Text Query</label>
          <div className="flex space-x-2">
            <input
              type="text"
              value={textInput}
              onChange={(e) => setTextInput(e.target.value)}
              placeholder="Ask about products, styling advice, or anything..."
              className="flex-1 p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <button
              onClick={() => onApiCall('/concierge/query', { type: 'text', text: textInput })}
              disabled={loading || !textInput}
              className="px-4 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50"
            >
              <Send className="h-5 w-5" />
            </button>
          </div>
        </div>

        {/* Image Upload */}
        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-2">Image Search</label>
          <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center">
            {imagePreview ? (
              <div className="space-y-3">
                <img src={imagePreview} alt="Preview" className="mx-auto max-h-32 rounded" />
                <button
                  onClick={() => onApiCall('/concierge/query', { type: 'image', text: 'Identify and suggest similar items', image: imagePreview })}
                  disabled={loading}
                  className="px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600 disabled:opacity-50"
                >
                  Analyze Image
                </button>
              </div>
            ) : (
              <div>
                <Upload className="h-12 w-12 text-gray-400 mx-auto mb-2" />
                <p className="text-gray-600 mb-2">Upload an image to search for similar products</p>
                <input
                  type="file"
                  accept="image/*"
                  onChange={handleImageUpload}
                  className="hidden"
                  id="image-upload"
                />
                <label
                  htmlFor="image-upload"
                  className="cursor-pointer px-4 py-2 bg-gray-500 text-white rounded hover:bg-gray-600"
                >
                  Choose Image
                </label>
              </div>
            )}
          </div>
        </div>

        {/* Voice Input */}
        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-2">Voice Query</label>
          <div className="flex items-center space-x-4">
            <button
              onClick={simulateRecording}
              disabled={loading}
              className={`flex items-center px-4 py-3 rounded-lg ${
                isRecording 
                  ? 'bg-red-500 text-white animate-pulse' 
                  : 'bg-gray-500 text-white hover:bg-gray-600'
              } disabled:opacity-50`}
            >
              <Mic className="h-5 w-5 mr-2" />
              {isRecording ? 'Recording...' : 'Start Recording'}
            </button>
            {isRecording && (
              <div className="flex space-x-1">
                <div className="w-2 h-8 bg-red-400 rounded animate-pulse"></div>
                <div className="w-2 h-6 bg-red-400 rounded animate-pulse" style={{animationDelay: '0.1s'}}></div>
                <div className="w-2 h-10 bg-red-400 rounded animate-pulse" style={{animationDelay: '0.2s'}}></div>
                <div className="w-2 h-4 bg-red-400 rounded animate-pulse" style={{animationDelay: '0.3s'}}></div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
