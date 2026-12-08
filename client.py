"""Two-party SecureChat CLI client."""
import argparse
import asyncio
import json
import sys
import websockets
from securechat.crypto import Identity, SecureSession

async def run(args):
    identity = Identity.load_or_create(args.username)
    print(f"Identity fingerprint for {args.username}: {identity.fingerprint}")
    print("Share this fingerprint with your peer through a separate trusted channel.")
    session = SecureSession(identity, args.room, args.trust_peer)
    async with websockets.connect(args.server) as ws:
        await ws.send(json.dumps({"type": "join", "room": args.room}))
        hello_sent = False
        handshake_done = asyncio.Event()

        async def receive():
            nonlocal hello_sent
            async for raw in ws:
                frame = json.loads(raw)
                kind = frame.get("type")
                if kind == "status":
                    print(f"[server] {frame['message']}")
                    if frame["message"] == "Peer connected" and not hello_sent:
                        await ws.send(json.dumps(session.make_hello()))
                        hello_sent = True
                elif kind == "hello":
                    try:
                        session.accept_hello(frame)
                        print(f"[secure] Authenticated peer: {session.peer_name}")
                        print("[secure] Session established. Messages are end-to-end encrypted.")
                        handshake_done.set()
                    except Exception as exc:
                        print(f"[security] Handshake rejected: {exc}")
                        await ws.close()
                        return
                elif kind == "message":
                    try:
                        text = session.decrypt(frame)
                        print(f"\n{frame['sender']}: {text}\n> ", end="", flush=True)
                    except Exception as exc:
                        print(f"\n[security] Message rejected: {exc}\n> ", end="", flush=True)

        receiver = asyncio.create_task(receive())
        try:
            while not receiver.done():
                line = await asyncio.to_thread(input, "> ")
                if line.strip().lower() in {"/quit", "/exit"}:
                    break
                if not line:
                    continue
                if not handshake_done.is_set():
                    print("Handshake is not complete yet; wait for your peer.")
                    continue
                await ws.send(json.dumps(session.encrypt(line)))
        except (EOFError, KeyboardInterrupt):
            pass
        finally:
            receiver.cancel()
            await asyncio.gather(receiver, return_exceptions=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SecureChat encrypted messaging client")
    parser.add_argument("username")
    parser.add_argument("--room", default="demo")
    parser.add_argument("--server", default="ws://127.0.0.1:8765")
    parser.add_argument("--trust-peer", required=True, help="Peer Ed25519 fingerprint, obtained out-of-band")
    asyncio.run(run(parser.parse_args()))
