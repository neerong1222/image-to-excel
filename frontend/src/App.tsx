import React, { useCallback, useState, useRef } from 'react';
import { useDropzone } from 'react-dropzone';
import axios from 'axios';
import { Upload, Eye, FileText, Sheet3, Loader, CheckCircle, AlertCircle } from 'lucide-react';
import './App.css';

interface OCRResult {
  text: string;
  confidence: number;
  tables: Array<{ id: number; data: string[][] }>;
  processing_time: number;
}

interface AppState {
  file: File | null;
  preview: string | null;
  ocrResult: OCRResult | null;
  loading: boolean;
  error: string | null;
  success: boolean;
  editedText: string;
}

export default function App() {
  const [state, setState] = useState<AppState>({
    file: null,
    preview: null,
    ocrResult: null,
    loading: false,
    error: null,
    success: false,
    editedText: '',
  });

  const imageCanvasRef = useRef<HTMLCanvasElement>(null);

  // Handle file drop
  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    if (acceptedFiles.length === 0) return;

    const file = acceptedFiles[0];

    // Validate file
    const validExtensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp'];
    const fileExt = '.' + file.name.split('.').pop()?.toLowerCase();

    if (!validExtensions.includes(fileExt)) {
      setState(prev => ({ ...prev, error: 'Please upload a valid image file (JPG, PNG, GIF, BMP)' }));
      return;
    }

    if (file.size > 50 * 1024 * 1024) {
      setState(prev => ({ ...prev, error: 'File size exceeds 50MB limit' }));
      return;
    }

    // Create preview
    const reader = new FileReader();
    reader.onload = (e) => {
      const preview = e.target?.result as string;
      setState(prev => ({
        ...prev,
        file,
        preview,
        error: null,
        success: false,
      }));
    };
    reader.readAsDataURL(file);
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.jpg', '.jpeg', '.png', '.gif', '.bmp']
    },
    maxFiles: 1,
  });

  // Process image with OCR
  const handleProcessImage = async () => {
    if (!state.file) return;

    setState(prev => ({ ...prev, loading: true, error: null }));

    try {
      const formData = new FormData();
      formData.append('file', state.file);
      formData.append('detect_tables', 'true');

      const response = await axios.post<OCRResult>(
        'http://localhost:8000/api/upload',
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' },
          timeout: 60000,
        }
      );

      setState(prev => ({
        ...prev,
        ocrResult: response.data,
        editedText: response.data.text,
        loading: false,
        success: true,
      }));

      // Auto-hide success message
      setTimeout(() => {
        setState(prev => ({ ...prev, success: false }));
      }, 3000);
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || 'Failed to process image. Ensure backend is running.';
      setState(prev => ({ ...prev, error: errorMsg, loading: false }));
    }
  };

  // Export to Excel
  const handleExportExcel = async () => {
    if (!state.ocrResult) return;

    setState(prev => ({ ...prev, loading: true }));

    try {
      const response = await axios.post(
        'http://localhost:8000/api/export',
        {
          format: 'excel',
          filename: state.file?.name.split('.')[0] || 'export',
          content: state.editedText,
          tables: state.ocrResult.tables,
        },
        {
          responseType: 'blob',
          timeout: 30000,
        }
      );

      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${state.file?.name.split('.')[0] || 'export'}.xlsx`);
      document.body.appendChild(link);
      link.click();
      link.parentNode?.removeChild(link);

      setState(prev => ({ ...prev, loading: false, success: true }));
      setTimeout(() => setState(prev => ({ ...prev, success: false })), 3000);
    } catch (err: any) {
      setState(prev => ({ ...prev, error: 'Failed to export Excel', loading: false }));
    }
  };

  // Export to Word
  const handleExportWord = async () => {
    if (!state.ocrResult) return;

    setState(prev => ({ ...prev, loading: true }));

    try {
      const response = await axios.post(
        'http://localhost:8000/api/export',
        {
          format: 'word',
          filename: state.file?.name.split('.')[0] || 'export',
          content: state.editedText,
          tables: state.ocrResult.tables,
        },
        {
          responseType: 'blob',
          timeout: 30000,
        }
      );

      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${state.file?.name.split('.')[0] || 'export'}.docx`);
      document.body.appendChild(link);
      link.click();
      link.parentNode?.removeChild(link);

      setState(prev => ({ ...prev, loading: false, success: true }));
      setTimeout(() => setState(prev => ({ ...prev, success: false })), 3000);
    } catch (err: any) {
      setState(prev => ({ ...prev, error: 'Failed to export Word', loading: false }));
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-600 via-blue-500 to-purple-600 p-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-white mb-2">Image to Excel/Word</h1>
          <p className="text-blue-100 text-lg">Extract text and tables from images instantly</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Left: Upload & Preview */}
          <div className="bg-white rounded-2xl shadow-2xl p-8">
            <div className="mb-6">
              <h2 className="text-2xl font-bold text-gray-800 mb-4">Step 1: Upload Image</h2>

              {/* Dropzone */}
              {!state.preview ? (
                <div
                  {...getRootProps()}
                  className={`border-3 border-dashed rounded-xl p-12 text-center cursor-pointer transition-all ${
                    isDragActive
                      ? 'border-blue-500 bg-blue-50'
                      : 'border-gray-300 bg-gray-50 hover:border-blue-400'
                  }`}
                >
                  <input {...getInputProps()} />
                  <Upload className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                  <p className="text-gray-700 font-semibold mb-2">
                    {isDragActive ? 'Drop your image here' : 'Drag & drop an image here'}
                  </p>
                  <p className="text-gray-500 text-sm">or click to select (Max 50MB)</p>
                </div>
              ) : (
                <div className="relative">
                  <img src={state.preview} alt="Preview" className="w-full rounded-lg shadow-md max-h-96 object-contain" />
                  <button
                    onClick={() => setState(prev => ({ ...prev, file: null, preview: null, ocrResult: null }))}
                    className="mt-4 w-full bg-gray-300 hover:bg-gray-400 text-gray-800 font-semibold py-2 px-4 rounded-lg transition-colors"
                  >
                    Choose Different Image
                  </button>
                </div>
              )}
            </div>

            {/* Process Button */}
            {state.preview && !state.ocrResult && (
              <button
                onClick={handleProcessImage}
                disabled={state.loading}
                className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-bold py-3 px-6 rounded-lg transition-colors flex items-center justify-center gap-2"
              >
                {state.loading ? (
                  <>
                    <Loader className="w-5 h-5 animate-spin" />
                    Processing...
                  </>
                ) : (
                  <>
                    <Eye className="w-5 h-5" />
                    Extract Text & Tables
                  </>
                )}
              </button>
            )}

            {/* Error Alert */}
            {state.error && (
              <div className="mt-4 bg-red-50 border border-red-200 rounded-lg p-4 flex gap-3">
                <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0" />
                <p className="text-red-700">{state.error}</p>
              </div>
            )}

            {/* Success Alert */}
            {state.success && (
              <div className="mt-4 bg-green-50 border border-green-200 rounded-lg p-4 flex gap-3">
                <CheckCircle className="w-5 h-5 text-green-600 flex-shrink-0" />
                <p className="text-green-700">Success! Ready to export.</p>
              </div>
            )}
          </div>

          {/* Right: Results & Export */}
          <div className="bg-white rounded-2xl shadow-2xl p-8">
            {state.ocrResult ? (
              <>
                <h2 className="text-2xl font-bold text-gray-800 mb-4">Step 2: Review & Edit</h2>

                {/* Confidence Badge */}
                <div className="mb-4">
                  <span className="inline-block bg-blue-100 text-blue-800 px-3 py-1 rounded-full text-sm font-semibold">
                    Confidence: {(state.ocrResult.confidence * 100).toFixed(1)}%
                  </span>
                  <span className="inline-block ml-2 bg-gray-100 text-gray-800 px-3 py-1 rounded-full text-sm font-semibold">
                    {state.ocrResult.processing_time.toFixed(2)}s
                  </span>
                </div>

                {/* Extracted Text */}
                <div className="mb-6">
                  <label className="block text-gray-700 font-semibold mb-2">Extracted Text</label>
                  <textarea
                    value={state.editedText}
                    onChange={(e) => setState(prev => ({ ...prev, editedText: e.target.value }))}
                    className="w-full h-40 border border-gray-300 rounded-lg p-3 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
                  />
                  <p className="text-gray-500 text-xs mt-1">Edit text manually if needed</p>
                </div>

                {/* Tables Info */}
                {state.ocrResult.tables.length > 0 && (
                  <div className="mb-6">
                    <p className="text-gray-700 font-semibold">
                      📊 {state.ocrResult.tables.length} table(s) detected
                    </p>
                  </div>
                )}

                {/* Export Buttons */}
                <div className="flex gap-3">
                  <button
                    onClick={handleExportExcel}
                    disabled={state.loading}
                    className="flex-1 bg-green-600 hover:bg-green-700 disabled:bg-gray-400 text-white font-bold py-3 px-4 rounded-lg transition-colors flex items-center justify-center gap-2"
                  >
                    {state.loading ? (
                      <Loader className="w-5 h-5 animate-spin" />
                    ) : (
                      <Sheet3 className="w-5 h-5" />
                    )}
                    Excel
                  </button>
                  <button
                    onClick={handleExportWord}
                    disabled={state.loading}
                    className="flex-1 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-bold py-3 px-4 rounded-lg transition-colors flex items-center justify-center gap-2"
                  >
                    {state.loading ? (
                      <Loader className="w-5 h-5 animate-spin" />
                    ) : (
                      <FileText className="w-5 h-5" />
                    )}
                    Word
                  </button>
                </div>
              </>
            ) : (
              <div className="flex flex-col items-center justify-center h-full text-center">
                <Eye className="w-16 h-16 text-gray-300 mb-4" />
                <p className="text-gray-500 text-lg font-semibold">
                  {state.preview ? 'Process your image to see results' : 'Upload an image to get started'}
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
