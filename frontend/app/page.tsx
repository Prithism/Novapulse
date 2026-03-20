"use client";

import { useState, useEffect, useRef, useCallback } from "react";
import { Activity, Heart, Brain, Eye, Wind, Zap, Gauge, Timer, Video, Wifi, WifiOff } from "lucide-react";
import { VitalsData, defaultVitals } from "@/types/vitals";

export default function Home() {
  const [vitals, setVitals] = useState<VitalsData>(defaultVitals);
  const [connected, setConnected] = useState(false);
  const [connecting, setConnecting] = useState(false);
  const [inputMode, setInputMode] = useState<"webcam" | "synthetic">("synthetic");
  const wsRef = useRef<WebSocket | null>(null);
  const frameIndexRef = useRef(0);
  const animationRef = useRef<number | null>(null);

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;
    
    setConnecting(true);
    const ws = new WebSocket("ws://localhost:8000/ws/vitals");
    wsRef.current = ws;

    ws.onopen = () => {
      console.log("WebSocket connected");
      setConnected(true);
      setConnecting(false);
      
      // Send session config
      ws.send(JSON.stringify({
        type: "session_config",
        fps: 30,
        buffer_seconds: 10,
        input_mode: inputMode
      }));
    };

    ws.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data);
        
        if (message.type === "session_started") {
          console.log("Session started:", message);
          startFrameLoop();
        } else if (message.type === "vitals") {
          setVitals(message.data);
        } else if (message.type === "ping") {
          // Keepalive received
        } else if (message.type === "error") {
          console.error("Server error:", message.message);
        }
      } catch (e) {
        console.error("Failed to parse message:", e);
      }
    };

    ws.onclose = () => {
      console.log("WebSocket disconnected");
      setConnected(false);
      setConnecting(false);
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };

    ws.onerror = (error) => {
      console.error("WebSocket error:", error);
      setConnecting(false);
    };
  }, [inputMode]);

  const disconnect = useCallback(() => {
    if (wsRef.current) {
      wsRef.current.send(JSON.stringify({ type: "stop" }));
      wsRef.current.close();
      wsRef.current = null;
    }
    if (animationRef.current) {
      cancelAnimationFrame(animationRef.current);
    }
    setConnected(false);
  }, []);

  const startFrameLoop = useCallback(() => {
    const sendFrame = () => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        if (inputMode === "synthetic") {
          wsRef.current.send(JSON.stringify({
            type: "synthetic_frame",
            frame_index: frameIndexRef.current
          }));
          frameIndexRef.current++;
        } else {
          // Webcam mode - would need to capture from video element
          // For now, just send a placeholder
        }
      }
      animationRef.current = requestAnimationFrame(sendFrame);
    };
    sendFrame();
  }, [inputMode]);

  useEffect(() => {
    return () => {
      disconnect();
    };
  }, [disconnect]);

  const getConfidenceColor = (confidence: string) => {
    switch (confidence) {
      case "high": return "text-green-tier";
      case "medium": return "text-yellow-tier";
      default: return "text-muted";
    }
  };

  return (
    <div className="min-h-screen p-6">
      {/* Header */}
      <header className="flex items-center justify-between mb-8">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-xl bg-primary/20 flex items-center justify-center glow-teal">
            <Activity className="w-7 h-7 text-primary" />
          </div>
          <div>
            <h1 className="text-2xl font-bold gradient-text">NovaPulse</h1>
            <p className="text-sm text-muted">Contactless Vitals Monitoring</p>
          </div>
        </div>
        
        <div className="flex items-center gap-4">
          {/* Connection Status */}
          <div className="flex items-center gap-2 cyber-card px-4 py-2">
            {connected ? (
              <>
                <Wifi className="w-4 h-4 text-green-tier" />
                <span className="text-sm text-green-tier">Connected</span>
              </>
            ) : (
              <>
                <WifiOff className="w-4 h-4 text-muted" />
                <span className="text-sm text-muted">Disconnected</span>
              </>
            )}
          </div>
          
          {/* Connect/Disconnect Button */}
          {!connected ? (
            <button
              onClick={connect}
              disabled={connecting}
              className="cyber-card px-6 py-2 text-primary hover:bg-primary/10 transition-colors disabled:opacity-50"
            >
              {connecting ? "Connecting..." : "Start Session"}
            </button>
          ) : (
            <button
              onClick={disconnect}
              className="cyber-card px-6 py-2 text-red-tier hover:bg-red-tier/10 transition-colors"
            >
              Stop
            </button>
          )}
        </div>
      </header>

      {/* Input Mode Toggle */}
      <div className="flex gap-2 mb-6">
        <button
          onClick={() => { setInputMode("synthetic"); if (connected) { disconnect(); setTimeout(connect, 100); }}}
          className={`cyber-card px-4 py-2 text-sm transition-colors ${inputMode === "synthetic" ? "text-primary bg-primary/10" : "text-muted hover:text-text"}`}
        >
          <Video className="w-4 h-4 inline mr-2" />
          Synthetic
        </button>
        <button
          onClick={() => { setInputMode("webcam"); if (connected) { disconnect(); setTimeout(connect, 100); }}}
          className={`cyber-card px-4 py-2 text-sm transition-colors ${inputMode === "webcam" ? "text-primary bg-primary/10" : "text-muted hover:text-text"}`}
        >
          <Video className="w-4 h-4 inline mr-2" />
          Webcam
        </button>
      </div>

      {/* Main Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {/* BPM Card - Green Tier */}
        <div className="cyber-card p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Heart className={`w-5 h-5 ${vitals.bpm_ready ? "text-green-tier animate-heartbeat" : "text-muted"}`} />
              <span className="text-muted text-sm">Heart Rate</span>
            </div>
            <div className={`status-dot ${vitals.bpm_ready ? "bg-green-tier" : "bg-muted"}`} />
          </div>
          <div className="metric-value">
            {vitals.bpm_ready && vitals.bpm ? (
              <>
                {vitals.bpm}
                <span className="text-lg ml-1">BPM</span>
              </>
            ) : (
              <span className="text-2xl text-muted">---</span>
            )}
          </div>
          {vitals.bpm_ready && (
            <div className={`text-sm mt-2 ${getConfidenceColor(vitals.bpm_confidence)}`}>
              Confidence: {vitals.bpm_confidence}
            </div>
          )}
        </div>

        {/* Stress Card - Green Tier */}
        <div className="cyber-card p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Brain className={`w-5 h-5 ${vitals.stress_ready ? "text-green-tier" : "text-muted"}`} />
              <span className="text-muted text-sm">Cardiac Stress</span>
            </div>
            <div className={`status-dot ${vitals.stress_ready ? "bg-green-tier" : "bg-muted"}`} />
          </div>
          <div className="text-xl font-semibold" style={{ color: vitals.stress_color }}>
            {vitals.stress_label}
          </div>
          <div className="progress-bar mt-3">
            <div 
              className="progress-bar-fill" 
              style={{ 
                width: `${vitals.stress_score}%`,
                backgroundColor: vitals.stress_color 
              }} 
            />
          </div>
        </div>

        {/* Autonomic Card - Green Tier */}
        <div className="cyber-card p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Activity className={`w-5 h-5 ${vitals.autonomic_ready ? "text-green-tier" : "text-muted"}`} />
              <span className="text-muted text-sm">Autonomic Balance</span>
            </div>
            <div className={`status-dot ${vitals.autonomic_ready ? "bg-green-tier" : "bg-muted"}`} />
          </div>
          <div className="text-xl font-semibold text-text">
            {vitals.autonomic_label}
          </div>
          <div className="progress-bar mt-3">
            <div 
              className="progress-bar-fill bg-primary"
              style={{ width: `${vitals.autonomic_bar * 100}%` }} 
            />
          </div>
          <p className="text-sm text-muted mt-2">{vitals.autonomic_description}</p>
        </div>

        {/* Blink Rate Card - Yellow Tier */}
        <div className="cyber-card p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Eye className={`w-5 h-5 ${vitals.blink_ready ? "text-yellow-tier" : "text-muted"}`} />
              <span className="text-muted text-sm">Blink Rate</span>
            </div>
            <div className={`status-dot ${vitals.blink_ready ? "bg-yellow-tier" : "bg-muted"}`} />
          </div>
          <div className="metric-value text-4xl">
            {vitals.blink_ready && vitals.blink_rate ? (
              <>
                {vitals.blink_rate}
                <span className="text-lg ml-1">/min</span>
              </>
            ) : (
              <span className="text-2xl text-muted">---</span>
            )}
          </div>
        </div>

        {/* Fatigue Card - Yellow Tier */}
        <div className="cyber-card p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Wind className={`w-5 h-5 ${vitals.fatigue_ready ? "text-yellow-tier" : "text-muted"}`} />
              <span className="text-muted text-sm">Fatigue</span>
            </div>
            <div className={`status-dot ${vitals.fatigue_ready ? "bg-yellow-tier" : "bg-muted"}`} />
          </div>
          <div className="text-xl font-semibold" style={{ color: vitals.fatigue_color }}>
            {vitals.fatigue_label}
          </div>
        </div>

        {/* CNI Score Card - Yellow Tier */}
        <div className="cyber-card p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Gauge className={`w-5 h-5 ${vitals.cni_ready ? "text-yellow-tier" : "text-muted"}`} />
              <span className="text-muted text-sm">CNI Score</span>
            </div>
            <div className={`status-dot ${vitals.cni_ready ? "bg-yellow-tier" : "bg-muted"}`} />
          </div>
          <div className="flex items-baseline gap-3">
            <div className="metric-value text-4xl" style={{ color: vitals.cni_color }}>
              {vitals.cni_ready && vitals.cni_score !== null ? vitals.cni_score : "---"}
            </div>
            {vitals.cni_ready && (
              <span className="text-2xl font-bold" style={{ color: vitals.cni_color }}>
                {vitals.cni_grade}
              </span>
            )}
          </div>
          {vitals.cni_ready && (
            <div className="text-sm mt-2" style={{ color: vitals.cni_color }}>
              {vitals.cni_label}
            </div>
          )}
        </div>

        {/* Perfusion Card - Yellow Tier */}
        <div className="cyber-card p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Zap className={`w-5 h-5 ${vitals.perfusion_ready ? "text-yellow-tier" : "text-muted"}`} />
              <span className="text-muted text-sm">Perfusion Index</span>
            </div>
            <div className={`status-dot ${vitals.perfusion_ready ? "bg-yellow-tier" : "bg-muted"}`} />
          </div>
          <div className="text-xl font-semibold" style={{ color: vitals.perfusion_color }}>
            {vitals.perfusion_ready && vitals.perfusion_value !== null 
              ? `${vitals.perfusion_value} - ${vitals.perfusion_label}`
              : "---"}
          </div>
          <div className="progress-bar mt-3">
            <div 
              className="progress-bar-fill" 
              style={{ 
                width: `${vitals.perfusion_bar * 100}%`,
                backgroundColor: vitals.perfusion_color 
              }} 
            />
          </div>
        </div>

        {/* Session Stats */}
        <div className="cyber-card p-6">
          <div className="flex items-center gap-2 mb-4">
            <Timer className="w-5 h-5 text-muted" />
            <span className="text-muted text-sm">Session Stats</span>
          </div>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-muted">Duration</span>
              <span>{vitals.session_duration.toFixed(1)}s</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted">Frames</span>
              <span>{vitals.total_frames}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted">Face Detection</span>
              <span>{vitals.face_detection_rate.toFixed(1)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted">Processing</span>
              <span>{vitals.processing_time_ms.toFixed(1)}ms</span>
            </div>
          </div>
        </div>

        {/* Signal Quality */}
        <div className="cyber-card p-6">
          <div className="flex items-center justify-between mb-4">
            <span className="text-muted text-sm">Signal Quality</span>
            <span className={vitals.signal_quality > 70 ? "text-green-tier" : vitals.signal_quality > 40 ? "text-yellow-tier" : "text-red-tier"}>
              {vitals.quality_label}
            </span>
          </div>
          <div className="progress-bar">
            <div 
              className="progress-bar-fill"
              style={{ 
                width: `${vitals.signal_quality}%`,
                backgroundColor: vitals.signal_quality > 70 ? "#10B981" : vitals.signal_quality > 40 ? "#F59E0B" : "#EF4444"
              }} 
            />
          </div>
          <div className="text-sm text-muted mt-2">
            {vitals.seconds_of_data.toFixed(1)}s of data
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="mt-8 text-center text-muted text-sm">
        <p>NovaPulse v1.0.0 • Contactless Vitals Monitoring</p>
      </footer>
    </div>
  );
}