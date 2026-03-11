import { configureStore } from '@reduxjs/toolkit'
import athleteReducer from '../features/athleteSlice'

export const store = configureStore({
	reducer: {
		athlete: athleteReducer,
	},
})