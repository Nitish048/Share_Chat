# Security notes and responsible use

SecureChat is intentionally limited to local educational demonstrations.

- Do not deploy the relay to the public internet as-is.
- Do not use the application to exchange real confidential information.
- Verify peer fingerprints through an independent trusted channel.
- Treat browser local storage as exposed to anyone who can access the browser profile or execute script in the same origin.
- The relay can observe metadata and can deny service even though it cannot decrypt message contents.
- The protocol has not been independently audited or formally verified.
- Do not claim that the project is equivalent to Signal or another production secure messenger.

For production messaging, use a mature, independently reviewed protocol implementation rather than designing a new cryptographic protocol for deployment.
