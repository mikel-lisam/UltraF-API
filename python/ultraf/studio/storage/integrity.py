"""Integrity checksums for stored artifacts."""
import hashlib


def checksum(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()

def verify(content: bytes, expected: str) -> bool:
    import hmac
    return hmac.compare_digest(checksum(content), expected)
