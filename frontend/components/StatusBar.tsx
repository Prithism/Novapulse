import { Wifi, WifiOff, Camera, User, Activity, Zap } from 'lucide-react';

interface StatusBarProps {
  wsStatus: string;
  faceDetected: boolean;
  signalQuality: number;
  qualityLabel: string;
  processingMs: number;
  isRunning: boolean;
  isSynthetic: boolean;
}

export function StatusBar({
  wsStatus,
  faceDetected,
  signalQuality,
  qualityLabel,
  processingMs,
  isRunning,
  isSynthetic,
}: StatusBarProps) {
  const getSignalColor = () => {
    if (signalQuality > 70) return 'bg-green-tier';
    if (signalQuality > 40) return 'bg-yellow-tier';
    return 'bg-red-tier';
  };

  return (
    <div className="w-full bg-[#0A1628] border-b border-[#1E3A5F] px-4 py-2">
      <div className="flex items-center justify-between">
        {/* Left: Logo + Live badge */}
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2">
            <span className="text-xl font-bold gradient-text">NovaPulse</span>
            <span className="text-lg">💓</span>
          </div>
          {isRunning && (
            <div className="flex items-center gap-1.5 bg-red-tier/20 text-red-tier px-2 py-0.5 rounded-full">
              <span className="w-2 h-2 bg-red-tier rounded-full animate-pulse" />
              <span className="text-xs font-semibold">LIVE</span>
            </div>
          )}
        </div>

        {/* Center: Status pills */}
        <div className="flex items-center gap-3">
          {/* Camera status */}
          <div className="flex items-center gap-1.5">
            <Camera className="w-3.5 h-3.5 text-muted" />
            <span className="text-xs text-muted">Camera:</span>
            <span
              className={`text-xs px-2 py-0.5 rounded-full ${
                isRunning
                  ? 'bg-green-tier/20 text-green-tier'
                  : 'bg-red-tier/20 text-red-tier'
              }`}
            >
              {isRunning ? 'LIVE' : 'OFFLINE'}
            </span>
          </div>

          {/* Face detection */}
          <div className="flex items-center gap-1.5">
            <User className="w-3.5 h-3.5 text-muted" />
            <span className="text-xs text-muted">Face:</span>
            <span
              className={`text-xs px-2 py-0.5 rounded-full ${
                faceDetected
                  ? 'bg-green-tier/20 text-green-tier'
                  : 'bg-yellow-tier/20 text-yellow-tier animate-pulse'
              }`}
            >
              {faceDetected ? 'DETECTED' : 'SEARCHING'}
            </span>
          </div>

          {/* Signal quality */}
          <div className="flex items-center gap-1.5">
            <Activity className="w-3.5 h-3.5 text-muted" />
            <span className="text-xs text-muted">Signal:</span>
            <div className="flex items-center gap-1">
              <div className="w-16 h-1.5 bg-[#1E3A5F] rounded-full overflow-hidden">
                <div
                  className={`h-full rounded-full transition-all ${getSignalColor()}`}
                  style={{ width: `${signalQuality}%` }}
                />
              </div>
              <span className={`text-xs ${getSignalColor().replace('bg-', 'text-')}`}>
                {signalQuality}%
              </span>
            </div>
          </div>

          {/* Processing time */}
          <div className="flex items-center gap-1.5">
            <Zap className="w-3.5 h-3.5 text-muted" />
            <span className="text-xs text-muted">⚡</span>
            <span className="text-xs text-primary">{processingMs.toFixed(1)}ms</span>
          </div>
        </div>

        {/* Right: Synthetic mode badge */}
        {isSynthetic && (
          <div className="bg-yellow-tier/20 text-yellow-tier px-3 py-1 rounded-full text-xs font-medium">
            🧪 SYNTHETIC MODE
          </div>
        )}
      </div>
    </div>
  );
}