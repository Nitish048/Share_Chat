SECURECHAT MANUAL READABLE-TEXT INTERCEPTION + LATER SECURITY TEST

This version restores the original SecureChat interface and its Security Lab link.
It removes JSON/hex editing from the manual interception workflow.

DEMO:
1. Run relay_server.py and web_ui_server.py as before.
2. Open http://127.0.0.1:8000/web/index.html in Alice and Bob's separate Chrome profiles.
3. Both join the same room, exchange fingerprints, and connect securely.
4. Alice types an ordinary readable message and clicks Send.
5. The outgoing message is paused locally. Click "Intercept outgoing message".
6. Edit the readable text in the interception box and click "Forward modified message".
7. Bob receives and displays the modified text. No integrity alert is generated yet.
8. On Bob's side click "Run security test".
9. The receiver checks the sender's Ed25519-signed SHA-256 content proof. Because the delivered text differs from the signed original, the test detects the mismatch.
10. Bob sends a signed post-delivery alert to Alice; Alice verifies the alert signature and displays the alert.

TECHNICAL NOTE:
The message body remains AES-GCM encrypted in transit. The manual interception point is a controlled local demonstration in Alice's client before encryption. The sender signs the original text hash, while the demonstration editor changes the text that is encrypted and delivered. This simulates an intermediary changing message content while retaining the original integrity proof, without exposing JSON or hexadecimal editing to the user. It is an educational simulation, not a real network MITM exploit or a formal security audit.


Update: Security Lab now includes tests 07–09 for sender-signed integrity proof, readable-message tampering detection, and signed security alerts. Incoming receiver-side messages are highlighted red immediately while integrity verification is pending; after the test, valid messages turn green and tampered messages remain red with a warning.


SECURITY LAB UPDATE — 11 TESTS
Tests 10 and 11 are deliberate negative-control tests and are expected to show FAILED:
10. Block tampered message before display — currently fails because the demo displays incoming text in red/pending until Bob manually runs the integrity test.
11. Automatic alert on message receipt — currently fails because Alice is alerted only after Bob manually runs the security test.
These failures honestly identify current limitations; they are not successful security protections. Tests 1–9 remain positive cryptographic demonstrations.
