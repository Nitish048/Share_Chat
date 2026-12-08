# Preparation-time QA results

The following checks were run against this package during preparation:

- Python unit tests: **12 passed, 0 failed**.
- Python attack demo: normal message succeeded; ciphertext tampering rejected; replay rejected; wrong peer fingerprint rejected.
- Python syntax compilation: passed for the core modules and scripts.
- JavaScript syntax checks: passed for `web/app.js` and `web/attack-lab.js` using Node.js.
- WebSocket relay integration smoke test: passed (two clients joined, authenticated handshake completed, encrypted message was relayed and decrypted).
- Local web UI HTTP smoke test: passed (home page served on port 8000).
- Benchmark script: completed a 100-message / 128-byte sample run; output was not included as a claimed result because performance must be measured on the student's own machine.

These are implementation smoke tests, not a penetration test, formal verification or independent cryptographic audit. Repeat the tests after extracting the ZIP on the target laptop.
