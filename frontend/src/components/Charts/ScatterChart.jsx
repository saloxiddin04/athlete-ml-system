import React from 'react'
import {
	ScatterChart,
	Scatter,
	XAxis,
	YAxis,
	ZAxis,
	CartesianGrid,
	Tooltip,
	Legend,
	ResponsiveContainer,
} from 'recharts'

const ScatterChartComponent = ({ data }) => {
	if (!data || data.length === 0) {
		return <div className="text-center py-8 text-gray-500">Maʼlumot mavjud emas</div>
	}

	// Cluster ranglari va nomlari
	const clusterConfig = {
		0: {
			color: '#3B82F6', // Blue
			name: 'Oddiy Athlete',
			icon: '🏃'
		},
		1: {
			color: '#10B981', // Green
			name: 'Intensiv Athlete',
			icon: '⚡'
		},
		2: {
			color: '#F59E0B', // Orange
			name: 'Kuchli Athlete',
			icon: '💪'
		}
	}

	// Ma'lumotlarni cluster bo'yicha guruhlash
	const clusters = {}
	data.forEach((item) => {
		const clusterId = item.cluster_id || item.cluster
		if (!clusters[clusterId]) {
			clusters[clusterId] = {
				data: [],
				name: item.cluster_name || clusterConfig[clusterId]?.name || `Cluster ${clusterId}`,
				color: item.cluster_color || clusterConfig[clusterId]?.color || '#6B7280',
				icon: item.cluster_icon || clusterConfig[clusterId]?.icon || '📊'
			}
		}

		// Athlete ma'lumotlarini qo'shish
		const athlete = item.athlete || item
		clusters[clusterId].data.push({
			weight: athlete.Weight || athlete.weight,
			calories: athlete.Calories_Burned || athlete.calories,
			age: athlete.Age || athlete.age,
			name: `${athlete.Gender || ''} - ${athlete.Age || ''} yosh`,
			workout: athlete.Workout_Type || athlete.workout_type
		})
	})

	// Custom tooltip
	const CustomTooltip = ({ active, payload }) => {
		if (active && payload && payload.length) {
			const data = payload[0].payload
			return (
				<div className="bg-white p-3 border rounded-lg shadow-lg">
					<p className="font-semibold text-gray-800">{data.name}</p>
					<p className="text-sm text-gray-600">⚖️ Vazn: {data.weight} kg</p>
					<p className="text-sm text-gray-600">🔥 Kaloriya: {data.calories} cal</p>
					<p className="text-sm text-gray-600">🎯 Mashq: {data.workout || 'Nomaʼlum'}</p>
				</div>
			)
		}
		return null
	}

	return (
		<div className="w-full">
			<ResponsiveContainer width="100%" height={400}>
				<ScatterChart margin={{ top: 20, right: 30, bottom: 40, left: 40 }}>
					<CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />

					<XAxis
						type="number"
						dataKey="weight"
						name="Vazn"
						unit=" kg"
						label={{ value: 'Vazn (kg)', position: 'bottom', offset: 20 }}
						domain={['auto', 'auto']}
					/>

					<YAxis
						type="number"
						dataKey="calories"
						name="Kaloriya"
						unit=" cal"
						label={{ value: 'Yoqilgan kaloriya', angle: -90, position: 'left', offset: 10 }}
					/>

					<ZAxis range={[60, 400]} />

					<Tooltip content={<CustomTooltip />} />

					<Legend
						verticalAlign="top"
						height={36}
						formatter={(value, entry) => {
							const cluster = Object.values(clusters).find(c => c.name === value)
							return <span className="text-sm font-medium">{value}</span>
						}}
					/>

					{Object.entries(clusters).map(([clusterId, cluster]) => (
						<Scatter
							key={clusterId}
							name={cluster.name}
							data={cluster.data}
							fill={cluster.color}
							shape="circle"
							opacity={0.7}
						/>
					))}
				</ScatterChart>
			</ResponsiveContainer>

			{/* Cluster statistikasi */}
			<div className="mt-4 grid grid-cols-1 md:grid-cols-3 gap-3">
				{Object.entries(clusters).map(([clusterId, cluster]) => (
					<div
						key={clusterId}
						className="flex items-center p-2 rounded-lg"
						style={{ backgroundColor: `${cluster.color}10`, borderLeft: `4px solid ${cluster.color}` }}
					>
						<span className="text-2xl mr-2">{cluster.icon}</span>
						<div>
							<p className="font-medium text-sm">{cluster.name}</p>
							<p className="text-xs text-gray-600">{cluster.data.length} ta athlete</p>
						</div>
					</div>
				))}
			</div>
		</div>
	)
}

export default ScatterChartComponent