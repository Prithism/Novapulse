import { useEffect, useRef, useCallback, useState } from 'react';
import { VitalsData, defaultVitals } from '@/types/vitals';

type WSStatus = 'connecting' | 'connected' | 'disconnected' | 'error';

interface UseWebSocketReturn {
  vitals: VitalsData;
  status: WSStatus;
  connect: (mode: 'webcam' | 'synthetic', fps?: number) => void;
  disconnect: () => void;
  sendFrame: (frameB64: string) => void;
  sendSyntheticFrame: (index: number) => void;
  error: string | null;
}

export function useWebSocket(url: string): UseWebSocketReturn {
  const wsRef = useRef<WebSocket | null>(null);
  const [vitals, setVitals] = useState<VitalsData>(defaultVitals);
  const [status, setStatus] = useState<WSStatus>('disconnected');
  const [error, setError] = useState<string | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout>();

  const connect = useCallback(
    (mode: 'webcam' | 'synthetic' = 'webcam', fps: number = 30) => {
      // Clean up existing connection
      if (wsRef.current) {
        wsRef.current.close();
      }

      setStatus('connecting');
      setError(null);

      const ws = new WebSocket(url);
      wsRef.current = ws;

      ws.onopen = () => {
        setStatus('connected');
        // Send session config as first message
        ws.send(
          JSON.stringify({
            fps,
            buffer_seconds: 10,
            input_mode: mode,
          })
        );
      };

      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data);
          if (msg.type === 'vitals') {
            setVitals((prev) => ({ ...prev, ...msg.data }));
          } else if (msg.type === 'session_started') {
            console.log('Session started:', msg);
          } else if (msg.type === 'error') {
            setError(msg.message);
          }
          // Ignore ping messages
        } catch (e) {
          console.error('WS parse error:', e);
        }
      };

      ws.onclose = () => {
        setStatus('disconnected');
        wsRef.current = null;
      };

      ws.onerror = () => {
        setStatus('error');
        setError('WebSocket connection failed. Is the backend running?');
      };
    },
    [url]
  );

  const disconnect = useCallback(() => {
    if (wsRef.current) {
      wsRef.current.send(JSON.stringify({ type: 'stop' }));
      wsRef.current.close();
      wsRef.current = null;
    }
    setStatus('disconnected');
    setVitals(defaultVitals);
  }, []);

  const sendFrame = useCallback((frameB64: string) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(
        JSON.stringify({
          type: 'frame',
          frame_b64: frameB64,
        })
      );
    }
  }, []);

  const sendSyntheticFrame = useCallback((index: number) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(
        JSON.stringify({
          type: 'synthetic_frame',
          frame_index: index,
        })
      );
    }
  }, []);

  useEffect(() => {
    return () => {
      wsRef.current?.close();
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
    };
  }, []);

  return {
    vitals,
    status,
    connect,
    disconnect,
    sendFrame,
    sendSyntheticFrame,
    error,
  };
}