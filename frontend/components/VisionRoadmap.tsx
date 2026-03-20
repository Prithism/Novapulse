'use client';

import { useState } from 'react';
import { Eye, Brain, Heart, Scan } from 'lucide-react';

const features = [
  {
    icon: Eye,
    name: 'Saccade Tracking',
    requirement: '60+ fps IR eye tracker',
    phase: 'Phase 2',
  },
  {
    icon: Brain,
    name: 'Cognitive Load',
    requirement: 'EEG or validated pupillometry',
    phase: 'Phase 2',
  },
  {
    icon: Heart,
    name: 'Early Cardiac Dx',
    requirement: 'Longitudinal ML + ECG validation',
    phase: 'Phase 3',
  },
  {
    icon: Scan,
    name: 'Haemoglobin Screen',
    requirement: 'Calibrated spectrometry',
    phase: 'Phase 3',
  },
];

export function VisionRoadmap() {
  const [isExpanded, setIsExpanded] = useState(false);

  return (
    <div className="mt-8">
      {/* Toggle Button */}
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="flex items-center gap-2 text-sm text-[#6B7280] hover:text-white transition-colors mb-4"
      >
        <span>{isExpanded ? '▼' : '▶'}</span>
        <span>🔮 Vision Roadmap — Phase 2 & 3</span>
      </button>

      {/* Expanded Content */}
      {isExpanded && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {features.map((feature, index) => (
            <div
              key={index}
              className="bg-[#0D0F1A] border border-purple-900/30 rounded-xl p-4"
            >
              <feature.icon className="w-10 h-10 text-[#6B7280] mb-3" />
              <h4 className="text-white font-medium mb-1">{feature.name}</h4>
              <p className="text-xs text-red-400/70 mb-3">{feature.requirement}</p>
              <span className="inline-block px-2 py-1 bg-purple-900/30 text-purple-400 text-xs rounded-full">
                {feature.phase}
              </span>
            </div>
          ))}
        </div>
      )}

      {isExpanded && (
        <p className="text-xs text-[#6B7280] mt-4">
          These features require specialized hardware beyond a standard webcam.
          NovaPulse roadmap — Phase 2 begins Q3 2025.
        </p>
      )}
    </div>
  );
}