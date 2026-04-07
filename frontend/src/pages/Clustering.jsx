import React, { useEffect, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { fetchClusters } from '../features/athleteSlice'
import ScatterChart from '../components/Charts/ScatterChart'
import ClusterChart from '../components/Charts/ClusterChart'
import { Info, Users, Flame, Activity } from 'lucide-react'

const Clustering = () => {
	const dispatch = useDispatch()
	const { clusters, loading, error } = useSelector((state) => state.athlete)
	const [selectedCluster, setSelectedCluster] = useState(null)

	useEffect(() => {
		dispatch(fetchClusters())
	}, [dispatch])

	if (loading) {
		return (
			<div className="flex justify-center items-center h-64">
				<div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
			</div>
		)
	}

	if (error) {
		return (
			<div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
				Xatolik: {error}
			</div>
		)
	}

	// Cluster statistikasini olish
	const statistics = clusters?.statistics || {}
	const summary = clusters?.summary || []

	return (
		<div className="space-y-8">
			<div className="flex justify-between items-center">
				<h1 className="text-3xl font-bold text-gray-800">Klaster Tahlili</h1>

				{/* Cluster summary cards */}
				<div className="flex gap-2">
					{summary.map((cluster) => (
						<div
							key={cluster.id}
							className="flex items-center gap-2 px-3 py-1.5 rounded-full cursor-pointer transition-all hover:scale-105"
							style={{
								backgroundColor: `${cluster.color}20`,
								border: `1px solid ${cluster.color}`,
								color: cluster.color
							}}
							onClick={() => setSelectedCluster(cluster.id)}
							onMouseEnter={() => setSelectedCluster(cluster.id)}
							onMouseLeave={() => setSelectedCluster(null)}
						>
							<span>{cluster.icon}</span>
							<span className="text-sm font-medium">{cluster.percentage.toFixed(1)}%</span>
						</div>
					))}
				</div>
			</div>

			<div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
				{/* Scatter Plot */}
				<div className="bg-white rounded-xl shadow-lg p-6">
					<h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
						<Activity className="h-5 w-5 text-blue-600" />
						Athlete Klasterlari (Vazn vs Kaloriya)
					</h2>
					<ScatterChart data={clusters?.clusters || []} />
				</div>

				{/* Cluster Distribution */}
				<div className="bg-white rounded-xl shadow-lg p-6">
					<h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
						<Users className="h-5 w-5 text-green-600" />
						Klaster Distributsiyasi
					</h2>
					<ClusterChart data={clusters?.clusters || []} />
				</div>
			</div>

			{/* Model Comparison Section */}
			{clusters?.model_comparison && clusters.model_comparison.length > 0 && (
				<div className="bg-white rounded-xl shadow-lg p-6">
					<h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
						<Activity className="h-5 w-5 text-indigo-600" />
						Algoritm Solishtirmasi: K-Means va Agglomerative Clustering
					</h2>
					<div className="grid grid-cols-1 md:grid-cols-2 gap-6">
						{clusters.model_comparison.map((model) => (
							<div
								key={model.algorithm}
								className="relative rounded-xl border-2 p-5 transition-all"
								style={{
									borderColor: model.is_best ? '#6366f1' : '#e5e7eb',
									background: model.is_best ? 'linear-gradient(135deg,#eef2ff 0%,#f5f3ff 100%)' : '#f9fafb'
								}}
							>
								{model.is_best && (
									<span className="absolute -top-3 right-4 bg-indigo-600 text-white text-xs font-bold px-3 py-1 rounded-full shadow">
										✓ Tanlangan Model
									</span>
								)}
								<h3 className="text-lg font-bold text-gray-800 mb-4">
									{model.algorithm === 'KMeans' ? '🔵 K-Means' : '🟣 Agglomerative'}
								</h3>
								<div className="space-y-3">
									<div className="flex justify-between items-center p-3 bg-white rounded-lg shadow-sm">
										<div>
											<p className="text-xs text-gray-500 mb-0.5">Silhouette Score</p>
											<p className="text-xs text-gray-400">Yuqori — yaxshiroq (max: 1.0)</p>
										</div>
										<span className="text-xl font-bold" style={{ color: model.is_best ? '#6366f1' : '#374151' }}>
											{model.silhouette_score.toFixed(4)}
										</span>
									</div>
									<div className="flex justify-between items-center p-3 bg-white rounded-lg shadow-sm">
										<div>
											<p className="text-xs text-gray-500 mb-0.5">Davies-Bouldin Score</p>
											<p className="text-xs text-gray-400">Past — yaxshiroq (min: 0)</p>
										</div>
										<span className="text-xl font-bold text-gray-700">
											{model.davies_bouldin_score.toFixed(4)}
										</span>
									</div>
								</div>
							</div>
						))}
					</div>
					<p className="mt-4 text-xs text-gray-400 text-right">
						* Sistem eng yaxshi Silhouette scoreli algoritmni tanlaydi
					</p>
				</div>
			)}

			{/* Dendrogram */}
			{clusters?.dendrogram && (
				<div className="rounded-xl shadow-lg p-6" style={{ background: '#0f172a' }}>
					<h2 className="text-xl font-semibold mb-4 flex items-center gap-2 text-white">
						<Info className="h-5 w-5 text-purple-400" />
						Hierarchical Clustering Dendrogramma
					</h2>
					<div className="overflow-x-auto rounded-lg">
						<img
							src={`data:image/png;base64,${clusters.dendrogram}`}
							alt="Dendrogram"
							className="w-full h-auto"
							style={{ minWidth: '600px' }}
						/>
					</div>
				</div>
			)}

			{/* Cluster Statistics */}
			{Object.keys(statistics).length > 0 && (
				<div className="grid grid-cols-1 md:grid-cols-3 gap-6">
					{Object.entries(statistics).map(([key, stats]) => (
						<div
							key={key}
							className="bg-white rounded-xl shadow-lg overflow-hidden transition-all hover:shadow-xl"
							style={{ borderTop: `4px solid ${stats.color}` }}
						>
							<div className="p-6">
								<div className="flex items-center gap-3 mb-4">
									<span className="text-4xl">{stats.icon}</span>
									<div>
										<h3 className="text-lg font-bold text-gray-800">{stats.name}</h3>
										<p className="text-sm text-gray-500">{stats.description}</p>
									</div>
								</div>

								<div className="grid grid-cols-2 gap-4 mb-4">
									<div className="text-center p-2 bg-gray-50 rounded-lg">
										<p className="text-2xl font-bold text-gray-800">{stats.size}</p>
										<p className="text-xs text-gray-500">Athlete'lar</p>
									</div>
									<div className="text-center p-2 bg-gray-50 rounded-lg">
										<p className="text-2xl font-bold text-gray-800">{stats.percentage.toFixed(1)}%</p>
										<p className="text-xs text-gray-500">Foiz</p>
									</div>
								</div>

								<div className="space-y-2 text-sm">
									<p className="flex justify-between">
										<span className="text-gray-600">O'rtacha yosh:</span>
										<span className="font-semibold">{stats.avg_age.toFixed(1)}</span>
									</p>
									<p className="flex justify-between">
										<span className="text-gray-600">O'rtacha vazn:</span>
										<span className="font-semibold">{stats.avg_weight.toFixed(1)} kg</span>
									</p>
									<p className="flex justify-between">
										<span className="text-gray-600">O'rtacha kaloriya:</span>
										<span className="font-semibold">{stats.avg_calories.toFixed(0)} cal</span>
									</p>
									<p className="flex justify-between">
										<span className="text-gray-600">Mashq davomiyligi:</span>
										<span className="font-semibold">{stats.avg_duration?.toFixed(1)} soat</span>
									</p>
								</div>

								{/* Workout types */}
								{stats.workout_types && (
									<div className="mt-4 pt-4 border-t">
										<p className="text-sm font-medium text-gray-700 mb-2">Mashq turlari:</p>
										<div className="space-y-1">
											{Object.entries(stats.workout_types).map(([type, count]) => (
												<div key={type} className="flex justify-between text-sm">
													<span className="text-gray-600">{type}:</span>
													<span className="font-medium">{count}</span>
												</div>
											))}
										</div>
									</div>
								)}

								{/* Characteristics */}
								{stats.characteristics && (
									<div className="mt-4 pt-4 border-t">
										<p className="text-sm font-medium text-gray-700 mb-2">Xususiyatlari:</p>
										<ul className="space-y-1">
											{stats.characteristics.map((char, i) => (
												<li key={i} className="text-xs text-gray-600 flex items-start gap-1">
													<span className="text-blue-500 mt-0.5">•</span>
													{char}
												</li>
											))}
										</ul>
									</div>
								)}
							</div>
						</div>
					))}
				</div>
			)}
		</div>
	)
}

export default Clustering