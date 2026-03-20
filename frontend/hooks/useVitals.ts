import { useState, useCallback, useRef, useEffect } from 'react';
import { useWebSocket } from './useWebSocket';
import { useWebcam } from './useWebcam';
import { VitalsData } from '@/types/vitals';

type InputMode = 'webcam' | 'synthetic' | 'idle';

interface UseVitalsReturn {
  vitals: VitalsData;
  mode: InputMode;
  wsStatus: string;
  isRunning: boolean;
  bpmHistory: number[];
  startWebcam: () => Promise<void>;
  startSynthetic: () => void;
  stop: () => void;
  webcamError: string | null;
  wsError: string | null;
  videoRef: React.RefObject<HTMLVideoElement>;
  canvasRef: React.RefObject<HTMLCanvasElement>;
}

const WS_URL = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000/ws/vitals';

export function useVitals(): UseVitalsReturn {
  const ws = useWebSocket(WS_URL);
  const webcam = useWebcam();

  const [mode, setMode] = useState<InputMode>('idle');
  const [isRunning, setIsRunning] = useState(false);
  const [bpmHistory, setBpmHistory] = useState<number[]>([]);

  const syntheticIntervalRef = useRef<NodeJS.Timeout>();
  const syntheticFrameRef = useRef(0);

  // Track BPM history
  useEffect(() => {
    if (ws.vitals.bpm && ws.vitals.bpm_ready) {
      setBpmHistory((prev) => {
        const next = [...prev, ws.vitals.bpm!];
        return next.slice(-60); // keep last 60 readings
      });
    }
  }, [ws.vitals.bpm, ws.vitals.bpm_ready]);

  const startWebcam = useCallback(async () => {
    setMode('webcam');
    ws.connect('webcam', 30);

    // Small delay for WS connection
    await new Promise((r) => setTimeout(r, 500));

    await webcam.startCapture(30, (frameB64) => {
      ws.sendFrame(frameB64);
    });

    setIsRunning(true);
  }, [ws, webcam]);

  const startSynthetic = useCallback(() => {
    setMode('synthetic');
    ws.connect('synthetic', 30);
    syntheticFrameRef.current = 0;

    // Wait for WS connection then start sending synthetic frames
    setTimeout(() => {
      syntheticIntervalRef.current = setInterval(() => {
        ws.sendSyntheticFrame(syntheticFrameRef.current++);
      }, 1000 / 30); // 30 fps
    }, 600);

    setIsRunning(true);
  }, [ws]);

  const stop = useCallback(() => {
    webcam.stopCapture();
    ws.disconnect();

    if (syntheticIntervalRef.current) {
      clearInterval(syntheticIntervalRef.current);
    }

    syntheticFrameRef.current = 0;
    setMode('idle');
    setIsRunning(false);
    setBpmHistory([]);
  }, [webcam, ws]);

  useEffect(() => {
    return () => {
      if (syntheticIntervalRef.current) {
        clearInterval(syntheticIntervalRef.current);
      }
    };
  }, []);

  return {
    vitals: ws.vitals,
    mode,
    wsStatus: ws.status,
    isRunning,
    bpmHistory,
    startWebcam,
    startSynthetic,
    stop,
    webcamError: webcam.error,
    wsError: ws.error,
    videoRef: webcam.videoRef,
    canvasRef: webcam.canvasRef,
  };
}