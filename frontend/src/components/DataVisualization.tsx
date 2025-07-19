'use client'

import { useState, useEffect } from 'react'
import { BarChart3, TrendingUp, Activity, Target, Zap, LineChart } from 'lucide-react'

interface ChartData {
  labels: string[]
  datasets: {
    label: string
    data: number[]
    backgroundColor?: string | string[]
    borderColor?: string | string[]
    borderWidth?: number
    fill?: boolean
  }[]
}

interface ModelMetrics {
  model: string
  train_r2: number
  val_r2: number
  test_r2: number
  mse: number
  mae: number
}

export default function DataVisualization() {
  const [activeTab, setActiveTab] = useState('performance')
  const [chartData, setChartData] = useState<ChartData | null>(null)

  // Sample data - in real app, this would come from API
  const modelMetrics: ModelMetrics[] = [
    {
      model: 'XGBoost',
      train_r2: 0.0845,
      val_r2: -0.0084,
      test_r2: -0.0092,
      mse: 0.0234,
      mae: 0.089
    },
    {
      model: 'Random Forest',
      train_r2: 0.1063,
      val_r2: -0.0030,
      test_r2: -0.0048,
      mse: 0.0218,
      mae: 0.085
    },
    {
      model: 'Neural Network',
      train_r2: 0.2536,
      val_r2: -0.2868,
      test_r2: -0.2272,
      mse: 0.0192,
      mae: 0.078
    },
    {
      model: 'Ensemble',
      train_r2: 0.1909,
      val_r2: -0.0448,
      test_r2: -0.0278,
      mse: 0.0185,
      mae: 0.075
    }
  ]

  const featureImportance = {
    'Data Demand': 0.35,
    'Current Bandwidth': 0.28,
    'Latency': 0.18,
    'Throughput': 0.12,
    'RSRP': 0.07
  }

  const trainingHistory = {
    epochs: Array.from({ length: 50 }, (_, i) => i + 1),
    train_loss: Array.from({ length: 50 }, () => Math.random() * 0.1 + 0.02),
    val_loss: Array.from({ length: 50 }, () => Math.random() * 0.15 + 0.03),
    train_accuracy: Array.from({ length: 50 }, () => Math.random() * 0.2 + 0.8),
    val_accuracy: Array.from({ length: 50 }, () => Math.random() * 0.15 + 0.75)
  }

  const networkMetrics = {
    timestamps: Array.from({ length: 24 }, (_, i) => `${i}:00`),
    bandwidth_utilization: Array.from({ length: 24 }, () => Math.random() * 0.4 + 0.3),
    latency: Array.from({ length: 24 }, () => Math.random() * 20 + 10),
    throughput: Array.from({ length: 24 }, () => Math.random() * 50 + 100),
    signal_strength: Array.from({ length: 24 }, () => Math.random() * 30 - 90)
  }

  useEffect(() => {
    updateChartData()
  }, [activeTab])

  const updateChartData = () => {
    switch (activeTab) {
      case 'performance':
        setChartData({
          labels: modelMetrics.map(m => m.model),
          datasets: [
            {
              label: 'Train R²',
              data: modelMetrics.map(m => m.train_r2),
              backgroundColor: 'rgba(59, 130, 246, 0.8)',
              borderColor: 'rgba(59, 130, 246, 1)',
              borderWidth: 2
            },
            {
              label: 'Validation R²',
              data: modelMetrics.map(m => m.val_r2),
              backgroundColor: 'rgba(16, 185, 129, 0.8)',
              borderColor: 'rgba(16, 185, 129, 1)',
              borderWidth: 2
            },
            {
              label: 'Test R²',
              data: modelMetrics.map(m => m.test_r2),
              backgroundColor: 'rgba(168, 85, 247, 0.8)',
              borderColor: 'rgba(168, 85, 247, 1)',
              borderWidth: 2
            }
          ]
        })
        break
      case 'features':
        setChartData({
          labels: Object.keys(featureImportance),
          datasets: [{
            label: 'Feature Importance',
            data: Object.values(featureImportance),
            backgroundColor: [
              'rgba(239, 68, 68, 0.8)',
              'rgba(245, 101, 101, 0.8)',
              'rgba(251, 146, 60, 0.8)',
              'rgba(251, 191, 36, 0.8)',
              'rgba(34, 197, 94, 0.8)'
            ],
            borderColor: [
              'rgba(239, 68, 68, 1)',
              'rgba(245, 101, 101, 1)',
              'rgba(251, 146, 60, 1)',
              'rgba(251, 191, 36, 1)',
              'rgba(34, 197, 94, 1)'
            ],
            borderWidth: 2
          }]
        })
        break
      case 'training':
        setChartData({
          labels: trainingHistory.epochs.map(e => `Epoch ${e}`),
          datasets: [
            {
              label: 'Training Loss',
              data: trainingHistory.train_loss,
              borderColor: 'rgba(239, 68, 68, 1)',
              backgroundColor: 'rgba(239, 68, 68, 0.1)',
              borderWidth: 2,
              fill: true
            },
            {
              label: 'Validation Loss',
              data: trainingHistory.val_loss,
              borderColor: 'rgba(59, 130, 246, 1)',
              backgroundColor: 'rgba(59, 130, 246, 0.1)',
              borderWidth: 2,
              fill: true
            }
          ]
        })
        break
      case 'network':
        setChartData({
          labels: networkMetrics.timestamps,
          datasets: [
            {
              label: 'Bandwidth Utilization (%)',
              data: networkMetrics.bandwidth_utilization.map(v => v * 100),
              borderColor: 'rgba(16, 185, 129, 1)',
              backgroundColor: 'rgba(16, 185, 129, 0.1)',
              borderWidth: 2,
              fill: false
            },
            {
              label: 'Latency (ms)',
              data: networkMetrics.latency,
              borderColor: 'rgba(245, 101, 101, 1)',
              backgroundColor: 'rgba(245, 101, 101, 0.1)',
              borderWidth: 2,
              fill: false
            }
          ]
        })
        break
    }
  }

  const renderChart = () => {
    if (!chartData) return null

    // Simple chart rendering using CSS and HTML since Chart.js requires additional setup
    return (
      <div className="space-y-4">
        {activeTab === 'performance' && (
          <div className="space-y-4">
            {modelMetrics.map((metric, index) => (
              <div key={metric.model} className="space-y-2">
                <div className="flex justify-between items-center">
                  <span className="font-medium text-gray-700">{metric.model}</span>
                  <span className="text-sm text-gray-500">
                    Best: {Math.max(metric.train_r2, metric.val_r2, metric.test_r2).toFixed(4)}
                  </span>
                </div>
                <div className="grid grid-cols-3 gap-4">
                  <div className="text-center p-3 bg-blue-50 rounded-lg">
                    <div className="text-lg font-bold text-blue-600">{metric.train_r2.toFixed(4)}</div>
                    <div className="text-xs text-gray-600">Train R²</div>
                  </div>
                  <div className="text-center p-3 bg-green-50 rounded-lg">
                    <div className="text-lg font-bold text-green-600">{metric.val_r2.toFixed(4)}</div>
                    <div className="text-xs text-gray-600">Val R²</div>
                  </div>
                  <div className="text-center p-3 bg-purple-50 rounded-lg">
                    <div className="text-lg font-bold text-purple-600">{metric.test_r2.toFixed(4)}</div>
                    <div className="text-xs text-gray-600">Test R²</div>
                  </div>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-3">
                  <div 
                    className="bg-gradient-to-r from-blue-500 via-green-500 to-purple-500 h-3 rounded-full transition-all duration-500"
                    style={{ 
                      width: `${Math.max(0, Math.min(100, Math.max(metric.train_r2, metric.val_r2, metric.test_r2) * 100))}%` 
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        )}

        {activeTab === 'features' && (
          <div className="space-y-4">
            {Object.entries(featureImportance)
              .sort(([,a], [,b]) => b - a)
              .map(([feature, importance], index) => (
                <div key={feature} className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="font-medium text-gray-700">{feature}</span>
                    <span className="text-sm font-bold text-gray-600">{(importance * 100).toFixed(1)}%</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-4">
                    <div 
                      className="bg-gradient-to-r from-red-500 via-orange-500 to-yellow-500 h-4 rounded-full transition-all duration-700"
                      style={{ width: `${importance * 100}%` }}
                    />
                  </div>
                </div>
              ))}
          </div>
        )}

        {activeTab === 'training' && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <h4 className="font-medium text-gray-700">Training Progress</h4>
                <div className="space-y-1">
                  {trainingHistory.epochs.slice(0, 10).map((epoch, index) => (
                    <div key={epoch} className="flex items-center space-x-2">
                      <span className="text-xs text-gray-500 w-12">E{epoch}</span>
                      <div className="flex-1 bg-gray-200 rounded-full h-2">
                        <div 
                          className="bg-red-500 h-2 rounded-full transition-all duration-300"
                          style={{ width: `${(1 - trainingHistory.train_loss[index]) * 100}%` }}
                        />
                      </div>
                      <span className="text-xs text-gray-600 w-12">
                        {(trainingHistory.train_loss[index] * 100).toFixed(1)}%
                      </span>
                    </div>
                  ))}
                </div>
              </div>
              <div className="space-y-2">
                <h4 className="font-medium text-gray-700">Validation Progress</h4>
                <div className="space-y-1">
                  {trainingHistory.epochs.slice(0, 10).map((epoch, index) => (
                    <div key={epoch} className="flex items-center space-x-2">
                      <span className="text-xs text-gray-500 w-12">E{epoch}</span>
                      <div className="flex-1 bg-gray-200 rounded-full h-2">
                        <div 
                          className="bg-blue-500 h-2 rounded-full transition-all duration-300"
                          style={{ width: `${(1 - trainingHistory.val_loss[index]) * 100}%` }}
                        />
                      </div>
                      <span className="text-xs text-gray-600 w-12">
                        {(trainingHistory.val_loss[index] * 100).toFixed(1)}%
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'network' && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <h4 className="font-medium text-gray-700">Bandwidth Utilization</h4>
                <div className="space-y-1">
                  {networkMetrics.timestamps.slice(0, 12).map((time, index) => (
                    <div key={time} className="flex items-center space-x-2">
                      <span className="text-xs text-gray-500 w-8">{time}</span>
                      <div className="flex-1 bg-gray-200 rounded-full h-2">
                        <div 
                          className="bg-green-500 h-2 rounded-full transition-all duration-300"
                          style={{ width: `${networkMetrics.bandwidth_utilization[index] * 100}%` }}
                        />
                      </div>
                      <span className="text-xs text-gray-600 w-12">
                        {(networkMetrics.bandwidth_utilization[index] * 100).toFixed(0)}%
                      </span>
                    </div>
                  ))}
                </div>
              </div>
              <div className="space-y-2">
                <h4 className="font-medium text-gray-700">Latency Trends</h4>
                <div className="space-y-1">
                  {networkMetrics.timestamps.slice(0, 12).map((time, index) => (
                    <div key={time} className="flex items-center space-x-2">
                      <span className="text-xs text-gray-500 w-8">{time}</span>
                      <div className="flex-1 bg-gray-200 rounded-full h-2">
                        <div 
                          className="bg-red-500 h-2 rounded-full transition-all duration-300"
                          style={{ width: `${(networkMetrics.latency[index] / 50) * 100}%` }}
                        />
                      </div>
                      <span className="text-xs text-gray-600 w-12">
                        {networkMetrics.latency[index].toFixed(0)}ms
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    )
  }

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center space-x-2">
          <BarChart3 className="w-6 h-6 text-primary-600" />
          <h2 className="text-xl font-semibold text-gray-900">Data Analytics & Visualizations</h2>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="flex space-x-1 mb-6 bg-gray-100 p-1 rounded-lg">
        {[
          { id: 'performance', label: 'Model Performance', icon: Target },
          { id: 'features', label: 'Feature Importance', icon: Zap },
          { id: 'training', label: 'Training History', icon: TrendingUp },
          { id: 'network', label: 'Network Metrics', icon: Activity }
        ].map((tab) => {
          const Icon = tab.icon
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center space-x-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                activeTab === tab.id
                  ? 'bg-white text-primary-600 shadow-sm'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              <Icon className="w-4 h-4" />
              <span>{tab.label}</span>
            </button>
          )
        })}
      </div>

      {/* Chart Content */}
      <div className="min-h-[400px]">
        {renderChart()}
      </div>

      {/* Summary Stats */}
      <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-4 rounded-lg">
          <div className="text-2xl font-bold text-blue-600">
            {modelMetrics.length}
          </div>
          <div className="text-sm text-blue-700">Models Trained</div>
        </div>
        <div className="bg-gradient-to-br from-green-50 to-green-100 p-4 rounded-lg">
          <div className="text-2xl font-bold text-green-600">
            {Object.keys(featureImportance).length}
          </div>
          <div className="text-sm text-green-700">Features Analyzed</div>
        </div>
        <div className="bg-gradient-to-br from-purple-50 to-purple-100 p-4 rounded-lg">
          <div className="text-2xl font-bold text-purple-600">
            {trainingHistory.epochs.length}
          </div>
          <div className="text-sm text-purple-700">Training Epochs</div>
        </div>
        <div className="bg-gradient-to-br from-orange-50 to-orange-100 p-4 rounded-lg">
          <div className="text-2xl font-bold text-orange-600">
            {networkMetrics.timestamps.length}
          </div>
          <div className="text-sm text-orange-700">Time Points</div>
        </div>
      </div>
    </div>
  )
} 