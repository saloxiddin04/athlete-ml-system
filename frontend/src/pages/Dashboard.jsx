import React, { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { fetchAthletes } from '../features/athleteSlice'
import { Flame, Heart, Clock, UserSearch } from 'lucide-react'

const Dashboard = () => {
	const dispatch = useDispatch()
	const { athletes, loading, error } = useSelector((state) => state.athlete)

	useEffect(() => {
		dispatch(fetchAthletes())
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
				Error: {error}
			</div>
		)
	}

	const stats = [
		{
			title: 'Total Athletes',
			value: athletes?.length || 0,
			icon: UserSearch,
			color: 'bg-blue-500',
		},
		{
			title: 'Avg Calories',
			value: athletes?.length
				? Math.round(athletes.reduce((acc, curr) => acc + curr.Calories_Burned, 0) / athletes.length)
				: 0,
			icon: Flame,
			color: 'bg-orange-500',
		},
		{
			title: 'Avg Heart Rate',
			value: athletes?.length
				? Math.round(athletes.reduce((acc, curr) => acc + curr.Avg_BPM, 0) / athletes.length)
				: 0,
			icon: Heart,
			color: 'bg-red-500',
		},
		{
			title: 'Avg Session',
			value: athletes?.length
				? (athletes.reduce((acc, curr) => acc + curr.Session_Duration, 0) / athletes.length).toFixed(1) + 'h'
				: '0h',
			icon: Clock,
			color: 'bg-green-500',
		},
	]

	return (
		<div>
			<h1 className="text-3xl font-bold mb-8">Athlete Dashboard</h1>

			{/* Stats Cards */}
			<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
				{stats.map((stat, index) => (
					<div key={index} className="bg-white rounded-lg shadow-md p-6">
						<div className="flex items-center justify-between">
							<div>
								<p className="text-gray-500 text-sm">{stat.title}</p>
								<p className="text-2xl font-bold mt-1">{stat.value}</p>
							</div>
							<div className={`${stat.color} p-3 rounded-full`}>
								<stat.icon className="h-6 w-6 text-white" />
							</div>
						</div>
					</div>
				))}
			</div>

			{/* Athletes Table */}
			<div className="bg-white rounded-lg shadow-md overflow-hidden">
				<div className="px-6 py-4 border-b border-gray-200">
					<h2 className="text-xl font-semibold">Athletes List</h2>
				</div>
				<div className="overflow-x-auto">
					<table className="w-full">
						<thead className="bg-gray-50">
						<tr>
							<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Age</th>
							<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Gender</th>
							<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Weight</th>
							<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Height</th>
							<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Avg BPM</th>
							<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Duration</th>
							<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Calories</th>
							<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Workout</th>
						</tr>
						</thead>
						<tbody className="bg-white divide-y divide-gray-200">
						{athletes?.map((athlete, index) => (
							<tr key={index} className="hover:bg-gray-50">
								<td className="px-6 py-4 whitespace-nowrap">{athlete.Age}</td>
								<td className="px-6 py-4 whitespace-nowrap">{athlete.Gender}</td>
								<td className="px-6 py-4 whitespace-nowrap">{athlete.Weight} kg</td>
								<td className="px-6 py-4 whitespace-nowrap">{athlete.Height} m</td>
								<td className="px-6 py-4 whitespace-nowrap">{athlete.Avg_BPM}</td>
								<td className="px-6 py-4 whitespace-nowrap">{athlete.Session_Duration} h</td>
								<td className="px-6 py-4 whitespace-nowrap">{athlete.Calories_Burned}</td>
								<td className="px-6 py-4 whitespace-nowrap">
                    <span className="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-green-100 text-green-800">
                      {athlete.Workout_Type}
                    </span>
								</td>
							</tr>
						))}
						</tbody>
					</table>
				</div>
			</div>
		</div>
	)
}

export default Dashboard