import React from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import Navbar from './components/Navbar'
import Dashboard from './pages/Dashboard'
import Clustering from './pages/Clustering'
import Prediction from './pages/Prediction'

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="container mx-auto px-4 py-8">
          <Routes>
            <Route path="/" element={<Navigate to="/dashboard" />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/clustering" element={<Clustering />} />
            <Route path="/prediction" element={<Prediction />} />
          </Routes>
        </div>
      </div>
    </Router>
  )
}

export default App