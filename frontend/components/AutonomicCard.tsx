import { VitalsData } from '@/types/vitals';

interface AutonomicCardProps {
  vitals: VitalsData;
}

export function AutonomicCard({ vitals }: AutonomicCardProps) {
  const { autonomic_label, autonomic_bar, autonomic_description, autonomic_ready } = vitals;

  // Calculate position percentage (0-100)
  const position = autonomic_bar * 100;

  // Get zone colors for background tinting
  const getZoneColor = () => {
    if (!autonomic_ready) return 'transparent';
    if (position < 33) return 'rgba(6, 182, 212, 0.1)'; // cyan tint
    if (position < 66) return 'rgba(13, 148, 136, 0.1)'; // teal tint
    return 'rgba(249, 115, 22, 0.1)'; // orange tint
  };

  return (
    <div className="cyber-card p-6">
      {/* Header */}
      <div className="flex items-center gap-2 mb-6">
        <span className="text-xl">⚖️</span>
        <span className="text-muted text-sm font-medium">AUTONOMIC BALANCE</span>
      </div>

      {/* Main - Balance Bar */}
      <div className="py-2">
        {autonomic_ready ? (
          <>
            {/* Balance bar container */}
            <div 
              className="relative h-16 rounded-lg overflow-hidden mb-4 transition-colors duration-500"
              style={{ backgroundColor: getZoneColor() }}
            >
              {/* Track */}
              <div className="absolute top-1/2 left-4 right-4 h-2 bg-[#1E3A5F] rounded-full -translate-y-1/2">
                {/* Center line */}
                <div className="absolute top-1/2 left-1/2 w-0.5 h-4 bg-muted/30 -translate-y-1/2" />
              </div>

              {/* Sliding dot */}
              <div
                className="absolute top-1/2 w-5 h-5 rounded-full bg-primary -translate-y-1/2 transition-all duration-700 shadow-lg shadow-primary/50"
                style={{
                  left: `calc(${position}% - 10px)`,
                  left: `max(10px, min(calc(100% - 20px), calc(${position}% - 10px)))`,
                }}
              />
            </div>

            {/* Labels */}
            <div className="flex justify-between text-xs mb-2">
              <span className="text-cyan-400">PARA</span>
              <span className="text-orange-400">SYMPA</span>
            </div>

            {/* Autonomic label */}
            <div 
              className="text-xl font-semibold text-center mt-4"
              style={{ color: autonomic_bar < 0.33 ? '#06B6D4' : autonomic_bar < 0.66 ? '#0D9488' : '#F97316' }}
            >
              {autonomic_label}
            </div>

            {/* Description */}
            <div className="text-sm text-muted text-center mt-1">
              {autonomic_description}
            </div>
          </>
        ) : (
          /* NOT READY STATE */
          <div className="py-4">
            {/* Bar centered at 0.5 */}
            <div className="relative h-16 rounded-lg bg-[#1E3A5F]/30 mb-4">
              <div className="absolute top-1/2 left-4 right-4 h-2 bg-[#1E3A5F] rounded-full -translate-y-1/2">
                <div className="absolute top-1/2 left-1/2 w-0.5 h-4 bg-muted/30 -translate-y-1/2" />
              </div>
              <div className="absolute top-1/2 left-1/2 w-5 h-5 rounded-full bg-muted -translate-x-1/2 -translate-y-1/2" />
            </div>

            <div className="flex justify-between text-xs text-muted mb-2">
              <span>PARA</span>
              <span>SYMPA</span>
            </div>

            <div className="text-center mt-4">
              <div className="text-lg text-muted animate-pulse">Calibrating...</div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}