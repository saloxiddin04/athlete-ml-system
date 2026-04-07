import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api/api';

export default function Dashboard() {
    const [datasets, setDatasets] = useState([]);
    const [loading, setLoading] = useState(false);
    const [uploading, setUploading] = useState(false);
    const navigate = useNavigate();

    const loadDatasets = async () => {
        try {
            const res = await api.get('/datasets/');
            setDatasets(res.data);
        } catch (err) {
            console.error("Failed to load datasets:", err);
        }
    };

    useEffect(() => {
        loadDatasets();
    }, []);

    const handleUpload = async (e) => {
        const file = e.target.files[0];
        if (!file) return;

        const formData = new FormData();
        formData.append('file', file);
        setUploading(true);
        try {
            await api.post('/datasets/upload', formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
            loadDatasets();
        } catch (err) {
            alert('Upload failed: ' + (err.response?.data?.detail || err.message));
        } finally {
            setUploading(false);
        }
    };

    const handleTrain = async () => {
        setLoading(true);
        try {
            await api.post('/train/');
            alert('Training complete!');
            loadDatasets();
        } catch (err) {
            alert('Training failed: ' + (err.response?.data?.detail || err.message));
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="p-6 max-w-6xl mx-auto">
            <div className="flex justify-between items-center mb-8">
                <h1 className="text-3xl font-bold text-gray-800">Datasets Management</h1>
                <div className="space-x-4 flex">
                    <label className={"cursor-pointer px-4 py-2 rounded shadow transition text-white " + (uploading ? "bg-gray-400" : "bg-green-600 hover:bg-green-700")}>
                        {uploading ? 'Uploading...' : 'Upload CSV'}
                        <input type="file" className="hidden" accept=".csv" onChange={handleUpload} disabled={uploading} />
                    </label>
                    <button 
                        onClick={handleTrain} 
                        disabled={loading}
                        className="bg-blue-600 text-white px-4 py-2 rounded shadow hover:bg-blue-700 transition disabled:opacity-50"
                    >
                        {loading ? 'Training...' : 'Train Models'}
                    </button>
                </div>
            </div>

            <div className="bg-white shadow-lg rounded-lg overflow-hidden border border-gray-100">
                <table className="w-full text-left border-collapse">
                    <thead className="bg-gray-50 border-b border-gray-200">
                        <tr>
                            <th className="py-3 px-6 text-gray-700 font-semibold">Dataset</th>
                            <th className="py-3 px-6 text-gray-700 font-semibold">Rows</th>
                            <th className="py-3 px-6 text-gray-700 font-semibold">Cols</th>
                            <th className="py-3 px-6 text-gray-700 font-semibold">Uploaded</th>
                            <th className="py-3 px-6 text-gray-700 font-semibold">Trained</th>
                            <th className="py-3 px-6 text-gray-700 font-semibold">Actions</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100">
                        {datasets.map(ds => (
                            <tr key={ds.id} className="hover:bg-blue-50 transition-colors">
                                <td className="py-3 px-6">{ds.filename}</td>
                                <td className="py-3 px-6">{ds.row_count}</td>
                                <td className="py-3 px-6">{ds.column_count}</td>
                                <td className="py-3 px-6">{new Date(ds.uploaded_at).toLocaleDateString()}</td>
                                <td className="py-3 px-6">{ds.is_trained ? '✅' : '❌'}</td>
                                <td className="py-3 px-6">
                                    {ds.is_trained && (
                                        <button 
                                            onClick={() => navigate(`/results/${ds.id}`)}
                                            className="text-blue-600 font-medium hover:text-blue-800 hover:underline"
                                        >
                                            View Results
                                        </button>
                                    )}
                                </td>
                            </tr>
                        ))}
                        {datasets.length === 0 && (
                            <tr>
                                <td colSpan="6" className="py-8 text-center text-gray-500 italic">No datasets uploaded yet. Upload a CSV to get started.</td>
                            </tr>
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    );
}