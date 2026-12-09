"""Cryptographic API key generation and constant-time verification."""

import hashlib
import hmac
import secrets


KEY_PREFIX = "causal_proj_"


def generate_project_api_key() -> tuple[str, str, str]:
    """Return (plaintext_key, visible_prefix, sha256_hex_hash)."""
    token = secrets.token_urlsafe(24)
    plaintext = f"{KEY_PREFIX}{token}"
    visible_prefix = plaintext[:18]
    digest = hash_api_key(plaintext)
    return plaintext, visible_prefix, digest


def hash_api_key(plaintext_key: str) -> str:
    """Compute SHA-256 hex digest of an ingestion key."""
    return hashlib.sha256(plaintext_key.encode("utf-8")).hexdigest()


def verify_api_key(plaintext_key: str, expected_hash: str) -> bool:
    """Constant-time verification against stored SHA-256 digest."""
    actual = hash_api_key(plaintext_key)
    return hmac.compare_digest(actual, expected_hash)
