import React from 'react'
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from 'recharts'

const ClusterChart = ({ data }) => {
	if (!data || data.length === 0) {
		return <div className="text-center py-8 text-gray-500">Maʼlumot mavjud emas</div>
	}

	// Cluster ranglari va nomlari
	const clusterConfig = {
		0: { color: '#3B82F6', name: 'Oddiy Athlete', icon: '🏃' },
		1: { color: '#10B981', name: 'Intensiv Athlete', icon: '⚡' },
		2: { color: '#F59E0B', name: 'Kuchli Athlete', icon: '💪' }
	}

	// Cluster bo'yicha count
	const clusterCounts = {}
	data.forEach((item) => {
		const clusterId = item.cluster_id
		clusterCounts[clusterId] = (clusterCounts[clusterId] || 0) + 1
	})

	const chartData = Object.entries(clusterCounts).map(([clusterId, count]) => ({
		id: parseInt(clusterId),
		name: clusterConfig[clusterId]?.name || `Cluster ${clusterId}`,
		icon: clusterConfig[clusterId]?.icon || '📊',
		value: count,
		color: clusterConfig[clusterId]?.color || '#6B7280'
	}))

	const total = chartData.reduce((sum, item) => sum + item.value, 0)

	// Custom tooltip
	const CustomTooltip = ({ active, payload }) => {
		if (active && payload && payload.length) {
			const data = payload[0].payload
			const percentage = ((data.value / total) * 100).toFixed(1)
			return (
				<div className="bg-white p-3 border rounded-lg shadow-lg">
					<p className="font-semibold">{data.icon} {data.name}</p>
					<p className="text-sm text-gray-600">Athlete'lar: {data.value}</p>
					<p className="text-sm text-gray-600">Foiz: {percentage}%</p>
				</div>
			)
		}
		return null
	}

	// Custom legend
	const renderLegend = (props) => {
		const { payload } = props
		return (
			<ul className="flex flex-wrap justify-center gap-4 mt-4">
				{payload.map((entry, index) => {
					const data = chartData.find(d => d.name === entry.value)
					return (
						<li key={`item-${index}`} className="flex items-center">
							<span
								className="w-3 h-3 rounded-full mr-2"
								style={{ backgroundColor: entry.color }}
							/>
							<span className="text-sm">
								{data?.icon} {entry.value} ({((entry.payload?.value / total) * 100).toFixed(1)}%)
							</span>
						</li>
					)
				})}
			</ul>
		)
	}

	return (
		<div className="w-full">
			<ResponsiveContainer width="100%" height={300}>
				<PieChart>
					<Pie
						data={chartData}
						cx="50%"
						cy="50%"
						innerRadius={60}
						outerRadius={100}
						paddingAngle={2}
						dataKey="value"
						labelLine={false}
						label={({ name, percent }) => `${(percent * 100).toFixed(0)}%`}
					>
						{chartData.map((entry, index) => (
							<Cell key={`cell-${index}`} fill={entry.color} />
						))}
					</Pie>
					<Tooltip content={<CustomTooltip />} />
					<Legend content={renderLegend} />
				</PieChart>
			</ResponsiveContainer>

			{/* Umumiy statistika */}
			<div className="mt-4 p-3 bg-gray-50 rounded-lg">
				<p className="text-center text-sm text-gray-600">
					Jami: <span className="font-semibold">{total}</span> ta athlete
				</p>
			</div>
		</div>
	)
}

export default ClusterChart