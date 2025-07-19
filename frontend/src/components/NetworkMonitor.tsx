'use client'

import { useState, useEffect } from 'react'
import { Activity, Wifi, Clock, Database } from 'lucide-react'

interface NetworkMetrics {
  signal_strength: number
  latency: number
  throughput: number
  packet_loss: number
  bandwidth_utilization: number
  connection_quality: 'excellent' | 'good' | 'fair' | 'poor'
}

export default function NetworkMonitor() {
  const [metrics, setMetrics] = useState<NetworkMetrics>({
    signal_strength: 85,
    latency: 12,
    throughput: 95,
    packet_loss: 0.2,
    bandwidth_utilization: 78,
    connection_quality: 'excellent'
  })

  useEffect(() => {
    const interval = setInterval(() => {
      // Simulate real-time updates
      setMetrics(prev => ({
        signal_strength: Math.max(60, Math.min(100, prev.signal_strength + (Math.random() - 0.5) * 10)),
        latency: Math.max(5, Math.min(25, prev.latency + (Math.random() - 0.5) * 4)),
        throughput: Math.max(80, Math.min(120, prev.throughput + (Math.random() - 0.5) * 8)),
        packet_loss: Math.max(0, Math.min(2, prev.packet_loss + (Math.random() - 0.5) * 0.4)),
        bandwidth_utilization: Math.max(60, Math.min(95, prev.bandwidth_utilization + (Math.random() - 0.5) * 6)),
        connection_quality: getConnectionQuality(prev.signal_strength, prev.latency, prev.packet_loss)
      }))
    }, 3000)

    return () => clearInterval(interval)
  }, [])

  const getConnectionQuality = (signal: number, latency: number, packetLoss: number): 'excellent' | 'good' | 'fair' | 'poor' => {
    const score = (signal / 100) * 0.4 + (1 - latency / 50) * 0.4 + (1 - packetLoss / 5) * 0.2
    if (score >= 0.8) return 'excellent'
    if (score >= 0.6) return 'good'
    if (score >= 0.4) return 'fair'
    return 'poor'
  }

  const getQualityColor = (quality: string) => {
    switch (quality) {
      case 'excellent': return 'text-green-600 bg-green-100'
      case 'good': return 'text-blue-600 bg-blue-100'
      case 'fair': return 'text-yellow-600 bg-yellow-100'
      case 'poor': return 'text-red-600 bg-red-100'
      default: return 'text-gray-600 bg-gray-100'
    }
  }

  const getQualityIcon = (quality: string) => {
    switch (quality) {
      case 'excellent': return '🟢'
      case 'good': return '🔵'
      case 'fair': return '🟡'
      case 'poor': return '🔴'
      default: return '⚪'
    }
  }

  return (
    <div className="card">
      <div className="flex items-center space-x-2 mb-6">
        <Activity className="w-6 h-6 text-primary-600" />
        <h2 className="text-xl font-semibold text-gray-900">Network Monitor</h2>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6">
        {/* Signal Strength */}
        <div className="bg-gradient-to-br from-blue-50 to-indigo-50 p-4 rounded-lg border border-blue-200">
          <div className="flex items-center space-x-2 mb-2">
            <Wifi className="w-5 h-5 text-blue-600" />
            <span className="text-sm font-medium text-gray-700">Signal Strength</span>
          </div>
          <div className="flex items-baseline space-x-2">
            <span className="text-2xl font-bold text-blue-600">
              {metrics.signal_strength.toFixed(1)}
            </span>
            <span className="text-sm text-gray-500">dBm</span>
          </div>
          <div className="mt-2 w-full bg-blue-200 rounded-full h-2">
            <div 
              className="bg-blue-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${metrics.signal_strength}%` }}
            />
          </div>
        </div>

        {/* Latency */}
        <div className="bg-gradient-to-br from-green-50 to-emerald-50 p-4 rounded-lg border border-green-200">
          <div className="flex items-center space-x-2 mb-2">
            <Clock className="w-5 h-5 text-green-600" />
            <span className="text-sm font-medium text-gray-700">Latency</span>
          </div>
          <div className="flex items-baseline space-x-2">
            <span className="text-2xl font-bold text-green-600">
              {metrics.latency.toFixed(1)}
            </span>
            <span className="text-sm text-gray-500">ms</span>
          </div>
          <div className="mt-2 w-full bg-green-200 rounded-full h-2">
            <div 
              className="bg-green-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${(1 - metrics.latency / 50) * 100}%` }}
            />
          </div>
        </div>

        {/* Throughput */}
        <div className="bg-gradient-to-br from-purple-50 to-violet-50 p-4 rounded-lg border border-purple-200">
          <div className="flex items-center space-x-2 mb-2">
            <Database className="w-5 h-5 text-purple-600" />
            <span className="text-sm font-medium text-gray-700">Throughput</span>
          </div>
          <div className="flex items-baseline space-x-2">
            <span className="text-2xl font-bold text-purple-600">
              {metrics.throughput.toFixed(1)}
            </span>
            <span className="text-sm text-gray-500">Mbps</span>
          </div>
          <div className="mt-2 w-full bg-purple-200 rounded-full h-2">
            <div 
              className="bg-purple-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${(metrics.throughput / 120) * 100}%` }}
            />
          </div>
        </div>

        {/* Packet Loss */}
        <div className="bg-gradient-to-br from-red-50 to-pink-50 p-4 rounded-lg border border-red-200">
          <div className="flex items-center space-x-2 mb-2">
            <span className="text-lg">📦</span>
            <span className="text-sm font-medium text-gray-700">Packet Loss</span>
          </div>
          <div className="flex items-baseline space-x-2">
            <span className="text-2xl font-bold text-red-600">
              {metrics.packet_loss.toFixed(2)}
            </span>
            <span className="text-sm text-gray-500">%</span>
          </div>
          <div className="mt-2 w-full bg-red-200 rounded-full h-2">
            <div 
              className="bg-red-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${(metrics.packet_loss / 2) * 100}%` }}
            />
          </div>
        </div>

        {/* Bandwidth Utilization */}
        <div className="bg-gradient-to-br from-orange-50 to-amber-50 p-4 rounded-lg border border-orange-200">
          <div className="flex items-center space-x-2 mb-2">
            <span className="text-lg">📊</span>
            <span className="text-sm font-medium text-gray-700">Bandwidth Util.</span>
          </div>
          <div className="flex items-baseline space-x-2">
            <span className="text-2xl font-bold text-orange-600">
              {metrics.bandwidth_utilization.toFixed(1)}
            </span>
            <span className="text-sm text-gray-500">%</span>
          </div>
          <div className="mt-2 w-full bg-orange-200 rounded-full h-2">
            <div 
              className="bg-orange-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${metrics.bandwidth_utilization}%` }}
            />
          </div>
        </div>

        {/* Connection Quality */}
        <div className="bg-gradient-to-br from-gray-50 to-slate-50 p-4 rounded-lg border border-gray-200">
          <div className="flex items-center space-x-2 mb-2">
            <span className="text-lg">{getQualityIcon(metrics.connection_quality)}</span>
            <span className="text-sm font-medium text-gray-700">Quality</span>
          </div>
          <div className="flex items-baseline space-x-2">
            <span className={`text-2xl font-bold capitalize ${getQualityColor(metrics.connection_quality).split(' ')[0]}`}>
              {metrics.connection_quality}
            </span>
          </div>
          <div className="mt-2">
            <span className={`inline-block px-2 py-1 rounded-full text-xs font-medium ${getQualityColor(metrics.connection_quality)}`}>
              {getQualityIcon(metrics.connection_quality)} {metrics.connection_quality}
            </span>
          </div>
        </div>
      </div>

      <div className="mt-6 p-4 bg-gray-50 rounded-lg">
        <div className="flex items-center justify-between">
          <span className="text-sm text-gray-600">Last Updated</span>
          <span className="text-sm font-medium text-gray-900">
            {new Date().toLocaleTimeString()}
          </span>
        </div>
        <div className="mt-2 text-xs text-gray-500">
          Real-time monitoring • Updates every 3 seconds
        </div>
      </div>
    </div>
  )
} 