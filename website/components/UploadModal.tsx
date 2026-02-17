import { useState, useRef, ChangeEvent, FormEvent } from 'react';
import { api } from '@/lib/api';

interface UploadModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

export default function UploadModal({ isOpen, onClose, onSuccess }: UploadModalProps) {
  const [files, setFiles] = useState<File[]>([]);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [dragActive, setDragActive] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    const newFiles = Array.from(e.dataTransfer.files).filter(
      file => file.name.endsWith('.json') || file.name.endsWith('.csv')
    );

    if (newFiles.length === 0) {
      setError('Please drop JSON or CSV files');
      return;
    }

    setFiles(prev => [...prev, ...newFiles]);
    setError('');
  };

  const handleFileChange = (e: ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const newFiles = Array.from(e.target.files);
      setFiles(prev => [...prev, ...newFiles]);
      setError('');
    }
  };

  const removeFile = (index: number) => {
    setFiles(prev => prev.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (files.length === 0) {
      setError('Please select files to upload');
      return;
    }

    setUploading(true);
    setError('');

    try {
      await api.uploadLogs(files);
      setFiles([]);
      onSuccess();
      onClose();
    } catch (err) {
      console.error('Upload error:', err);
      setError('Failed to upload logs. Check backend connection.');
    } finally {
      setUploading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-dark-card border border-dark-border rounded-lg max-w-md w-full">
        {/* Header */}
        <div className="border-b border-dark-border p-6 flex items-center justify-between">
          <h2 className="text-xl font-bold">Upload Security Logs</h2>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-300 text-2xl leading-none"
          >
            ×
          </button>
        </div>

        {/* Content */}
        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          {/* Drag Drop Area */}
          <div
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            className={`border-2 border-dashed rounded-lg p-8 text-center transition ${
              dragActive
                ? 'border-primary bg-primary/5'
                : 'border-dark-border bg-dark-bg/50 hover:border-slate-500'
            }`}
          >
            <div className="text-4xl mb-3">📁</div>
            <p className="font-semibold mb-1">Drag and drop files here</p>
            <p className="text-sm text-slate-400 mb-4">
              or click to browse (JSON, CSV)
            </p>
            <input
              ref={fileInputRef}
              type="file"
              multiple
              accept=".json,.csv"
              onChange={handleFileChange}
              className="hidden"
            />
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="btn-primary text-sm"
            >
              Browse Files
            </button>
          </div>

          {/* File List */}
          {files.length > 0 && (
            <div className="bg-dark-bg rounded-lg p-3 max-h-48 overflow-y-auto">
              <p className="text-sm font-semibold text-slate-300 mb-2">
                Selected Files ({files.length}):
              </p>
              <div className="space-y-2">
                {files.map((file, idx) => (
                  <div key={idx} className="flex items-center justify-between text-sm">
                    <span className="text-slate-400 truncate">{file.name}</span>
                    <button
                      type="button"
                      onClick={() => removeFile(idx)}
                      className="text-danger hover:text-red-300 text-lg leading-none"
                    >
                      ×
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Error Message */}
          {error && (
            <div className="bg-red-900/20 border border-red-700 rounded p-3 text-sm text-red-300">
              {error}
            </div>
          )}

          {/* Info */}
          <div className="bg-blue-900/20 border border-blue-700 rounded p-3 text-sm text-blue-300">
            💡 <strong>Tip:</strong> Download sample logs from the dashboard to get started
          </div>

          {/* Buttons */}
          <div className="flex gap-3">
            <button
              type="button"
              onClick={onClose}
              disabled={uploading}
              className="btn-secondary flex-1"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={uploading || files.length === 0}
              className="btn-primary flex-1 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {uploading ? 'Uploading...' : `Upload ${files.length > 0 ? `(${files.length})` : ''}`}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
