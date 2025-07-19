'use client'

import { Wifi, Zap } from 'lucide-react'

export default function Header() {
  return (
    <header className="bg-white shadow-sm border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-14 sm:h-16">
          <div className="flex items-center space-x-2 sm:space-x-3">
            <div className="flex items-center space-x-1 sm:space-x-2">
              <Wifi className="w-6 h-6 sm:w-8 sm:h-8 text-primary-600" />
              <Zap className="w-4 h-4 sm:w-6 sm:h-6 text-yellow-500" />
            </div>
            <div>
              <h1 className="text-lg sm:text-xl font-bold text-gray-900">
                5G/6G Bandwidth Allocation
              </h1>
              <p className="text-xs sm:text-sm text-gray-500 hidden sm:block">
                AI-Driven Resource Management using RL
              </p>
            </div>
          </div>
          
          <div className="flex items-center space-x-2 sm:space-x-4">
            <div className="hidden lg:flex items-center space-x-4 text-sm text-gray-500">
              <span>Powered by PPO Algorithm</span>
              <span>•</span>
              <span>Real-time Predictions</span>
            </div>
            <div className="flex lg:hidden items-center space-x-2 text-xs text-gray-500">
              <span>PPO AI</span>
              <span>•</span>
              <span>Live</span>
            </div>
          </div>
        </div>
      </div>
    </header>
  )
} 