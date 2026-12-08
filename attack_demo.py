"""Local attack demonstrations against the SecureChat record layer."""
from securechat.crypto import Identity, SecureSession

ROOM = "attack-lab"

def paired_sessions():
    alice, bob = Identity.load_or_create("lab_alice"), Identity.load_or_create("lab_bob")
    a, b = SecureSession(alice, ROOM, bob.fingerprint), SecureSession(bob, ROOM, alice.fingerprint)
    hello_a, hello_b = a.make_hello(), b.make_hello()
    a.accept_hello(hello_b)
    b.accept_hello(hello_a)
    return a, b

def main():
    alice, bob = paired_sessions()
    print("1) Normal message")
    record = alice.encrypt("Meet at 10 AM")
    print("   Bob decrypts:", bob.decrypt(record))

    alice, bob = paired_sessions()
    print("2) Tampering attack")
    altered = alice.encrypt("Transfer $10")
    altered["ciphertext"] = ("00" if altered["ciphertext"][:2] != "00" else "ff") + altered["ciphertext"][2:]
    try:
        bob.decrypt(altered)
        print("   FAILED: tampered ciphertext accepted")
    except Exception as exc:
        print("   BLOCKED:", type(exc).__name__)

    alice, bob = paired_sessions()
    print("3) Replay attack")
    replay_target = alice.encrypt("One-time instruction")
    print("   First delivery:", bob.decrypt(replay_target))
    try:
        bob.decrypt(replay_target)
        print("   FAILED: replay accepted")
    except Exception as exc:
        print("   BLOCKED:", exc)

    print("4) Wrong peer fingerprint / impersonation")
    impostor = Identity.load_or_create("lab_impostor")
    victim = SecureSession(Identity.load_or_create("lab_victim"), ROOM, Identity.load_or_create("lab_bob").fingerprint)
    fake = SecureSession(impostor, ROOM, "00" * 32)
    try:
        victim.accept_hello(fake.make_hello())
        print("   FAILED: impersonation accepted")
    except Exception as exc:
        print("   BLOCKED:", type(exc).__name__)

if __name__ == "__main__":
    main()
