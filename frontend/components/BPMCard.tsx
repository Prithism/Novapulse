"use client";

import { useEffect, useState } from 'react';
import { VitalsData } from '@/types/vitals';

interface BPMCardProps {
  vitals: VitalsData;
}

export function BPMCard({ vitals }: BPMCardProps) {
  const { bpm, bpm_ready, bpm_confidence } = vitals;
  const [animateKey, setAnimateKey] = useState(0);
  const [prevBpm, setPrevBpm] = useState<number | null>(null);

  // Detect BPM changes and trigger animation
  useEffect(() => {
    if (bpm !== null && bpm !== prevBpm && bpm_ready) {
      setAnimateKey((k) => k + 1);
      setPrevBpm(bpm);
    }
  }, [bpm, bpm_ready, prevBpm]);

  // Calculate heartbeat animation duration based on BPM
  const beatDuration = bpm && bpm_ready ? `${(60 / bpm).toFixed(2)}s` : '1s';

  const getBPMColor = () => {
    if (!bpm_ready || bpm === null) return '#6B7280';
    if (bpm >= 50 && bpm <= 110) return '#0D9488';
    return '#F59E0B';
  };

  const getConfidenceDots = () => {
    switch (bpm_confidence) {
      case 'high':
        return { dots: '●●●', color: 'text-primary' };
      case 'medium':
        return { dots: '●●○', color: 'text-yellow-tier' };
      default:
        return { dots: '●○○', color: 'text-muted' };
    }
  };

  const confidence = getConfidenceDots();

  // Calculate progress (need about 10 seconds of data)
  const progress = Math.min(100, (vitals.seconds_of_data / 10) * 100);

  return (
    <div
      className={`cyber-card p-6 transition-all duration-300 ${
        bpm_ready ? 'glow-teal' : ''
      }`}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <span
            className={`text-2xl ${bpm_ready ? 'heartbeat' : ''}`}
            style={{ 
              animationDuration: bpm_ready ? beatDuration : undefined,
              display: 'inline-block'
            }}
          >
            💓
          </span>
          <span className="text-muted text-sm font-medium">HEART RATE</span>
        </div>
        <div className={`text-xs ${confidence.color}`}>
          {confidence.dots}
        </div>
      </div>

      {/* Main Display */}
      <div className="text-center py-4">
        {bpm_ready && bpm !== null ? (
          <>
            {/* BPM Value with animation */}
            <div key={animateKey} className="count-animate">
              <div
                className="font-mono text-6xl font-extrabold tracking-tight"
                style={{ color: getBPMColor() }}
              >
                {bpm.toFixed(1)}
              </div>
            </div>
            <div className="text-muted text-sm mt-1">BPM</div>

            {/* Animated heartbeat SVG line */}
            <div className="mt-4 h-12 flex items-center justify-center">
              <svg
                viewBox="0 0 200 40"
                className="w-full h-full"
                style={{ maxWidth: '200px' }}
              >
                {/* Background line */}
                <path
                  d="M0,20 L30,20 L35,20 L40,5 L45,35 L50,5 L55,35 L60,5 L65,35 L70,20 L100,20 L105,20 L110,5 L115,35 L120,5 L125,35 L130,5 L135,35 L140,20 L170,20 L175,20 L180,5 L185,35 L190,5 L195,35 L200,20"
                  fill="none"
                  stroke="#1E3A5F"
                  strokeWidth="2"
                />
                {/* Animated foreground line */}
                <path
                  d="M0,20 L30,20 L35,20 L40,5 L45,35 L50,5 L55,35 L60,5 L65,35 L70,20 L100,20 L105,20 L110,5 L115,35 L120,5 L125,35 L130,5 L135,35 L140,20 L170,20 L175,20 L180,5 L185,35 L190,5 L195,35 L200,20"
                  fill="none"
                  stroke={getBPMColor()}
                  strokeWidth="2"
                  className={bpm_ready ? 'heartbeat' : ''}
                  style={{
                    animationDuration: bpm_ready ? beatDuration : undefined,
                  }}
                />
              </svg>
            </div>
          </>
        ) : (
          /* NOT READY STATE */
          <div className="py-4">
            <div className="text-4xl font-mono text-muted mb-2">--</div>
            <div className="text-muted text-sm">BPM</div>

            {/* Collecting progress with skeleton */}
            <div className="mt-6">
              <div className="text-sm text-muted mb-2">
                Collecting signal... {progress.toFixed(0)}%
              </div>
              <div className="w-full h-1 bg-[#1E3A5F] rounded-full overflow-hidden">
                <div
                  className="h-full bg-primary rounded-full transition-all"
                  style={{ width: `${progress}%` }}
                />
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="flex items-center justify-between mt-4 pt-4 border-t border-[#1E3A5F]">
        <span className="text-xs text-muted">±5-8 BPM accuracy</span>
        <div
          className="w-2 h-2 rounded-full"
          style={{ backgroundColor: getBPMColor() }}
        />
      </div>
    </div>
  );
}