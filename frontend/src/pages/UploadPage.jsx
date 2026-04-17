import { useState, useEffect, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import {
  Upload, FileText, Trash2, Loader2, CheckCircle, AlertCircle,
  Brain, Eye, X
} from 'lucide-react';
import { documentsAPI } from '../services/api';

export default function UploadPage() {
  const { token } = useAuth();
  const [documents, setDocuments] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [extracting, setExtracting] = useState(null);
  const [message, setMessage] = useState(null);
  const [loading, setLoading] = useState(true);
  const [previewDoc, setPreviewDoc] = useState(null);
  const fileRef = useRef(null);

  useEffect(() => {
    loadDocuments();
  }, []);

  const loadDocuments = async () => {
    setLoading(true);
    try {
      const res = await documentsAPI.list();
      const data = res.data;
      setDocuments(Array.isArray(data) ? data : data.documents || []);
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!file.name.endsWith('.pdf')) {
      setMessage({ type: 'error', text: 'Only PDF files are supported' });
      return;
    }

    setUploading(true);
    setMessage(null);
    try {
      await documentsAPI.upload(file);
      setMessage({ type: 'success', text: `${file.name} uploaded successfully!` });
      loadDocuments();
    } catch (err) {
      setMessage({ type: 'error', text: err.response?.data?.detail || 'Upload failed' });
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = '';
    }
  };

  const handleDelete = async (docId) => {
    try {
      await documentsAPI.delete(docId);
      setDocuments(docs => docs.filter(d => d.id !== docId));
      setMessage({ type: 'success', text: 'Document deleted' });
    } catch {
      setMessage({ type: 'error', text: 'Failed to delete' });
    }
  };

  const handleExtractConcepts = async (docId) => {
    setExtracting(docId);
    try {
      const res = await documentsAPI.extractConcepts(docId);
      const concepts = res.data.concepts || [];
      setMessage({
        type: 'success',
        text: `Extracted ${concepts.length} concepts! Go to Study Hub to explore them.`,
      });
    } catch {
      setMessage({ type: 'error', text: 'Failed to extract concepts. Ensure AI API key is configured.' });
    } finally {
      setExtracting(null);
    }
  };

  const handlePreview = async (doc) => {
    if (previewDoc?.id === doc.id) {
      setPreviewDoc(null);
      return;
    }
    try {
      const res = await documentsAPI.get(doc.id);
      setPreviewDoc(res.data);
    } catch {
      setMessage({ type: 'error', text: 'Failed to load document' });
    }
  };

  return (
    <div className="animate-fade-in-up">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-white mb-2">Upload Documents</h1>
        <p className="text-dark-400">Upload PDFs to extract learning concepts with AI</p>
      </div>

      {message && (
        <div className={`flex items-center gap-2 px-4 py-3 rounded-lg mb-6 text-sm ${
          message.type === 'success'
            ? 'bg-green-500/10 border border-green-500/30 text-green-400'
            : 'bg-red-500/10 border border-red-500/30 text-red-400'
        }`}>
          {message.type === 'success' ? <CheckCircle size={16} /> : <AlertCircle size={16} />}
          {message.text}
          <button onClick={() => setMessage(null)} className="ml-auto"><X size={14} /></button>
        </div>
      )}

      {/* Upload Area */}
      <div className="bg-dark-800 rounded-xl border-2 border-dashed border-dark-600 hover:border-primary-500/50 transition-all p-8 text-center mb-8">
        <input
          type="file"
          accept=".pdf"
          onChange={handleUpload}
          ref={fileRef}
          className="hidden"
          id="file-upload"
        />
        <label htmlFor="file-upload" className="cursor-pointer">
          {uploading ? (
            <Loader2 className="w-12 h-12 animate-spin text-primary-500 mx-auto mb-4" />
          ) : (
            <Upload className="w-12 h-12 text-dark-500 mx-auto mb-4" />
          )}
          <p className="text-white font-medium mb-1">
            {uploading ? 'Uploading...' : 'Click to upload a PDF'}
          </p>
          <p className="text-dark-400 text-sm">PDF files up to 50MB</p>
        </label>
      </div>

      {/* Documents List */}
      <div>
        <h2 className="text-lg font-semibold text-white mb-4">Your Documents</h2>
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <Loader2 className="w-6 h-6 animate-spin text-primary-500" />
          </div>
        ) : documents.length > 0 ? (
          <div className="space-y-3">
            {documents.map(doc => (
              <div key={doc.id} className="bg-dark-800 rounded-xl border border-dark-700 p-4">
                <div className="flex items-center gap-4">
                  <FileText size={24} className="text-primary-400 shrink-0" />
                  <div className="flex-1 min-w-0">
                    <p className="text-white font-medium truncate">{doc.filename}</p>
                    <p className="text-dark-400 text-sm">
                      Uploaded {doc.upload_date ? new Date(doc.upload_date).toLocaleDateString() : 'recently'}
                    </p>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    <button
                      onClick={() => handlePreview(doc)}
                      className="p-2 rounded-lg bg-dark-700 hover:bg-dark-600 text-dark-400 hover:text-white transition-all"
                      title="Preview"
                    >
                      <Eye size={16} />
                    </button>
                    <button
                      onClick={() => handleExtractConcepts(doc.id)}
                      disabled={extracting === doc.id}
                      className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-primary-600/20 text-primary-400 hover:bg-primary-600/30 transition-all text-sm font-medium disabled:opacity-50"
                    >
                      {extracting === doc.id ? <Loader2 size={14} className="animate-spin" /> : <Brain size={14} />}
                      Extract
                    </button>
                    <button
                      onClick={() => handleDelete(doc.id)}
                      className="p-2 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-400 transition-all"
                      title="Delete"
                    >
                      <Trash2 size={16} />
                    </button>
                  </div>
                </div>
                {previewDoc?.id === doc.id && (
                  <div className="mt-4 p-4 bg-dark-700/50 rounded-lg max-h-60 overflow-y-auto">
                    <p className="text-dark-300 text-sm whitespace-pre-wrap">
                      {previewDoc.content?.slice(0, 2000) || 'No content extracted'}
                      {previewDoc.content?.length > 2000 && '...'}
                    </p>
                  </div>
                )}
              </div>
            ))}
          </div>
        ) : (
          <div className="bg-dark-800 rounded-xl border border-dark-700 p-8 text-center">
            <FileText size={48} className="text-dark-500 mx-auto mb-4" />
            <p className="text-dark-400">No documents uploaded yet</p>
          </div>
        )}
      </div>
    </div>
  );
}
