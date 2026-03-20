"""FastAPI app with WebSocket endpoint."""
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import json
import asyncio

from .ws_handler import VitalsSession
from .schemas import SessionConfig

app = FastAPI(title="NovaPulse API", version="1.0.0")

# Allow Next.js dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "NovaPulse API"}


@app.websocket("/ws/vitals")
async def vitals_websocket(websocket: WebSocket):
    await websocket.accept()
    session = VitalsSession(websocket)

    try:
        # First message must be SessionConfig
        config_raw = await websocket.receive_text()
        config_data = json.loads(config_raw)
        config = SessionConfig(**config_data)

        await session.start(config)

        # Confirm session started
        await websocket.send_json({
            "type": "session_started",
            "fps": config.fps,
            "mode": config.input_mode
        })

        # Main frame processing loop
        while True:
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=5.0)
                message = json.loads(data)
                msg_type = message.get("type", "frame")

                if msg_type == "frame":
                    output = await session.process_frame(message["frame_b64"])
                    await websocket.send_json({
                        "type": "vitals",
                        "data": output.dict()
                    })
                elif msg_type == "synthetic_frame":
                    output = await session.process_synthetic(message.get("frame_index", 0))
                    await websocket.send_json({
                        "type": "vitals",
                        "data": output.dict()
                    })
                elif msg_type == "stop":
                    break

            except asyncio.TimeoutError:
                # Send keepalive
                await websocket.send_json({"type": "ping"})
            except WebSocketDisconnect:
                print("Client disconnected")
            except Exception as e:
                print(f"WebSocket error: {e}")
                try:
                    await websocket.send_json({
                        "type": "error",
                        "message": str(e)
                    })
                except:
                    pass
    finally:
        session.stop()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server.main:app", host="0.0.0.0", port=8000, reload=True)