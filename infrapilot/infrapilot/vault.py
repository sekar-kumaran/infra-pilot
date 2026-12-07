"""Authenticated symmetric encryption for InfraPilot v4.0 Secrets Vault (zero external crypto deps)."""
import os
import hmac
import base64
import hashlib
import secrets

MASTER_KEY = os.environ.get("INFRAPILOT_VAULT_KEY", "infrapilot-vault-master-key-change-in-prod-2026")


def _derive_keys(salt: bytes):
    material = hashlib.pbkdf2_hmac("sha256", MASTER_KEY.encode("utf-8"), salt, 100_000, dklen=64)
    return material[:32], material[32:]


def _keystream(enc_key: bytes, nonce: bytes, length: int) -> bytes:
    out = bytearray()
    counter = 0
    while len(out) < length:
        block = hashlib.sha256(enc_key + nonce + counter.to_bytes(4, "big")).digest()
        out.extend(block)
        counter += 1
    return bytes(out[:length])


def encrypt_secret(plaintext: str) -> str:
    salt = secrets.token_bytes(16)
    nonce = secrets.token_bytes(16)
    enc_key, mac_key = _derive_keys(salt)
    pt = plaintext.encode("utf-8")
    ks = _keystream(enc_key, nonce, len(pt))
    ct = bytes(a ^ b for a, b in zip(pt, ks))
    tag = hmac.new(mac_key, salt + nonce + ct, hashlib.sha256).digest()
    return "enc_v1$" + base64.urlsafe_b64encode(salt + nonce + tag + ct).decode("ascii")


def decrypt_secret(token: str) -> str:
    if not token.startswith("enc_v1$"):
        return token
    raw = base64.urlsafe_b64decode(token[len("enc_v1$"):].encode("ascii"))
    salt, nonce, tag, ct = raw[:16], raw[16:32], raw[32:64], raw[64:]
    enc_key, mac_key = _derive_keys(salt)
    expected = hmac.new(mac_key, salt + nonce + ct, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, expected):
        raise ValueError("Vault integrity check failed (invalid MAC).")
    ks = _keystream(enc_key, nonce, len(ct))
    return bytes(a ^ b for a, b in zip(ct, ks)).decode("utf-8")


def mask_secret(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 4:
        return "••••"
    return "••••••••" + value[-3:]
