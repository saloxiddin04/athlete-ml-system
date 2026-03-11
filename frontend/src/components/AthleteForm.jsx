import React, { useState } from 'react'

const AthleteForm = ({ onSubmit, loading }) => {
	const [formData, setFormData] = useState({
		Age: '',
		Weight: '',
		Height: '',
		Avg_BPM: '',
		Session_Duration: '',
		Calories_Burned: '',
	})

	const handleChange = (e) => {
		setFormData({
			...formData,
			[e.target.name]: e.target.value,
		})
	}

	const handleSubmit = (e) => {
		e.preventDefault()

		// Convert string values to numbers
		const numericData = {
			Age: parseInt(formData.Age),
			Weight: parseFloat(formData.Weight),
			Height: parseFloat(formData.Height),
			Avg_BPM: parseInt(formData.Avg_BPM),
			Session_Duration: parseFloat(formData.Session_Duration),
			Calories_Burned: parseInt(formData.Calories_Burned),
		}

		onSubmit(numericData)
	}

	const inputFields = [
		{ name: 'Age', label: 'Age', type: 'number', min: 18, max: 100 },
		{ name: 'Weight', label: 'Weight (kg)', type: 'number', step: '0.1', min: 30, max: 200 },
		{ name: 'Height', label: 'Height (m)', type: 'number', step: '0.01', min: 1.2, max: 2.5 },
		{ name: 'Avg_BPM', label: 'Average BPM', type: 'number', min: 60, max: 220 },
		{ name: 'Session_Duration', label: 'Session Duration (hours)', type: 'number', step: '0.1', min: 0.1, max: 5 },
		{ name: 'Calories_Burned', label: 'Calories Burned', type: 'number', min: 50, max: 2000 },
	]

	return (
		<form onSubmit={handleSubmit} className="space-y-4">
			{inputFields.map((field) => (
				<div key={field.name}>
					<label htmlFor={field.name} className="block text-sm font-medium text-gray-700 mb-1">
						{field.label}
					</label>
					<input
						type={field.type}
						name={field.name}
						id={field.name}
						value={formData[field.name]}
						onChange={handleChange}
						required
						min={field.min}
						max={field.max}
						step={field.step}
						className="input-field"
					/>
				</div>
			))}

			<button
				type="submit"
				disabled={loading}
				className="btn-primary w-full disabled:opacity-50 disabled:cursor-not-allowed"
			>
				{loading ? 'Predicting...' : 'Predict Cluster'}
			</button>
		</form>
	)
}

export default AthleteForm