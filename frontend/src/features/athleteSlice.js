import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import api from '../api/axios'

export const fetchAthletes = createAsyncThunk(
	'athlete/fetchAthletes',
	async () => {
		const response = await api.get('/athletes')
		return response.data
	}
)

export const fetchClusters = createAsyncThunk(
	'athlete/fetchClusters',
	async () => {
		const response = await api.get('/cluster')
		return response.data
	}
)

export const predictAthlete = createAsyncThunk(
	'athlete/predictAthlete',
	async (athleteData) => {
		const response = await api.post('/predict', athleteData)
		return response.data
	}
)

const initialState = {
	athletes: [],
	clusters: null,
	prediction: null,
	loading: false,
	error: null,
}

const athleteSlice = createSlice({
	name: 'athlete',
	initialState,
	reducers: {
		clearPrediction: (state) => {
			state.prediction = null
		},
	},
	extraReducers: (builder) => {
		builder
			// Fetch athletes
			.addCase(fetchAthletes.pending, (state) => {
				state.loading = true
				state.error = null
			})
			.addCase(fetchAthletes.fulfilled, (state, action) => {
				state.loading = false
				state.athletes = action.payload
			})
			.addCase(fetchAthletes.rejected, (state, action) => {
				state.loading = false
				state.error = action.error.message
			})
			// Fetch clusters
			.addCase(fetchClusters.pending, (state) => {
				state.loading = true
				state.error = null
			})
			.addCase(fetchClusters.fulfilled, (state, action) => {
				state.loading = false
				state.clusters = action.payload
			})
			.addCase(fetchClusters.rejected, (state, action) => {
				state.loading = false
				state.error = action.error.message
			})
			// Predict athlete
			.addCase(predictAthlete.pending, (state) => {
				state.loading = true
				state.error = null
			})
			.addCase(predictAthlete.fulfilled, (state, action) => {
				state.loading = false
				state.prediction = action.payload
			})
			.addCase(predictAthlete.rejected, (state, action) => {
				state.loading = false
				state.error = action.error.message
			})
	},
})

export const { clearPrediction } = athleteSlice.actions
export default athleteSlice.reducer