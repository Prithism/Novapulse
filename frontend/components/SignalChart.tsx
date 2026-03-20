"use client";

import { AreaChart, Area, Tooltip, ResponsiveContainer } from 'recharts';

interface SignalChartProps {
  filteredSignal: number[];
  isRunning: boolean;
}

export function SignalChart({ filteredSignal, isRunning }: SignalChartProps) {
  // Transform data for recharts
  const data = filteredSignal.map((value, index) => ({
    index,
    value,
  }));

  const hasData = filteredSignal.length > 0;

  if (!hasData) {
    return (
      <div className="cyber-card p-4">
        <div className="flex items-center gap-2 mb-3">
          <span className="text-lg">📊</span>
          <span className="text-muted text-sm font-medium">FILTERED SIGNAL</span>
        </div>
        
        <div className="h-[150px] flex items-center justify-center">
          <div className="text-center">
            <span className="text-muted text-sm">Signal processing...</span>
            {/* Flat line animation */}
            <div className="mt-3 relative h-8 overflow-hidden">
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="w-48 h-1 bg-[#1E3A5F] rounded-full">
                  <div className="h-full bg-primary rounded-full animate-pulse" style={{ width: '60%' }} />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="cyber-card p-4">
      <div className="flex items-center gap-2 mb-3">
        <span className="text-lg">📊</span>
        <span className="text-muted text-sm font-medium">FILTERED SIGNAL</span>
      </div>

      <div className="h-[150px]">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 5, right: 5, bottom: 5, left: 5 }}>
            {/* Tooltip disabled */}
            <Tooltip />
            
            {/* Area fill */}
            <Area
              type="monotone"
              dataKey="value"
              stroke="#0D9488"
              strokeWidth={1}
              fill="#0D9488"
              fillOpacity={0.2}
              isAnimationActive={false}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}