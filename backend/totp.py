"""
TOTP (Time-based One-Time Password) implementation.

This module implements RFC 6238: Time-Based One-Time Password Algorithm
Used by authenticator apps like Google Authenticator, Authy, etc.
"""

import hmac
import hashlib
import struct
import time
from typing import Tuple


def generate_totp(secret: bytes, time_step: int = 30, digits: int = 6) -> str:
    """
    Generate a 6-digit TOTP code based on the current time.
    
    RFC 6238 Algorithm Steps:
    1. Get current Unix timestamp
    2. Divide by time step (30 seconds) to get counter
    3. HMAC-SHA1(secret, counter)
    4. Truncate hash to 6 digits
    
    Args:
        secret: The shared secret key (bytes)
        time_step: Time period in seconds (default: 30)
        digits: Number of digits in output (default: 6)
        
    Returns:
        A 6-digit OTP code as a string (e.g., "123456")
    """
    
    # Step 1: Get current time counter
    # Unix timestamp / time_step = number of 30-second intervals since epoch
    counter = int(time.time()) // time_step
    
    # Step 2: Convert counter to bytes (big-endian 64-bit integer)
    counter_bytes = struct.pack('>Q', counter)
    
    # Step 3: Generate HMAC-SHA1(secret, counter)
    # HMAC: Keyed-Hash Message Authentication Code
    # Used here to ensure the code depends on both secret AND time
    hmac_obj = hmac.new(secret, counter_bytes, hashlib.sha1)
    hash_result = hmac_obj.digest()  # 20 bytes
    
    # Step 4: Dynamic Truncation
    # Take last 4 bits of hash to get offset (0-15)
    offset = hash_result[-1] & 0x0F
    
    # Extract 4 bytes starting at offset
    truncated = hash_result[offset:offset + 4]
    
    # Convert to 32-bit unsigned integer (big-endian)
    code = struct.unpack('>I', truncated)[0]
    
    # Clear the sign bit (make it positive)
    code &= 0x7FFFFFFF
    
    # Get last 6 digits (modulo 1,000,000)
    code = code % (10 ** digits)
    
    # Format as 6-digit string with leading zeros
    return str(code).zfill(digits)


def generate_totp_with_remaining_time(secret: bytes, time_step: int = 30) -> Tuple[str, int]:
    """
    Generate TOTP code and return seconds remaining in current time window.
    
    Useful for displaying expiration countdown in web interfaces.
    
    Args:
        secret: The shared secret key (bytes)
        time_step: Time period in seconds (default: 30)
        
    Returns:
        Tuple of (otp_code, seconds_remaining)
    """
    current_time = time.time()
    counter = int(current_time) // time_step
    
    otp = generate_totp(secret, time_step)
    
    # Calculate seconds until next code
    time_remaining = time_step - (int(current_time) % time_step)
    
    return otp, time_remaining
