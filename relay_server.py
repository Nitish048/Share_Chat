"""Untrusted local WebSocket relay: routes opaque SecureChat frames only."""
from __future__ import annotations

import asyncio
import json
import re
from collections import defaultdict

import websockets
from websockets.exceptions import ConnectionClosed

ROOMS: dict[str, set] = defaultdict(set)
ROOM_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,48}$")
MAX_FRAME_BYTES = 256_000

async def handler(ws):
    room = None
    try:
        raw_join = await asyncio.wait_for(ws.recv(), timeout=15)
        if not isinstance(raw_join, str) or len(raw_join.encode("utf-8")) > 4096:
            await ws.close(code=1008, reason="Invalid join frame")
            return
        first = json.loads(raw_join)
        if not isinstance(first, dict) or first.get("type") != "join":
            await ws.close(code=1008, reason="First frame must join a room")
            return
        room = first.get("room")
        if not isinstance(room, str) or not ROOM_PATTERN.fullmatch(room):
            await ws.close(code=1008, reason="Invalid room name")
            return

        peers = ROOMS[room]
        if len(peers) >= 2:
            await ws.close(code=1008, reason="Room is limited to two participants")
            return
        peers.add(ws)
        await ws.send(json.dumps({"type": "status", "message": "Joined room; waiting for peer"}))
        if len(peers) == 2:
            for peer in tuple(peers):
                await peer.send(json.dumps({"type": "status", "message": "Peer connected"}))

        async for raw in ws:
            if not isinstance(raw, str) or len(raw.encode("utf-8")) > MAX_FRAME_BYTES:
                await ws.close(code=1009, reason="Frame too large or invalid")
                break
            # The relay deliberately does not parse, decrypt, or modify protocol frames.
            for peer in tuple(peers):
                if peer is not ws:
                    print(f"[RELAY] Forwarded protocol frame: {len(raw.encode('utf-8'))} bytes")
                    await peer.send(raw)
    except (ConnectionClosed, json.JSONDecodeError, asyncio.TimeoutError):
        pass
    finally:
        if room and room in ROOMS:
            ROOMS[room].discard(ws)
            if not ROOMS[room]:
                ROOMS.pop(room, None)


async def main():
    print("SecureChat relay listening on ws://127.0.0.1:8765")
    async with websockets.serve(handler, "127.0.0.1", 8765, max_size=MAX_FRAME_BYTES, ping_interval=20):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
