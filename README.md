# SecureChat — A Custom End-to-End Encrypted Messaging Protocol with Attack Analysis

**Academic prototype | Python + WebSocket relay + browser Web Crypto**

SecureChat is a two-person messaging demonstration. Messages are encrypted on the sender's device and decrypted only on the recipient's device. The relay forwards opaque protocol frames and does not receive plaintext or session keys.

> **Safety notice:** This is a learning/research prototype, not an audited production messenger. Do not use it for sensitive or real-world confidential communication.

## Project contents

```text
securechat_project/
├── securechat/crypto.py          # Python protocol implementation
├── relay_server.py               # Untrusted two-person WebSocket relay
├── client.py                     # Optional terminal client
├── web_ui_server.py              # Local static web server
├── web/
│   ├── index.html                 # Chat UI
│   ├── app.js                     # Browser cryptographic client
│   ├── styles.css                 # Chat UI styling
│   ├── attack-lab.html             # Security lab page
│   ├── attack-lab.js               # Browser-side controlled tests
│   └── attack-lab.css              # Lab styling
├── tests/test_crypto.py           # Automated protocol tests
├── attack_demo.py                 # Python attack demonstrations
├── benchmark.py                   # Reproducible local microbenchmark
├── docs/                           # Report, diagrams and presentation notes
├── setup_windows.bat              # Windows dependency setup
├── start_securechat_windows.bat   # Start relay + web app
└── requirements.txt
```

## Quick start — Windows

1. Install **Python 3.10 or newer** from python.org. During installation, enable **Add Python to PATH**.
2. Extract this ZIP to a normal folder (for example `Desktop\SecureChat`).
3. Double-click `setup_windows.bat` and wait for dependency installation to finish.
4. Double-click `start_securechat_windows.bat`.
5. Your browser opens `http://127.0.0.1:8000`.

The launcher opens two terminal windows: one for the relay and one for the web UI. Keep both open while using SecureChat.

### Connect Alice and Bob on one computer

1. Open the web page in **two separate browser profiles** (recommended) or two browser windows.
2. In the first, enter username `alice` and room `demo-room`; click **Generate / load my identity**. Copy Alice's fingerprint.
3. In the second, enter username `bob` and the same room `demo-room`; generate Bob's identity and copy his fingerprint.
4. Exchange fingerprints using a separate trusted channel. For a classroom demo, you can copy them directly between your own two browser profiles.
5. Paste Bob's fingerprint into Alice's **Peer's trusted fingerprint** field, and Alice's into Bob's field.
6. Click **Connect securely** in both tabs. Wait for **Authenticated · AES-256-GCM** / **Session established**.
7. Send messages. Open **Security Lab** to run the controlled attack tests.

**Important:** If you use two ordinary tabs in the same browser profile, their local storage is shared, but identities are stored under separate usernames. Separate profiles are a cleaner demo setup. Do not delete browser storage between identity generation and connection or you will change the identity fingerprint.

## Quick start — macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Terminal 1:
```bash
python relay_server.py
```

Terminal 2:
```bash
python web_ui_server.py
```

Open `http://127.0.0.1:8000` in two browser profiles and follow the Alice/Bob steps above.

## Run the Python tests

Windows:
```bat
run_tests_windows.bat
```

Any platform:
```bash
python -m unittest discover -s tests -v
```

The tests cover legitimate message delivery, ciphertext tampering, replay rejection, wrong fingerprints, handshake room binding, signature tampering, sender/recipient spoofing, ephemeral transcript binding, nonce layout, counter type validation and username validation.

## Run attack demonstrations

```bash
python attack_demo.py
```

Expected results:
- Legitimate encrypted message: decrypted successfully.
- Ciphertext modification: rejected by AES-GCM authentication.
- Replayed record: rejected by the monotonic counter check.
- Identity substitution: rejected because the presented public key does not match the trusted fingerprint.

The browser Security Lab includes additional isolated demonstrations for metadata manipulation and relay-frame plaintext exposure. These are controlled test simulations, not attacks against external services.

## Run performance measurements

```bash
python benchmark.py --messages 1000 --payload-bytes 256 --json-out benchmark_results.json
```

The script measures local handshake, encryption and decryption timings and writes measured values to JSON. Results depend on your CPU, Python version, cryptography library and system load. It is **not** a network latency benchmark. Use your own machine's output in your project report; do not present sample values from another machine as your results.

## Protocol design

1. Each participant has a long-term Ed25519 identity key pair. The private key is stored locally; the public-key fingerprint is shared out-of-band.
2. Each participant creates a fresh ephemeral X25519 key pair for the session.
3. The participant signs the protocol version, room, username and ephemeral public key with Ed25519.
4. The peer checks the presented Ed25519 public-key fingerprint against the fingerprint verified out-of-band, then verifies the signature.
5. Both parties derive the same X25519 shared secret. HKDF-SHA256 derives 64 bytes using a hash of the canonical transcript (both usernames, identity keys, ephemeral keys, protocol and room).
6. The 64 bytes are split into two directional AES-256-GCM keys based on sorted usernames.
7. Each message uses a 96-bit nonce (`4 zero bytes || 64-bit message counter`) and authenticates room, sender, recipient and counter as AES-GCM associated data.
8. The receiver accepts only the next expected integer counter, rejecting replay and out-of-order records.

The Python and browser implementations use the same transcript, KDF info, directional key split and nonce layout. The Python tests validate the Python implementation; the browser test page validates browser primitives separately.

## Threat model

**In scope:** an untrusted relay; passive observation of relayed frames; modification, replay, reordering or sender/recipient metadata manipulation; and a peer attempting to substitute an identity key.

**Security assumptions:** users compare fingerprints through a trusted channel; endpoints and their operating systems are not compromised; cryptographic primitives in the installed libraries/browser are correctly implemented; each session uses fresh ephemeral X25519 keys.

**Out of scope:** compromised endpoints, malicious browser extensions, keyloggers, traffic analysis, denial of service, traffic correlation, secure backups, multi-device/group messaging, offline queues, forward secrecy after long-term identity compromise beyond the current ephemeral session, post-compromise security, deniability, and a formal protocol proof.

## Known limitations

- No independent security audit; not production-ready.
- Browser identity private keys are stored in local storage for the demo, not a hardened key vault.
- Fingerprints must be verified out-of-band. A fingerprint received only through the relay is not trustworthy.
- The local relay listens on loopback (`127.0.0.1`) and uses `ws://`. Remote use requires a properly configured `wss://` endpoint, authentication, rate limiting and operational hardening.
- Relay metadata (IP address, room name, timing and message size) is visible to the relay.
- No Double Ratchet, asynchronous prekeys, multi-device support, group chat, message persistence or account recovery.
- A new handshake is required after reconnect. The receiver uses ordered delivery and in-memory counters.

## Suggested academic evaluation

Record and report:
- Valid-message delivery success rate.
- Ciphertext-tampering rejection rate.
- Replay rejection rate.
- Wrong-fingerprint handshake rejection rate.
- Median and p95 handshake / encryption / decryption time.
- Throughput under a stated payload size and message count.
- Evidence that the relay frame contains ciphertext but not plaintext.

Always state the test machine, software versions, payload size, sample count and measurement method. Do not invent performance numbers.

## Suggested report structure

1. Abstract and problem statement
2. Background and related work (authenticated key exchange, X25519, Ed25519, HKDF, AEAD, Signal Protocol)
3. Threat model and assumptions
4. Proposed architecture and protocol
5. Implementation details
6. Attack simulations and security results
7. Performance evaluation
8. Limitations, ethical considerations and conclusion

See `docs/SecureChat_Project_Report.docx` for an editable report draft and `docs/ARCHITECTURE.md` for the system diagram.
