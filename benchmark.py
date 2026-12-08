"""Measure SecureChat protocol timings on the machine running this script.

Results are measurements, not hard-coded claims. Run from the project root:
    python benchmark.py --messages 1000 --payload-bytes 256
"""
from __future__ import annotations
import argparse
import json
import statistics
import time
from pathlib import Path
from securechat.crypto import Identity, SecureSession


def summary(values_ns: list[int]) -> dict[str, float]:
    ordered = sorted(values_ns)
    return {
        "mean_ms": statistics.mean(values_ns) / 1_000_000,
        "median_ms": statistics.median(values_ns) / 1_000_000,
        "p95_ms": ordered[min(len(ordered) - 1, int(len(ordered) * 0.95))] / 1_000_000,
        "min_ms": min(values_ns) / 1_000_000,
        "max_ms": max(values_ns) / 1_000_000,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark SecureChat cryptographic operations")
    parser.add_argument("--messages", type=int, default=1000)
    parser.add_argument("--payload-bytes", type=int, default=256)
    parser.add_argument("--json-out", default="benchmark_results.json")
    args = parser.parse_args()
    if args.messages < 10 or args.payload_bytes < 1 or args.payload_bytes > 1_000_000:
        parser.error("Use at least 10 messages and a payload size from 1 to 1,000,000 bytes")

    alice = Identity.load_or_create("benchmark_alice")
    bob = Identity.load_or_create("benchmark_bob")
    handshake_times = []
    for _ in range(30):
        a = SecureSession(alice, "benchmark-room", bob.fingerprint)
        b = SecureSession(bob, "benchmark-room", alice.fingerprint)
        started = time.perf_counter_ns()
        hello_a, hello_b = a.make_hello(), b.make_hello()
        a.accept_hello(hello_b)
        b.accept_hello(hello_a)
        handshake_times.append(time.perf_counter_ns() - started)

    sender = SecureSession(alice, "benchmark-room", bob.fingerprint)
    receiver = SecureSession(bob, "benchmark-room", alice.fingerprint)
    hello_sender, hello_receiver = sender.make_hello(), receiver.make_hello()
    sender.accept_hello(hello_receiver)
    receiver.accept_hello(hello_sender)
    payload = "S" * args.payload_bytes
    encryption_times, decryption_times = [], []
    total_started = time.perf_counter_ns()
    for _ in range(args.messages):
        started = time.perf_counter_ns()
        record = sender.encrypt(payload)
        encryption_times.append(time.perf_counter_ns() - started)
        started = time.perf_counter_ns()
        recovered = receiver.decrypt(record)
        decryption_times.append(time.perf_counter_ns() - started)
        if recovered != payload:
            raise RuntimeError("Benchmark integrity check failed")
    elapsed = time.perf_counter_ns() - total_started
    elapsed_seconds = elapsed / 1_000_000_000
    results = {
        "environment": {"python": __import__("sys").version.split()[0], "platform": __import__("platform").platform()},
        "configuration": {"messages": args.messages, "payload_bytes": args.payload_bytes},
        "handshake_pair": summary(handshake_times),
        "encryption": summary(encryption_times),
        "decryption": summary(decryption_times),
        "combined_message_pairs_per_second": args.messages / elapsed_seconds,
        "elapsed_seconds": elapsed_seconds,
        "note": "Local microbenchmark; results depend on hardware, runtime and system load. Not a network-latency benchmark.",
    }
    Path(args.json_out).write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))
    print(f"\nSaved results to {args.json_out}")

if __name__ == "__main__":
    main()
