import { VitalsData } from '@/types/vitals';

interface StressCardProps {
  vitals: VitalsData;
}

export function StressCard({ vitals }: StressCardProps) {
  const { stress_label, stress_color, stress_score, stress_ready, rmssd } = vitals;

  return (
    <div className="cyber-card p-6">
      {/* Header */}
      <div className="flex items-center gap-2 mb-4">
        <span className="text-xl">😰</span>
        <span className="text-muted text-sm font-medium">CARDIAC STRESS</span>
      </div>

      {/* Main Display */}
      <div className="py-2">
        {stress_ready ? (
          <>
            {/* Large label */}
            <div
              className="text-2xl font-semibold mb-4"
              style={{ color: stress_color }}
            >
              {stress_label}
            </div>

            {/* Stress score bar */}
            <div className="mb-2">
              <div className="flex justify-between text-xs text-muted mb-1">
                <span>RELAXED</span>
                <span>STRESSED</span>
              </div>
              <div className="w-full h-3 bg-[#1E3A5F] rounded-full overflow-hidden">
                <div
                  className="h-full rounded-full transition-all duration-500"
                  style={{
                    width: `${stress_score}%`,
                    backgroundColor: stress_color,
                  }}
                />
              </div>
            </div>

            {/* Score */}
            <div className="text-sm text-muted mt-3">
              Score: <span style={{ color: stress_color }}>{stress_score}</span>/100
            </div>

            {/* RMSSD display */}
            {rmssd !== undefined && rmssd !== null && (
              <div className="mt-3 text-xs text-muted">
                <span className="font-mono">RMSSD: {rmssd.toFixed(1)}ms</span>
                <div className="text-[10px] text-muted/60 mt-0.5">
                  Root Mean Square of Successive Differences
                </div>
              </div>
            )}
          </>
        ) : (
          /* NOT READY STATE */
          <div className="py-4">
            <div className="text-center">
              <div className="text-lg text-muted animate-pulse mb-2">
                Analyzing HRV...
              </div>
              {/* Skeleton loading bar */}
              <div className="w-full h-2 bg-[#1E3A5F] rounded-full overflow-hidden">
                <div
                  className="h-full bg-primary rounded-full animate-pulse"
                  style={{ width: '60%' }}
                />
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}