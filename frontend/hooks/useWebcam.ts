import { useRef, useCallback, useState, useEffect } from 'react';

interface UseWebcamReturn {
  videoRef: React.RefObject<HTMLVideoElement>;
  canvasRef: React.RefObject<HTMLCanvasElement>;
  isCapturing: boolean;
  startCapture: (fps?: number, onFrame?: (b64: string) => void) => Promise<void>;
  stopCapture: () => void;
  error: string | null;
  actualFps: number;
}

export function useWebcam(): UseWebcamReturn {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const intervalRef = useRef<NodeJS.Timeout>();
  const streamRef = useRef<MediaStream | null>(null);

  const [isCapturing, setIsCapturing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [actualFps, setActualFps] = useState(30);

  const startCapture = useCallback(
    async (fps: number = 30, onFrame?: (b64: string) => void) => {
      try {
        setError(null);

        // Request webcam
        const stream = await navigator.mediaDevices.getUserMedia({
          video: {
            width: { ideal: 640 },
            height: { ideal: 480 },
            frameRate: { ideal: fps },
          },
        });

        streamRef.current = stream;

        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          await videoRef.current.play();
        }

        // Get actual FPS from track
        const track = stream.getVideoTracks()[0];
        const settings = track.getSettings();
        const realFps = settings.frameRate || fps;
        setActualFps(Math.round(realFps));

        setIsCapturing(true);

        // Capture frames at specified interval
        const interval = Math.round(1000 / fps);
        intervalRef.current = setInterval(() => {
          if (!videoRef.current || !canvasRef.current) return;

          const video = videoRef.current;
          const canvas = canvasRef.current;
          const ctx = canvas.getContext('2d');

          if (!ctx || video.readyState !== video.HAVE_ENOUGH_DATA) return;

          canvas.width = video.videoWidth || 640;
          canvas.height = video.videoHeight || 480;
          ctx.drawImage(video, 0, 0);

          // Convert to base64 JPEG (0.7 quality = good balance)
          const b64 = canvas.toDataURL('image/jpeg', 0.7).split(',')[1]; // remove data:image/jpeg;base64, prefix

          if (onFrame) onFrame(b64);
        }, interval);
      } catch (err: unknown) {
        const errMessage = err instanceof Error ? err.message : 'Webcam access denied';
        setError(errMessage);
        setIsCapturing(false);
      }
    },
    []
  );

  const stopCapture = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
    }
    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
    setIsCapturing(false);
  }, []);

  useEffect(() => {
    return () => stopCapture();
  }, [stopCapture]);

  return {
    videoRef,
    canvasRef,
    isCapturing,
    startCapture,
    stopCapture,
    error,
    actualFps,
  };
}