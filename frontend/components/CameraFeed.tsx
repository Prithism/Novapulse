"use client";

import { Video, X } from 'lucide-react';

interface CameraFeedProps {
  videoRef: React.RefObject<HTMLVideoElement>;
  canvasRef: React.RefObject<HTMLCanvasElement>;
  isRunning: boolean;
  isSynthetic: boolean;
  faceDetected: boolean;
  signalQuality: number;
  onStartWebcam: () => void;
  onStartSynthetic: () => void;
  onStop: () => void;
}

export function CameraFeed({
  videoRef,
  canvasRef,
  isRunning,
  isSynthetic,
  faceDetected,
  signalQuality,
  onStartWebcam,
  onStartSynthetic,
  onStop,
}: CameraFeedProps) {
  const getSignalColor = () => {
    if (signalQuality > 70) return '#10B981';
    if (signalQuality > 40) return '#F59E0B';
    return '#EF4444';
  };

  // IDLE STATE
  if (!isRunning) {
    return (
      <div className="cyber-card p-8 flex flex-col items-center justify-center min-h-[300px] relative overflow-hidden">
        {/* Pulse rings animation */}
        <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
          <div className="w-32 h-32 border-2 border-primary/20 rounded-full pulse-ring" />
          <div className="w-32 h-32 border-2 border-primary/20 rounded-full pulse-ring" style={{ animationDelay: '0.5s' }} />
          <div className="w-32 h-32 border-2 border-primary/20 rounded-full pulse-ring" style={{ animationDelay: '1s' }} />
        </div>

        <div className="text-6xl mb-4 heartbeat">💓</div>
        <h2 className="text-2xl font-bold gradient-text mb-2">NovaPulse</h2>
        <p className="text-muted text-sm mb-6">Contactless Vitals Monitoring</p>
        
        <div className="flex gap-4 relative z-10">
          <button
            onClick={onStartWebcam}
            className="flex items-center gap-2 bg-primary hover:bg-primary-glow px-6 py-3 rounded-lg transition-all hover:glow-teal text-white font-medium"
          >
            <Video className="w-5 h-5" />
            Start Webcam
          </button>
          <button
            onClick={onStartSynthetic}
            className="flex items-center gap-2 border border-[#1E3A5F] hover:border-primary px-6 py-3 rounded-lg transition-colors text-muted hover:text-primary font-medium"
          >
            🧪 Synthetic Demo
          </button>
        </div>
        
        <p className="text-muted text-xs mt-4">No hardware required for synthetic mode</p>
      </div>
    );
  }

  // RUNNING STATE
  return (
    <div className="cyber-card p-0 overflow-hidden relative min-h-[300px]">
      {/* Stop button */}
      <button
        onClick={onStop}
        className="absolute top-3 right-3 z-10 w-8 h-8 bg-red-tier/80 hover:bg-red-tier rounded-full flex items-center justify-center transition-colors hover:glow-red"
      >
        <X className="w-4 h-4 text-white" />
      </button>

      {/* Video element (hidden, used by hook) */}
      <video
        ref={videoRef}
        className="hidden"
        autoPlay
        playsInline
        muted
      />
      
      {/* Canvas element (hidden, used by capture) */}
      <canvas ref={canvasRef} className="hidden" />

      {/* Synthetic mode display */}
      {isSynthetic ? (
        <div className="relative w-full h-[300px] bg-[#0A1628] overflow-hidden cyber-bg">
          {/* Animated scan line */}
          <div className="scan-line" />
          
          {/* Grid pattern */}
          <div className="absolute inset-0 opacity-20">
            <div className="w-full h-full" style={{
              backgroundImage: `
                linear-gradient(rgba(13,148,136,0.3) 1px, transparent 1px),
                linear-gradient(90deg, rgba(13,148,136,0.3) 1px, transparent 1px)
              `,
              backgroundSize: '20px 20px',
            }} />
          </div>
          
          {/* Center text */}
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="text-center">
              <div className="text-4xl mb-2">🧪</div>
              <div className="text-primary font-mono text-lg heartbeat">SYNTHETIC FEED ACTIVE</div>
              <div className="text-muted text-sm mt-2">Generating simulated PPG signal</div>
            </div>
          </div>
          
          {/* Cyber corner brackets - face detected */}
          {faceDetected && (
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-48 h-32">
              {/* Top-left */}
              <div className="absolute top-0 left-0 w-8 h-8 border-l-2 border-t-2 border-primary" />
              {/* Top-right */}
              <div className="absolute top-0 right-0 w-8 h-8 border-r-2 border-t-2 border-primary" />
              {/* Bottom-left */}
              <div className="absolute bottom-0 left-0 w-8 h-8 border-l-2 border-b-2 border-primary" />
              {/* Bottom-right */}
              <div className="absolute bottom-0 right-0 w-8 h-8 border-r-2 border-b-2 border-primary" />
            </div>
          )}
          
          {/* Searching overlay */}
          {!faceDetected && (
            <div className="absolute inset-0 bg-yellow-tier/10 flex items-center justify-center animate-pulse">
              <div className="bg-yellow-tier/20 px-4 py-2 rounded-lg">
                <span className="text-yellow-tier font-medium">SEARCHING...</span>
              </div>
            </div>
          )}
        </div>
      ) : (
        /* Webcam mode */
        <div className="relative w-full h-[300px] bg-[#0A1628] cyber-bg">
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="text-center">
              <Video className="w-12 h-12 text-muted mx-auto mb-2" />
              <div className="text-muted">Webcam Active</div>
            </div>
          </div>
          
          {/* Cyber corner brackets - face detected */}
          {faceDetected && (
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-48 h-32">
              <div className="absolute top-0 left-0 w-8 h-8 border-l-2 border-t-2 border-green-tier" />
              <div className="absolute top-0 right-0 w-8 h-8 border-r-2 border-t-2 border-green-tier" />
              <div className="absolute bottom-0 left-0 w-8 h-8 border-l-2 border-b-2 border-green-tier" />
              <div className="absolute bottom-0 right-0 w-8 h-8 border-r-2 border-b-2 border-green-tier" />
            </div>
          )}
          
          {/* Face scan animation when running */}
          {isRunning && <div className="scan-line" />}
          
          {!faceDetected && (
            <div className="absolute inset-0 bg-yellow-tier/10 flex items-center justify-center">
              <div className="bg-yellow-tier/20 px-4 py-2 rounded-lg">
                <span className="text-yellow-tier font-medium">SEARCHING FOR FACE...</span>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Bottom overlay: quality bar */}
      <div className="absolute bottom-0 left-0 right-0">
        <div
          className="h-1 transition-all"
          style={{
            width: `${signalQuality}%`,
            backgroundColor: getSignalColor(),
          }}
        />
      </div>
    </div>
  );
}