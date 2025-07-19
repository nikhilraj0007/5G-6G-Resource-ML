'use client'

import { useState } from 'react'
import Header from '@/components/Header'
import StatusBar from '@/components/StatusBar'
import BandwidthPredictor from '@/components/BandwidthPredictor'
import NetworkMonitor from '@/components/NetworkMonitor'
import ModelInfo from '@/components/ModelInfo'
import HowItWorks from '@/components/HowItWorks'
import DataVisualization from '@/components/DataVisualization'
import { Zap, Activity, Brain, BookOpen, BarChart3 } from 'lucide-react'

export default function Home() {
  const [activeTab, setActiveTab] = useState('predictor')

  const tabs = [
    {
      id: 'predictor',
      name: 'Bandwidth Predictor',
      icon: Zap,
      component: BandwidthPredictor
    },
    {
      id: 'monitor',
      name: 'Network Monitor',
      icon: Activity,
      component: NetworkMonitor
    },
    {
      id: 'analytics',
      name: 'Data Analytics',
      icon: BarChart3,
      component: DataVisualization
    },
    {
      id: 'model',
      name: 'Model Info',
      icon: Brain,
      component: ModelInfo
    },
    {
      id: 'how-it-works',
      name: 'How It Works',
      icon: BookOpen,
      component: HowItWorks
    }
  ]

  const ActiveComponent = tabs.find(tab => tab.id === activeTab)?.component

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <StatusBar />
      
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 sm:py-8">
        {/* Tab Navigation */}
        <div className="mb-4 sm:mb-8">
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex flex-wrap gap-2 sm:gap-8">
              {tabs.map((tab) => {
                const Icon = tab.icon
                const isActive = activeTab === tab.id
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`
                      flex items-center space-x-1 sm:space-x-2 py-2 px-2 sm:px-1 border-b-2 font-medium text-xs sm:text-sm whitespace-nowrap
                      ${isActive
                        ? 'border-primary-500 text-primary-600'
                        : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                      }
                    `}
                  >
                    <Icon className="w-4 h-4 sm:w-5 sm:h-5" />
                    <span className="hidden xs:inline">{tab.name}</span>
                    <span className="xs:hidden">{tab.name.split(' ')[0]}</span>
                  </button>
                )
              })}
            </nav>
          </div>
        </div>

        {/* Tab Content */}
        <div className="animate-fade-in">
          {ActiveComponent && <ActiveComponent />}
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-8 sm:mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 sm:py-8">
          <div className="text-center">
            <p className="text-gray-500 text-xs sm:text-sm">
              © 2024 5G/6G Bandwidth Allocation RL System. 
              Powered by PPO Algorithm and Next.js.
            </p>
            <div className="mt-2 sm:mt-4 flex flex-wrap justify-center gap-2 sm:gap-6 text-xs sm:text-sm text-gray-500">
              <span>Reinforcement Learning</span>
              <span className="hidden sm:inline">•</span>
              <span>5G/6G Networks</span>
              <span className="hidden sm:inline">•</span>
              <span>AI-Driven Optimization</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
} 