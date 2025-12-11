"use client";

import React, { useState, useRef } from 'react';
import { Upload, X, Film, Loader2, Plus } from 'lucide-react';

export default function UploadPage() {
  const [trend, setTrend] = useState('');
  // Changed from single file to array
  const [videoFiles, setVideoFiles] = useState<File[]>([]); 
  const [isDragging, setIsDragging] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const MAX_FILES = 10;

  // Handle Drag & Drop
  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files) {
      handleFiles(Array.from(e.dataTransfer.files));
    }
  };

  // Handle Manual Selection
  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      handleFiles(Array.from(e.target.files));
    }
  };

  // Core Logic: Add new files to existing list
  const handleFiles = (newFiles: File[]) => {
    const validVideos = newFiles.filter(file => file.type.startsWith('video/'));
    
    if (validVideos.length !== newFiles.length) {
      alert("Some files were skipped because they are not videos.");
    }

    setVideoFiles(prev => {
      const combined = [...prev, ...validVideos];
      if (combined.length > MAX_FILES) {
        alert(`You can only upload up to ${MAX_FILES} videos. Truncating list.`);
        return combined.slice(0, MAX_FILES);
      }
      return combined;
    });
  };

  // Remove specific file by index
  const removeFile = (indexToRemove: number) => {
    setVideoFiles(prev => prev.filter((_, index) => index !== indexToRemove));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (videoFiles.length === 0 || !trend) return;

    setIsLoading(true);

    try {
      const formData = new FormData();
      formData.append('trend_query', trend);
      
      // Append all files with the same key 'videos'
      videoFiles.forEach((file) => {
        formData.append('videos', file); 
      });

      // Update URL to your actual backend port
      const response = await fetch('http://localhost:8000/analyze-trend', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) throw new Error('Upload failed');

      const result = await response.json();
      console.log("Server Response:", result);
      
      alert(`Success! Uploaded ${result.file_count} videos.`);
      setVideoFiles([]);
      setTrend('');

    } catch (error) {
      console.error(error);
      alert("Upload failed.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
      <div className="w-full max-w-2xl bg-white rounded-2xl shadow-xl overflow-hidden border border-gray-100">
        
        <div className="bg-white p-8 border-b border-gray-100">
          <h1 className="text-2xl font-bold text-gray-900">Create Trend Edit</h1>
          <p className="text-gray-500 mt-2">Upload raw clips (Max 10) and set the trend.</p>
        </div>

        <div className="p-8 space-y-6">
          <form onSubmit={handleSubmit}>
            
            {/* Trend Input */}
            <div className="space-y-2 mb-6">
              <label className="block text-sm font-medium text-gray-700">Trend / Context</label>
              <input
                type="text"
                value={trend}
                onChange={(e) => setTrend(e.target.value)}
                placeholder="e.g. High energy gym motivation"
                className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-blue-500 outline-none"
              />
            </div>

            {/* Video Upload Area */}
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <label className="block text-sm font-medium text-gray-700">Source Videos</label>
                <span className="text-xs text-gray-500">{videoFiles.length} / {MAX_FILES} videos selected</span>
              </div>

              {/* Drag Drop Zone */}
              <div
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                onClick={() => videoFiles.length < MAX_FILES && fileInputRef.current?.click()}
                className={`
                  border-2 border-dashed rounded-xl p-8 flex flex-col items-center justify-center transition-all duration-200
                  ${isDragging ? 'border-blue-500 bg-blue-50' : 'border-gray-300 hover:border-gray-400 hover:bg-gray-50'}
                  ${videoFiles.length >= MAX_FILES ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
                `}
              >
                <input
                  type="file"
                  ref={fileInputRef}
                  onChange={handleFileSelect}
                  accept="video/*"
                  multiple // ALLOWS MULTIPLE SELECTION
                  className="hidden"
                  disabled={videoFiles.length >= MAX_FILES}
                />
                <div className="bg-blue-100 p-3 rounded-full mb-3">
                  <Plus className="w-6 h-6 text-blue-600" />
                </div>
                <p className="text-gray-900 font-medium">Add Videos</p>
                <p className="text-gray-400 text-xs mt-1">Drag & drop multiple files</p>
              </div>

              {/* File List */}
              <div className="space-y-2 max-h-60 overflow-y-auto pr-2">
                {videoFiles.map((file, idx) => (
                  <div key={`${file.name}-${idx}`} className="bg-gray-50 border border-gray-200 rounded-lg p-3 flex items-center justify-between animate-in fade-in slide-in-from-bottom-2">
                    <div className="flex items-center space-x-3 overflow-hidden">
                      <div className="bg-gray-200 p-1.5 rounded-md">
                        <Film className="w-4 h-4 text-gray-600" />
                      </div>
                      <span className="text-sm text-gray-700 truncate">{file.name}</span>
                    </div>
                    <button
                      type="button"
                      onClick={() => removeFile(idx)}
                      className="p-1 hover:bg-red-100 rounded-full text-gray-400 hover:text-red-500"
                    >
                      <X className="w-4 h-4" />
                    </button>
                  </div>
                ))}
              </div>
            </div>

            {/* Submit */}
            <button
              type="submit"
              disabled={videoFiles.length === 0 || !trend || isLoading}
              className="w-full mt-8 py-3 px-4 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 text-white rounded-xl font-medium flex items-center justify-center transition-all"
            >
              {isLoading ? <Loader2 className="w-5 h-5 animate-spin mr-2" /> : "Start Processing"}
            </button>

          </form>
        </div>
      </div>
    </div>
  );
}