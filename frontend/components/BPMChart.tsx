"use client";

import { LineChart, Line, XAxis, YAxis, ReferenceArea, ReferenceLine, Tooltip, ResponsiveContainer } from 'recharts';

interface BPMChartProps {
  bpmHistory: number[];
  isRunning: boolean;
}

export function BPMChart({ bpmHistory, isRunning }: BPMChartProps) {
  // Transform data for recharts
  const data = bpmHistory.map((bpm, index) => ({
    index,
    bpm,
  }));

  const hasData = bpmHistory.length > 0;

  // Custom tooltip
  const CustomTooltip = ({ active, payload }: { active?: boolean; payload?: Array<{ value: number }> }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-[#0F1E35] border border-primary rounded-lg px-3 py-2">
          <p className="text-primary font-mono text-sm">
            BPM: {payload[0].value.toFixed(1)}
          </p>
        </div>
      );
    }
    return null;
  };

  if (!hasData) {
    return (
      <div className="cyber-card p-6">
        <div className="flex items-center gap-2 mb-4">
          <span className="text-lg">📈</span>
          <span className="text-muted text-sm font-medium">BPM TREND</span>
        </div>
        
        <div className="h-[200px] flex items-center justify-center">
          <div className="text-center">
            <span className="text-muted">Collecting BPM data</span>
            <div className="flex justify-center gap-1 mt-2">
              <span className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
              <span className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
              <span className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="cyber-card p-6">
      <div className="flex items-center gap-2 mb-4">
        <span className="text-lg">📈</span>
        <span className="text-muted text-sm font-medium">BPM TREND</span>
      </div>

      <div className="h-[200px]">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 5, right: 5, bottom: 5, left: 5 }}>
            {/* Normal range shaded area (60-100 BPM) */}
            <ReferenceArea
              y1={60}
              y2={100}
              fill="#0D9488"
              fillOpacity={0.1}
            />
            
            {/* Reference lines */}
            <ReferenceLine y={60} stroke="#6B7280" strokeDasharray="3 3" />
            <ReferenceLine y={100} stroke="#6B7280" strokeDasharray="3 3" />
            
            {/* Y Axis */}
            <YAxis
              domain={[40, 140]}
              tick={{ fill: '#6B7280', fontSize: 10 }}
              axisLine={{ stroke: '#1E3A5F' }}
              tickLine={{ stroke: '#1E3A5F' }}
              width={35}
              label={{ 
                value: 'BPM', 
                angle: -90, 
                position: 'insideLeft',
                fill: '#6B7280',
                fontSize: 10,
              }}
            />
            
            {/* X Axis (hidden but needed for layout) */}
            <XAxis 
              dataKey="index" 
              hide 
            />
            
            {/* Tooltip */}
            <Tooltip content={<CustomTooltip />} />
            
            {/* Main line */}
            <Line
              type="monotone"
              dataKey="bpm"
              stroke="#0D9488"
              strokeWidth={2}
              dot={data.length > 0 ? { 
                r: 4, 
                fill: '#0D9488',
                stroke: '#0F1E35',
                strokeWidth: 2,
              } : false}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}