import React, { useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { predictAthlete, clearPrediction } from '../features/athleteSlice'
import AthleteForm from '../components/AthleteForm'
import { Target, Activity, Flame, Clock, CheckCircle, Info } from 'lucide-react'

const Prediction = () => {
	const dispatch = useDispatch()
	const { prediction, loading } = useSelector((state) => state.athlete)

	const handlePredict = (formData) => {
		dispatch(predictAthlete(formData))
	}

	const handleClear = () => {
		dispatch(clearPrediction())
	}

	// Confidence rangini aniqlash
	const getConfidenceColor = (confidence) => {
		if (confidence >= 0.8) return 'text-green-600 bg-green-100'
		if (confidence >= 0.6) return 'text-yellow-600 bg-yellow-100'
		return 'text-red-600 bg-red-100'
	}

	return (
		<div className="max-w-6xl mx-auto">
			<h1 className="text-3xl font-bold text-gray-800 mb-8 flex items-center gap-2">
				<Target className="h-8 w-8 text-blue-600" />
				Athlete Klasterini Aniqlash
			</h1>

			<div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
				{/* Prediction Form */}
				<div className="bg-white rounded-xl shadow-lg p-6">
					<h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
						<Activity className="h-5 w-5 text-blue-600" />
						Athlete Ma'lumotlari
					</h2>
					<AthleteForm onSubmit={handlePredict} loading={loading} />
				</div>

				{/* Prediction Result */}
				<div className="bg-white rounded-xl shadow-lg p-6">
					<h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
						<CheckCircle className="h-5 w-5 text-green-600" />
						Natija
					</h2>

					{prediction?.prediction ? (
						<div className="space-y-6">
							{/* Cluster info */}
							<div
								className="p-6 rounded-xl text-white text-center"
								style={{ backgroundColor: prediction.prediction.cluster_info.color }}
							>
								<span className="text-6xl mb-2 block">
									{prediction.prediction.cluster_info.icon}
								</span>
								<h3 className="text-2xl font-bold mb-1">
									{prediction.prediction.cluster_name}
								</h3>
								<p className="text-sm opacity-90">
									{prediction.prediction.cluster_info.description}
								</p>
							</div>

							{/* Confidence score */}
							<div className="bg-gray-50 p-4 rounded-lg">
								<div className="flex items-center justify-between mb-2">
									<span className="text-sm font-medium text-gray-600">
										Ishonchlilik darajasi:
									</span>
									<span className={`px-3 py-1 rounded-full text-sm font-medium ${getConfidenceColor(prediction.prediction.confidence)}`}>
										{(prediction.prediction.confidence * 100).toFixed(1)}%
									</span>
								</div>
								<div className="w-full bg-gray-200 rounded-full h-2.5">
									<div
										className="bg-blue-600 h-2.5 rounded-full transition-all duration-500"
										style={{ width: `${prediction.prediction.confidence * 100}%` }}
									></div>
								</div>
							</div>

							{/* Characteristics */}
							<div className="space-y-3">
								<h4 className="font-medium text-gray-700 flex items-center gap-2">
									<Info className="h-4 w-4" />
									Klaster xususiyatlari:
								</h4>
								<ul className="space-y-2">
									{prediction.prediction.cluster_info.characteristics?.map((char, index) => (
										<li key={index} className="flex items-start gap-2 text-sm text-gray-600">
											<span className="text-blue-500 mt-1">•</span>
											{char}
										</li>
									))}
								</ul>
							</div>

							{/* Action buttons */}
							<div className="flex gap-3">
								<button
									onClick={handleClear}
									className="flex-1 px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors"
								>
									Yangi So'rov
								</button>
								<button
									onClick={() => window.location.href = '/clustering'}
									className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
								>
									Klasterlarni Ko'rish
								</button>
							</div>
						</div>
					) : (
						<div className="text-center py-12">
							<div className="text-6xl mb-4 text-gray-300">📊</div>
							<p className="text-gray-500">
								Athlete ma'lumotlarini kiriting va natijani ko'ring
							</p>
							<p className="text-sm text-gray-400 mt-2">
								Yosh, vazn, bo'y va boshqa parametrlar asosida klaster aniqlanadi
							</p>
						</div>
					)}
				</div>
			</div>

			{/* Info card */}
			<div className="mt-8 bg-blue-50 border border-blue-200 rounded-lg p-4">
				<div className="flex items-start gap-3">
					<Info className="h-5 w-5 text-blue-600 mt-0.5" />
					<div>
						<h4 className="font-medium text-blue-800 mb-1">Klasterlar haqida</h4>
						<p className="text-sm text-blue-700">
							Har bir athlete vazni, yoqilgan kaloriyasi va boshqa parametrlar asosida
							3 ta klasterga ajratiladi. Bu sizga o'xshash athlete'larni topish va
							trening rejasini optimallashtirish imkonini beradi.
						</p>
					</div>
				</div>
			</div>
		</div>
	)
}

export default Prediction