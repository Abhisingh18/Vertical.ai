import React, { useState } from 'react';
import { UploadCloud, FileText, CheckCircle, AlertCircle } from 'lucide-react';
import { ingestPDF } from '../api';
import { motion } from 'framer-motion';

const Upload = () => {
    const [file, setFile] = useState(null);
    const [status, setStatus] = useState('idle'); // idle, uploading, success, error
    const [message, setMessage] = useState('');

    const handleFileChange = (e) => {
        if (e.target.files) {
            setFile(e.target.files[0]);
        }
    };

    const handleUpload = async () => {
        if (!file) return;
        setStatus('uploading');
        try {
            const result = await ingestPDF(file);
            setStatus('success');
            setMessage(`Ingested: ${result.paper_id} (${result.chunks_count} chunks)`);
        } catch (err) {
            setStatus('error');
            setMessage('Upload failed. Ensure backend is running.');
            console.error(err);
        }
    };

    return (
        <div className="p-8 max-w-2xl mx-auto">
            <h2 className="text-3xl font-bold text-slate-800 mb-6">Ingest Research Papers</h2>

            <div className="bg-white p-10 rounded-2xl shadow-sm border border-slate-200 text-center">
                <div className="border-2 border-dashed border-slate-300 rounded-xl p-8 hover:border-blue-500 transition-colors">
                    <UploadCloud className="mx-auto text-slate-400 mb-4" size={48} />
                    <p className="text-slate-600 mb-4">Drag and drop your PDF here, or click to select</p>
                    <input
                        type="file"
                        accept=".pdf"
                        onChange={handleFileChange}
                        className="block w-full text-sm text-slate-500
              file:mr-4 file:py-2 file:px-4
              file:rounded-full file:border-0
              file:text-sm file:font-semibold
              file:bg-blue-50 file:text-blue-700
              hover:file:bg-blue-100"
                    />
                </div>

                {file && (
                    <div className="mt-6 flex items-center justify-between bg-slate-50 p-4 rounded-lg">
                        <div className="flex items-center gap-3">
                            <FileText className="text-blue-600" />
                            <span className="font-medium text-slate-700">{file.name}</span>
                        </div>
                        <button
                            onClick={handleUpload}
                            disabled={status === 'uploading'}
                            className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
                        >
                            {status === 'uploading' ? 'Processing...' : 'Start Ingestion'}
                        </button>
                    </div>
                )}

                {status === 'success' && (
                    <motion.div
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="mt-4 p-4 bg-green-50 text-green-700 rounded-lg flex items-center gap-2"
                    >
                        <CheckCircle size={20} />
                        {message}
                    </motion.div>
                )}

                {status === 'error' && (
                    <motion.div
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="mt-4 p-4 bg-red-50 text-red-700 rounded-lg flex items-center gap-2"
                    >
                        <AlertCircle size={20} />
                        {message}
                    </motion.div>
                )}
            </div>
        </div>
    );
};

export default Upload;
