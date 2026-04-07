import React from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import Navbar from './components/Navbar'
import Dashboard from './pages/Dashboard'
import Clustering from './pages/Clustering'
import Prediction from './pages/Prediction'
import Login from './pages/Login'
import Results from './pages/Results'

function RequireAuth({ children }) {
    const token = localStorage.getItem('admin_token');
    return token ? children : <Navigate to="/login" />;
}

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50 flex flex-col">
        <Routes>
          <Route path="/login" element={<Login />} />
          
          <Route path="/*" element={
            <RequireAuth>
              <>
                <Navbar />
                <div className="container mx-auto px-4 py-8 flex-1">
                  <Routes>
                    <Route path="/" element={<Navigate to="/dashboard" />} />
                    <Route path="/dashboard" element={<Dashboard />} />
                    <Route path="/results/:datasetId" element={<Results />} />
                    
                    {/* Existing Routes */}
                    <Route path="/clustering" element={<Clustering />} />
                    <Route path="/prediction" element={<Prediction />} />
                  </Routes>
                </div>
              </>
            </RequireAuth>
          } />
        </Routes>
      </div>
    </Router>
  )
}

export default App