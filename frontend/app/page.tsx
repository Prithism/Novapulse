'use client';

import { useState, useEffect, useRef } from 'react';
import { useVitals } from '@/hooks/useVitals';
import { StatusBar } from '@/components/StatusBar';
import { CameraFeed } from '@/components/CameraFeed';
import { BPMCard } from '@/components/BPMCard';
import { StressCard } from '@/components/StressCard';
import { AutonomicCard } from '@/components/AutonomicCard';
import { YellowMetrics } from '@/components/YellowMetrics';
import { BPMChart } from '@/components/BPMChart';
import { SignalChart } from '@/components/SignalChart';
import { VisionRoadmap } from '@/components/VisionRoadmap';

export default function Home() {
  const {
    vitals,
    mode,
    wsStatus,
    isRunning,
    bpmHistory,
    startWebcam,
    startSynthetic,
    stop,
    wsError,
    videoRef,
    canvasRef,
  } = useVitals();

  const [isFirstReady, setIsFirstReady] = useState(false);
  const [showCelebration, setShowCelebration] = useState(false);
  const [showConnectionFlash, setShowConnectionFlash] = useState(false);
  const prevIsAnyReady = useRef(vitals.is_any_ready);
  const prevWsStatus = useRef(wsStatus);

  // Detect first reading ready
  useEffect(() => {
    if (!prevIsAnyReady.current && vitals.is_any_ready) {
      setIsFirstReady(true);
      setShowCelebration(true);
      setTimeout(() => setShowCelebration(false), 600);
    }
    prevIsAnyReady.current = vitals.is_any_ready;
  }, [vitals.is_any_ready]);

  // Connection status flash
  useEffect(() => {
    if (prevWsStatus.current === 'connecting' && wsStatus === 'connected') {
      setShowConnectionFlash(true);
      setTimeout(() => setShowConnectionFlash(false), 500);
    }
    prevWsStatus.current = wsStatus;
  }, [wsStatus]);

  const isConnected = wsStatus === 'connected';
  const isDimmed = wsStatus === 'disconnected' || wsStatus === 'error';

  return (
    <main className="min-h-screen bg-[#0A1628] text-white cyber-bg">
      {/* TOP STATUS BAR — full width */}
      <div className={`fade-in-up fade-in-delay-1 ${showConnectionFlash ? 'connected-flash' : ''}`}>
        <StatusBar
          wsStatus={wsStatus}
          faceDetected={vitals.face_detected}
          signalQuality={vitals.signal_quality}
          qualityLabel={vitals.quality_label}
          processingMs={vitals.processing_time_ms}
          isRunning={isRunning}
          isSynthetic={vitals.is_synthetic}
        />
      </div>

      {/* MAIN CONTENT — padded container */}
      <div className="container mx-auto px-4 py-6 max-w-[1600px]">
        {/* ROW 1: Camera + Green Metrics */}
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-4 mb-4">
          {/* Camera — takes 3/5 width */}
          <div className={`lg:col-span-3 fade-in-up fade-in-delay-2 ${isDimmed ? 'opacity-60' : ''} ${showConnectionFlash ? 'connected-flash' : ''}`}>
            <CameraFeed
              videoRef={videoRef}
              canvasRef={canvasRef}
              isRunning={isRunning}
              isSynthetic={vitals.is_synthetic}
              faceDetected={vitals.face_detected}
              signalQuality={vitals.signal_quality}
              onStartWebcam={startWebcam}
              onStartSynthetic={startSynthetic}
              onStop={stop}
            />
          </div>

          {/* Green metrics — takes 2/5 width, stacked */}
          <div className="lg:col-span-2 flex flex-col gap-4">
            <div className={`fade-in-up fade-in-delay-2 ${isDimmed ? 'opacity-60' : ''} ${showCelebration && vitals.bpm_ready ? 'celebration-flash' : ''}`}>
              <BPMCard vitals={vitals} />
            </div>
            <div className={`fade-in-up fade-in-delay-3 ${isDimmed ? 'opacity-60' : ''} ${showCelebration && vitals.stress_ready ? 'celebration-flash' : ''}`}>
              <StressCard vitals={vitals} />
            </div>
            <div className={`fade-in-up fade-in-delay-4 ${isDimmed ? 'opacity-60' : ''} ${showCelebration && vitals.autonomic_ready ? 'celebration-flash' : ''}`}>
              <AutonomicCard vitals={vitals} />
            </div>
          </div>
        </div>

        {/* ROW 2: Yellow Metrics — 4 columns */}
        <div className={`fade-in-up fade-in-delay-3 mb-4 ${isDimmed ? 'opacity-60' : ''}`}>
          <YellowMetrics vitals={vitals} />
        </div>

        {/* ROW 3: Charts — 2 columns */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-4">
          <div className={`lg:col-span-2 cyber-card p-4 fade-in-up fade-in-delay-4 ${isDimmed ? 'opacity-60' : ''}`}>
            <h3 className="text-xs text-[#6B7280] font-mono mb-2">BPM TREND</h3>
            <BPMChart bpmHistory={bpmHistory} isRunning={isRunning} />
          </div>
          <div className={`cyber-card p-4 fade-in-up fade-in-delay-5 ${isDimmed ? 'opacity-60' : ''}`}>
            <h3 className="text-xs text-[#6B7280] font-mono mb-2">FILTERED SIGNAL</h3>
            <SignalChart
              filteredSignal={vitals.filtered_signal}
              isRunning={isRunning}
            />
          </div>
        </div>

        {/* ROW 4: Vision Roadmap */}
        <div className="fade-in-up fade-in-delay-5">
          <VisionRoadmap />
        </div>

        {/* FOOTER */}
        <footer className="mt-8 pt-4 border-t border-[#1E3A5F]">
          <div className="grid grid-cols-3 text-xs text-[#6B7280]">
            <span>Built with 💓 for hackathon</span>
            <span className="text-center">Based on Li et al. CVPR 2014</span>
            <span className="text-right">⚠️ Not for clinical use</span>
          </div>
        </footer>
      </div>

      {/* Error banners */}
      {wsError && (
        <div className="fixed bottom-4 right-4 bg-red-900/80 border border-red-500 rounded-lg p-4 text-sm max-w-sm glow-red">
          <p className="font-bold text-red-400">Connection Error</p>
          <p className="text-gray-300">{wsError}</p>
          <p className="text-gray-400 text-xs mt-1">
            Make sure backend is running: uvicorn server.main:app --port 8000
          </p>
        </div>
      )}
    </main>
  );
}