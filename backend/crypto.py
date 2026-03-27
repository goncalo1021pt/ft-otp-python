"""
Cryptographic functions for secure key storage.

This module implements password-based encryption using:
- PBKDF2 (Password-Based Key Derivation Function 2): Derives a strong encryption key from a password
- AES-256-GCM (Advanced Encryption Standard in Galois/Counter Mode): Encrypts data securely
"""

import os
import secrets
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


# Constants for encryption
SALT_SIZE = 16  # 16 bytes of random salt
NONCE_SIZE = 12  # 12 bytes of random nonce for GCM
KEY_SIZE = 32  # 32 bytes = 256 bits for AES-256
PBKDF2_ITERATIONS = 100000  # Number of iterations for PBKDF2


def derive_key_from_password(password: str, salt: bytes) -> bytes:
    """
    Derive a 256-bit encryption key from a password using PBKDF2.
    
    Args:
        password: User's password string
        salt: Random bytes to make the derivation unique
        
    Returns:
        32 bytes (256 bits) of derived key material
        
    Why PBKDF2?
    - Makes brute-force attacks computationally expensive
    - Uses 100,000 iterations by default (industry standard)
    - Produces deterministic output (same password + salt = same key)
    """
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_SIZE,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    return kdf.derive(password.encode())


def encrypt_key(plaintext: bytes, password: str) -> bytes:
    """
    Encrypt a secret key with AES-256-GCM.
    
    Args:
        plaintext: The secret key bytes to encrypt
        password: User's password for encryption
        
    Returns:
        Encrypted data in format: [salt (16 bytes)][nonce (12 bytes)][ciphertext + tag]
        
    Why GCM (Galois/Counter Mode)?
    - Provides both confidentiality (encryption) and authenticity (authentication)
    - Detects if the encrypted data was tampered with
    - Widely used in modern security applications
    """
    # Generate random salt for this encryption
    salt = secrets.token_bytes(SALT_SIZE)
    
    # Derive encryption key from password
    key = derive_key_from_password(password, salt)
    
    # Create AES cipher
    cipher = AESGCM(key)
    
    # Generate random nonce (number used once)
    nonce = secrets.token_bytes(NONCE_SIZE)
    
    # Encrypt the plaintext (ciphertext includes authentication tag)
    ciphertext = cipher.encrypt(nonce, plaintext, None)
    
    # Return salt + nonce + ciphertext
    # This allows decryption later (salt and nonce must be transmitted)
    return salt + nonce + ciphertext


def decrypt_key(encrypted: bytes, password: str) -> bytes:
    """
    Decrypt an AES-256-GCM encrypted secret key.
    
    Args:
        encrypted: Encrypted data (salt + nonce + ciphertext)
        password: User's password for decryption
        
    Returns:
        Original plaintext secret key bytes
        
    Raises:
        ValueError: If decryption fails (wrong password or tampered data)
    """
    if len(encrypted) < SALT_SIZE + NONCE_SIZE:
        raise ValueError("Encrypted data too short")
    
    # Extract salt, nonce, and ciphertext
    salt = encrypted[:SALT_SIZE]
    nonce = encrypted[SALT_SIZE:SALT_SIZE + NONCE_SIZE]
    ciphertext = encrypted[SALT_SIZE + NONCE_SIZE:]
    
    # Derive the key using the same password and salt
    key = derive_key_from_password(password, salt)
    
    # Create cipher and decrypt
    cipher = AESGCM(key)
    try:
        plaintext = cipher.decrypt(nonce, ciphertext, None)
        return plaintext
    except Exception as e:
        raise ValueError("Decryption failed (wrong password or invalid file)")
