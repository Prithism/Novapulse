import { VitalsData } from '@/types/vitals';

// ============================================
// Sub-component 1: BlinkCard
// ============================================
interface BlinkCardProps {
  blink_rate: number | null;
  blink_ready: boolean;
  fatigue_label: string;
  fatigue_color: string;
}

function BlinkCard({ blink_rate, blink_ready, fatigue_label, fatigue_color }: BlinkCardProps) {
  // Calculate marker position (0-30 range mapped to 0-100%)
  const getMarkerPosition = () => {
    if (blink_rate === null) return 50;
    const clamped = Math.max(0, Math.min(30, blink_rate));
    return (clamped / 30) * 100;
  };

  return (
    <div className="cyber-card p-4">
      <div className="flex items-center gap-2 mb-3">
        <span className="text-lg">👁</span>
        <span className="text-muted text-sm font-medium">BLINK RATE</span>
      </div>

      <div className="py-2">
        {blink_ready && blink_rate !== null ? (
          <>
            <div className="flex items-baseline gap-1 mb-3">
              <span className="text-4xl font-mono font-bold text-text">
                {blink_rate.toFixed(1)}
              </span>
              <span className="text-muted text-sm">/min</span>
            </div>

            {/* Normal range indicator bar */}
            <div className="relative h-3 bg-[#1E3A5F] rounded-full mb-3">
              {/* Color zones */}
              <div className="absolute left-0 w-1/3 h-full bg-red-tier/30 rounded-l-full" />
              <div className="absolute left-1/3 w-1/3 h-full bg-yellow-tier/30" />
              <div className="absolute left-2/3 w-1/3 h-full bg-green-tier/30 rounded-r-full" />
              
              {/* Marker */}
              <div
                className="absolute top-1/2 w-3 h-3 bg-white rounded-full -translate-y-1/2 shadow-lg"
                style={{ left: `calc(${getMarkerPosition()}% - 6px)` }}
              />
            </div>

            {/* Range labels */}
            <div className="flex justify-between text-[10px] text-muted">
              <span>0</span>
              <span>12</span>
              <span>20</span>
              <span>30</span>
            </div>
          </>
        ) : (
          <div className="text-center py-4">
            <span className="text-yellow-tier animate-pulse">🟡 Collecting eye data...</span>
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="pt-3 border-t border-[#1E3A5F]">
        <span className="text-sm" style={{ color: fatigue_color }}>
          {fatigue_label}
        </span>
      </div>
    </div>
  );
}

// ============================================
// Sub-component 2: FatigueCard
// ============================================
interface FatigueCardProps {
  fatigue_label: string;
  fatigue_color: string;
  fatigue_ready: boolean;
  blink_rate: number | null;
}

function FatigueCard({ fatigue_label, fatigue_color, fatigue_ready, blink_rate }: FatigueCardProps) {
  // Calculate fatigue score from blink rate
  const getFatigueScore = () => {
    if (blink_rate === null) return 50;
    if (blink_rate > 25) return 80;
    if (blink_rate > 12) return 15;
    if (blink_rate > 5) return 65;
    return 90;
  };

  const fatigueScore = getFatigueScore();

  return (
    <div className="cyber-card p-4">
      <div className="flex items-center gap-2 mb-3">
        <span className="text-lg">😴</span>
        <span className="text-muted text-sm font-medium">FATIGUE</span>
      </div>

      <div className="py-2">
        {fatigue_ready ? (
          <>
            <div 
              className="text-xl font-semibold mb-3"
              style={{ color: fatigue_color }}
            >
              {fatigue_label}
            </div>

            {/* Vertical fatigue bar */}
            <div className="flex justify-center">
              <div className="relative w-8 h-32 bg-[#1E3A5F] rounded-full overflow-hidden">
                <div
                  className="absolute bottom-0 w-full rounded-full transition-all duration-500"
                  style={{
                    height: `${fatigueScore}%`,
                    backgroundColor: fatigue_color,
                  }}
                />
              </div>
            </div>

            <div className="text-center mt-2">
              <span className="text-2xl font-bold" style={{ color: fatigue_color }}>
                {fatigueScore}%
              </span>
            </div>
          </>
        ) : (
          <div className="text-center py-8">
            <span className="text-yellow-tier animate-pulse">🟡 Measuring...</span>
          </div>
        )}
      </div>
    </div>
  );
}

// ============================================
// Sub-component 3: CNICard
// ============================================
interface CNICardProps {
  cni_score: number | null;
  cni_grade: string;
  cni_label: string;
  cni_color: string;
  cni_breakdown: { hr_contribution: number; hrv_contribution: number; blink_contribution: number };
  cni_ready: boolean;
}

function CNICard({ cni_score, cni_grade, cni_label, cni_color, cni_breakdown, cni_ready }: CNICardProps) {
  return (
    <div className="cyber-card p-4">
      <div className="flex items-center gap-2 mb-3">
        <span className="text-lg">🧠</span>
        <span className="text-muted text-sm font-medium">CNI SCORE</span>
      </div>

      <div className="py-2">
        {cni_ready && cni_score !== null ? (
          <>
            <div className="flex items-start justify-between">
              {/* Left: Score */}
              <div className="text-center">
                <div className="text-5xl font-mono font-bold text-text">
                  {cni_score}
                </div>
                {/* Grade badge */}
                <div 
                  className="w-10 h-10 rounded-full flex items-center justify-center text-lg font-bold mt-2"
                  style={{ backgroundColor: `${cni_color}20`, color: cni_color }}
                >
                  {cni_grade}
                </div>
              </div>

              {/* Right: Contribution bars */}
              <div className="flex-1 ml-6 space-y-2">
                <div>
                  <div className="flex justify-between text-xs text-muted mb-1">
                    <span>HR</span>
                    <span className="font-mono">{cni_breakdown.hr_contribution.toFixed(1)}</span>
                  </div>
                  <div className="h-1 bg-[#1E3A5F] rounded-full">
                    <div 
                      className="h-full bg-primary rounded-full"
                      style={{ width: `${cni_breakdown.hr_contribution}%` }}
                    />
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-xs text-muted mb-1">
                    <span>HRV</span>
                    <span className="font-mono">{cni_breakdown.hrv_contribution.toFixed(1)}</span>
                  </div>
                  <div className="h-1 bg-[#1E3A5F] rounded-full">
                    <div 
                      className="h-full bg-primary rounded-full"
                      style={{ width: `${cni_breakdown.hrv_contribution}%` }}
                    />
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-xs text-muted mb-1">
                    <span>Blink</span>
                    <span className="font-mono">{cni_breakdown.blink_contribution.toFixed(1)}</span>
                  </div>
                  <div className="h-1 bg-[#1E3A5F] rounded-full">
                    <div 
                      className="h-full bg-primary rounded-full"
                      style={{ width: `${cni_breakdown.blink_contribution}%` }}
                    />
                  </div>
                </div>
              </div>
            </div>

            <div className="text-center mt-4">
              <span className="text-sm font-medium" style={{ color: cni_color }}>
                {cni_label}
              </span>
            </div>
          </>
        ) : (
          <div className="text-center py-8">
            <span className="text-yellow-tier animate-pulse">🟡 Measuring...</span>
          </div>
        )}
      </div>
    </div>
  );
}

// ============================================
// Sub-component 4: PerfusionCard
// ============================================
interface PerfusionCardProps {
  perfusion_value: number | null;
  perfusion_label: string;
  perfusion_color: string;
  perfusion_bar: number;
  perfusion_ready: boolean;
}

function PerfusionCard({ perfusion_value, perfusion_label, perfusion_color, perfusion_bar, perfusion_ready }: PerfusionCardProps) {
  return (
    <div className="cyber-card p-4">
      <div className="flex items-center gap-2 mb-3">
        <span className="text-lg">🩸</span>
        <span className="text-muted text-sm font-medium">PERFUSION</span>
      </div>

      <div className="py-2">
        {perfusion_ready && perfusion_value !== null ? (
          <>
            <div className="text-center mb-3">
              <div className="text-4xl font-mono font-bold text-text">
                {perfusion_value.toFixed(3)}
              </div>
              <div className="text-muted text-sm">R/G Ratio</div>
            </div>

            {/* Vertical gauge */}
            <div className="flex justify-center">
              <div className="relative w-8 h-32 bg-[#1E3A5F] rounded-full overflow-hidden">
                <div
                  className="absolute bottom-0 w-full rounded-full transition-all duration-500"
                  style={{
                    height: `${perfusion_bar * 100}%`,
                    backgroundColor: perfusion_color,
                  }}
                />
              </div>
            </div>

            <div className="text-center mt-3">
              <span className="text-sm font-medium" style={{ color: perfusion_color }}>
                {perfusion_label}
              </span>
            </div>

            <div className="text-center mt-1">
              <span className="text-xs text-muted">Blood perfusion indicator</span>
            </div>
          </>
        ) : (
          <div className="text-center py-8">
            <span className="text-yellow-tier animate-pulse">🟡 Measuring...</span>
          </div>
        )}
      </div>
    </div>
  );
}

// ============================================
// Main Component: YellowMetrics Grid
// ============================================
interface YellowMetricsProps {
  vitals: VitalsData;
}

export function YellowMetrics({ vitals }: YellowMetricsProps) {
  return (
    <div className="mt-8">
      <div className="flex items-center gap-2 mb-4">
        <span className="text-yellow-tier text-lg">🟡</span>
        <h2 className="text-lg font-semibold text-text">ADDITIONAL METRICS</h2>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <BlinkCard
          blink_rate={vitals.blink_rate}
          blink_ready={vitals.blink_ready}
          fatigue_label={vitals.fatigue_label}
          fatigue_color={vitals.fatigue_color}
        />
        
        <FatigueCard
          fatigue_label={vitals.fatigue_label}
          fatigue_color={vitals.fatigue_color}
          fatigue_ready={vitals.fatigue_ready}
          blink_rate={vitals.blink_rate}
        />
        
        <CNICard
          cni_score={vitals.cni_score}
          cni_grade={vitals.cni_grade}
          cni_label={vitals.cni_label}
          cni_color={vitals.cni_color}
          cni_breakdown={vitals.cni_breakdown}
          cni_ready={vitals.cni_ready}
        />
        
        <PerfusionCard
          perfusion_value={vitals.perfusion_value}
          perfusion_label={vitals.perfusion_label}
          perfusion_color={vitals.perfusion_color}
          perfusion_bar={vitals.perfusion_bar}
          perfusion_ready={vitals.perfusion_ready}
        />
      </div>
    </div>
  );
}