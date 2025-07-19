'use client'

import { useState, useEffect, useCallback } from 'react'
import { Send, Zap, TrendingUp } from 'lucide-react'
import { apiService, BandwidthRequest, BandwidthResponse } from '@/lib/api'

export default function BandwidthPredictor() {
  const [formData, setFormData] = useState({
    signal_strength: 75,
    latency: 15,
    data_demand: 100,
    current_bandwidth: 80,
  })
  const [prediction, setPrediction] = useState<BandwidthResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [autoPredict, setAutoPredict] = useState(true)

  const handleInputChange = (field: string, value: number) => {
    setFormData(prev => ({ ...prev, [field]: value }))
  }

  // Debounced prediction function
  const debouncedPredict = useCallback(
    (() => {
      let timeoutId: NodeJS.Timeout
      return async (features: number[]) => {
        clearTimeout(timeoutId)
        timeoutId = setTimeout(async () => {
          if (!autoPredict) return
          
          setLoading(true)
          setError(null)
          
          try {
            const request: BandwidthRequest = { features }
            const response = await apiService.predictBandwidth(request)
            setPrediction(response)
          } catch (err) {
            setError('Failed to get prediction. Please try again.')
            console.error('Prediction error:', err)
          } finally {
            setLoading(false)
          }
        }, 300) // 300ms delay
      }
    })(),
    [autoPredict]
  )

  // Auto-predict when form data changes
  useEffect(() => {
    if (autoPredict) {
      const features = [
        formData.signal_strength,
        formData.latency,
        formData.data_demand,
        formData.current_bandwidth,
      ]
      debouncedPredict(features)
    }
  }, [formData, debouncedPredict, autoPredict])

  // Initial prediction on component mount
  useEffect(() => {
    if (autoPredict && !prediction) {
      const features = [
        formData.signal_strength,
        formData.latency,
        formData.data_demand,
        formData.current_bandwidth,
      ]
      debouncedPredict(features)
    }
  }, []) // Only run on mount

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)

    try {
      const request: BandwidthRequest = {
        features: [
          formData.signal_strength,
          formData.latency,
          formData.data_demand,
          formData.current_bandwidth,
        ]
      }

      const response = await apiService.predictBandwidth(request)
      setPrediction(response)
    } catch (err) {
      setError('Failed to get prediction. Please try again.')
      console.error('Prediction error:', err)
    } finally {
      setLoading(false)
    }
  }

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'text-green-600'
    if (confidence >= 0.6) return 'text-blue-600'
    if (confidence >= 0.4) return 'text-yellow-600'
    return 'text-red-600'
  }

  return (
    <div className="card">
      <div className="flex items-center space-x-2 mb-6">
        <Zap className="w-6 h-6 text-primary-600" />
        <h2 className="text-xl font-semibold text-gray-900">Bandwidth Predictor</h2>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4 sm:space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 sm:gap-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Signal Strength (dBm)
            </label>
            <input
              type="range"
              min="0"
              max="100"
              value={formData.signal_strength}
              onChange={(e) => handleInputChange('signal_strength', Number(e.target.value))}
              className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>0</span>
              <span className="font-medium">{formData.signal_strength}</span>
              <span>100</span>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Latency (ms)
            </label>
            <input
              type="range"
              min="1"
              max="50"
              value={formData.latency}
              onChange={(e) => handleInputChange('latency', Number(e.target.value))}
              className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>1</span>
              <span className="font-medium">{formData.latency}</span>
              <span>50</span>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Data Demand (Mbps)
            </label>
            <input
              type="range"
              min="10"
              max="200"
              value={formData.data_demand}
              onChange={(e) => handleInputChange('data_demand', Number(e.target.value))}
              className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>10</span>
              <span className="font-medium">{formData.data_demand}</span>
              <span>200</span>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Current Bandwidth (Mbps)
            </label>
            <input
              type="range"
              min="0"
              max="150"
              value={formData.current_bandwidth}
              onChange={(e) => handleInputChange('current_bandwidth', Number(e.target.value))}
              className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>0</span>
              <span className="font-medium">{formData.current_bandwidth}</span>
              <span>150</span>
            </div>
          </div>
        </div>

        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <input
              type="checkbox"
              id="auto-predict"
              checked={autoPredict}
              onChange={(e) => setAutoPredict(e.target.checked)}
              className="w-4 h-4 text-primary-600 bg-gray-100 border-gray-300 rounded focus:ring-primary-500"
            />
            <label htmlFor="auto-predict" className="text-sm text-gray-700">
              Auto-predict on slider change
            </label>
          </div>
          
          <button
            type="submit"
            disabled={loading}
            className="btn-primary flex items-center justify-center space-x-2 disabled:opacity-50 px-4 py-2"
          >
            {loading ? (
              <>
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                <span>Predicting...</span>
              </>
            ) : (
              <>
                <Send className="w-4 h-4" />
                <span>Manual Predict</span>
              </>
            )}
          </button>
        </div>
      </form>

      {error && (
        <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg">
          <p className="text-red-700 text-sm">{error}</p>
        </div>
      )}

      {prediction && (
        <div className="mt-6 p-4 bg-gradient-to-r from-primary-50 to-blue-50 rounded-lg border border-primary-200">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center space-x-2">
              <TrendingUp className="w-5 h-5 text-primary-600" />
              <h3 className="text-lg font-semibold text-gray-900">Prediction Result</h3>
              {autoPredict && (
                <span className="px-2 py-1 bg-blue-100 text-blue-700 text-xs rounded-full font-medium animate-pulse">
                  Live Updates
                </span>
              )}
            </div>
            {prediction.prediction_source === 'real' ? (
              <span className="px-2 py-1 bg-green-100 text-green-700 text-xs rounded-full font-medium">
                Real Prediction (ITU Dataset)
              </span>
            ) : (
              <span className="px-2 py-1 bg-yellow-100 text-yellow-700 text-xs rounded-full font-medium">
                Mock Prediction
              </span>
            )}
          </div>
          
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-gray-600">Allocated Bandwidth</p>
              <p className="text-2xl font-bold text-primary-600">
                {prediction.prediction.toFixed(1)} Mbps
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Confidence</p>
              <p className={`text-2xl font-bold ${getConfidenceColor(prediction.confidence)}`}>
                {(prediction.confidence * 100).toFixed(1)}%
              </p>
            </div>
          </div>

          <div className="mt-4 pt-4 border-t border-primary-200">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-gray-600">Model Used</p>
                <p className="text-sm font-medium text-gray-900">{prediction.model_used}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Processing Time</p>
                <p className="text-sm font-medium text-gray-900">{prediction.processing_time_ms.toFixed(1)}ms</p>
              </div>
            </div>
            <div className="mt-3">
              <p className="text-sm text-gray-600">Features Processed</p>
              <p className="text-sm font-medium text-gray-900">{prediction.features_used} features</p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
} 