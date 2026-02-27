"""
utils.py — Entropy analysis and XOR encryption/decryption helpers.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import math
import hashlib
import base64
from collections import Counter

import numpy as np

from constants import ACCENT_YLW, ACCENT_GRN


# ── Entropy helpers ────────────────────────────────────────────────────────────

def charset_size(pwd: str) -> int:
    """Estimate effective charset size from character categories used."""
    size = 0
    if any(c.islower()  for c in pwd): size += 26
    if any(c.isupper()  for c in pwd): size += 26
    if any(c.isdigit()  for c in pwd): size += 10
    if any(not c.isalnum() for c in pwd): size += 33
    return max(size, 1)


def password_entropy(pwd: str):
    """Return (entropy_bits, effective_charset_size)."""
    cs   = charset_size(pwd)
    bits = len(pwd) * math.log2(cs)
    return bits, cs


def shannon_entropy(pwd: str) -> float:
    """Per-character Shannon entropy in bits."""
    counts = Counter(pwd)
    total  = len(pwd)
    return -sum((c / total) * math.log2(c / total) for c in counts.values())


def strength_label(bits: float):
    """Return (label_str, hex_color) for the given entropy value."""
    if bits < 28:  return "Very Weak",   "#FF4444"
    if bits < 36:  return "Weak",        "#FF7744"
    if bits < 60:  return "Moderate",    ACCENT_YLW
    if bits < 128: return "Strong",      ACCENT_GRN
    return "Very Strong", "#00E5FF"


def entropy_bar(bits: float, max_bits: int = 128) -> str:
    """Return a 30-character progress bar string for the given entropy."""
    filled = min(int(bits / max_bits * 30), 30)
    return "█" * filled + "░" * (30 - filled)


# ── XOR Encryption helpers ─────────────────────────────────────────────────────

def derive_key(password: str, length: int) -> bytes:
    """Derive a repeating key from password via SHA-256."""
    digest = hashlib.sha256(password.encode()).digest()
    return (digest * (length // 32 + 1))[:length]


def xor_encrypt(data: bytes, key: bytes) -> bytes:
    return bytes(b ^ k for b, k in zip(data, key))


def xor_decrypt(data: bytes, key: bytes) -> bytes:
    """XOR is its own inverse."""
    return xor_encrypt(data, key)


def encrypt_latent(z: np.ndarray, password: str):
    """Encrypt a latent numpy vector; return (ciphertext_bytes, base64_str)."""
    raw = z.astype(np.float32).tobytes()
    key = derive_key(password, len(raw))
    enc = xor_encrypt(raw, key)
    b64 = base64.b64encode(enc).decode()
    return enc, b64


def decrypt_latent(enc: bytes, password: str, latent_dim: int) -> np.ndarray:
    """Decrypt ciphertext bytes back to a latent numpy vector."""
    raw = xor_decrypt(enc, derive_key(password, len(enc)))
    return np.frombuffer(raw, dtype=np.float32).copy()
