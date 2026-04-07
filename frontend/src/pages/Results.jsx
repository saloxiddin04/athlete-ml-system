import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../api/api';

export default function Results() {
    const { datasetId } = useParams();
    const [results, setResults] = useState([]);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchResults = async () => {
            try {
                const res = await api.get(`/train/results/${datasetId}`);
                setResults(res.data);
            } catch (err) {
                console.error("Failed to load results", err);
            }
        };
        fetchResults();
    }, [datasetId]);

    const bestAlgorithm = results.length > 0 
        ? results.reduce((best, curr) => curr.silhouette_score > best.silhouette_score ? curr : best, results[0])
        : null;

    return (
        <div className="p-6 max-w-5xl mx-auto">
            <button onClick={() => navigate('/dashboard')} className="text-gray-600 font-medium hover:text-blue-600 transition mb-6 inline-block">
                ← Back to Dashboard
            </button>
            <h1 className="text-3xl font-bold mb-8 text-gray-800">Algorithm Comparison Results</h1>

            <div className="bg-white shadow-lg rounded-lg overflow-hidden border border-gray-100 p-2">
                <table className="w-full text-left">
                    <thead className="bg-gray-50">
                        <tr className="border-b border-gray-200">
                            <th className="py-3 px-6 font-semibold text-gray-700">Algorithm</th>
                            <th className="py-3 px-6 font-semibold text-gray-700">Silhouette Score</th>
                            <th className="py-3 px-6 font-semibold text-gray-700">Davies Bouldin Score</th>
                            <th className="py-3 px-6 font-semibold text-gray-700">Clusters</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100">
                        {results.map((r, i) => (
                            <tr key={i} className={`transition-colors ${bestAlgorithm && bestAlgorithm.id === r.id ? 'bg-yellow-50 font-semibold' : 'hover:bg-gray-50'}`}>
                                <td className="py-4 px-6 flex items-center">
                                    {r.algorithm} 
                                    {bestAlgorithm && bestAlgorithm.id === r.id && (
                                        <span className="ml-2 bg-yellow-400 text-yellow-900 text-xs px-2 py-1 rounded-full uppercase tracking-wider">Best</span>
                                    )}
                                </td>
                                <td className="py-4 px-6 text-gray-800">{r.silhouette_score?.toFixed(4) || 'N/A'}</td>
                                <td className="py-4 px-6 text-gray-800">{r.davies_bouldin_score?.toFixed(4) || 'N/A'}</td>
                                <td className="py-4 px-6 text-gray-800">{r.cluster_count}</td>
                            </tr>
                        ))}
                        {results.length === 0 && (
                            <tr><td colSpan={4} className="py-8 text-center text-gray-500">No results found or dataset hasn't been trained yet.</td></tr>
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
