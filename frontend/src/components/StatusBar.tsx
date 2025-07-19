'use client'

import { CheckCircle, AlertCircle, Loader2 } from 'lucide-react'
import { useEffect, useState } from 'react'
import { apiService, HealthResponse } from '@/lib/api'

export default function StatusBar() {
  const [apiStatus, setApiStatus] = useState<'checking' | 'connected' | 'mock' | 'disconnected'>('checking')
  const [healthData, setHealthData] = useState<HealthResponse | null>(null)

  useEffect(() => {
    checkApiHealth()
  }, [])

  const checkApiHealth = async () => {
    try {
      const response = await apiService.getHealth()
      setHealthData(response)
      setApiStatus(response.model_loaded ? 'connected' : 'mock')
    } catch (error) {
      setApiStatus('disconnected')
      console.error('API health check failed:', error)
    }
  }

  const getStatusIcon = () => {
    switch (apiStatus) {
      case 'connected':
        return <CheckCircle className="w-5 h-5 text-green-500" />
      case 'mock':
        return <AlertCircle className="w-5 h-5 text-yellow-500" />
      case 'disconnected':
        return <AlertCircle className="w-5 h-5 text-red-500" />
      default:
        return <Loader2 className="w-5 h-5 text-gray-500 animate-spin" />
    }
  }

  const getStatusText = () => {
    switch (apiStatus) {
      case 'connected':
        return 'Connected to RL Model'
      case 'mock':
        return 'Using Mock Predictions'
      case 'disconnected':
        return 'API Disconnected'
      default:
        return 'Checking Connection...'
    }
  }

  return (
    <div className="bg-white border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between py-2 sm:py-3">
          <div className="flex items-center space-x-2">
            {getStatusIcon()}
            <span className="text-xs sm:text-sm font-medium text-gray-700">
              {getStatusText()}
            </span>
          </div>
          <button
            onClick={checkApiHealth}
            className="text-xs sm:text-sm text-primary-600 hover:text-primary-700 font-medium px-2 py-1 rounded hover:bg-primary-50"
          >
            Refresh
          </button>
        </div>
      </div>
    </div>
  )
} 