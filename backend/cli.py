"""
Command-line interface for ft_otp.

Handles argument parsing and CLI modes:
- Generate mode (-g): Store an encrypted key
- OTP mode (-k): Generate TOTP from encrypted key
- Web mode (--web): Start web interface
"""

import argparse
import sys
import os
import getpass
from typing import Tuple, Optional
from crypto import encrypt_key, decrypt_key
from totp import generate_totp, generate_totp_with_remaining_time
from qr_generator import generate_qr_with_logo, generate_qr_base64
import binascii


KEY_FILE = "ft_otp.key"
MIN_PASSWORD_LENGTH = 6
MIN_HEX_KEY_LENGTH = 64


def parse_arguments() -> Tuple[Optional[str], Optional[str], bool, bool]:
    """
    Parse command-line arguments.
    
    Returns:
        Tuple of (generate_hex_file, key_file, qr_flag, web_flag)
    """
    parser = argparse.ArgumentParser(
        description="ft_otp - Time-based One-Time Password Generator",
        prog="ft_otp"
    )
    
    parser.add_argument(
        "-g", "--generate",
        metavar="FILE",
        help="Generate and store encrypted key from hex file"
    )
    parser.add_argument(
        "-k", "--key",
        metavar="FILE",
        help="Generate OTP from encrypted key file"
    )
    parser.add_argument(
        "-qr",
        action="store_true",
        help="Generate QR code when using -g"
    )
    parser.add_argument(
        "--web",
        action="store_true",
        help="Start web interface"
    )
    
    args = parser.parse_args()
    
    # Validation: exactly one mode must be specified
    modes_specified = sum([
        args.generate is not None,
        args.key is not None,
        args.web
    ])
    
    if modes_specified != 1:
        parser.error("Use exactly one of: -g, -k, or --web")
    
    return args.generate, args.key, args.qr, args.web


def validate_hex_key(hex_file: str) -> bytes:
    """
    Read and validate a hex key from file.
    
    Args:
        hex_file: Path to file containing hex-encoded key
        
    Returns:
        Decoded key bytes
        
    Raises:
        ValueError: If key is invalid
    """
    if not os.path.exists(hex_file):
        raise ValueError(f"File not found: {hex_file}")
    
    with open(hex_file, 'r') as f:
        hex_content = f.read().strip()
    
    if len(hex_content) < MIN_HEX_KEY_LENGTH:
        raise ValueError(f"Key must be at least {MIN_HEX_KEY_LENGTH} hexadecimal characters")
    
    try:
        key_bytes = binascii.unhexlify(hex_content)
        return key_bytes
    except (ValueError, binascii.Error):
        raise ValueError("Key must contain only hexadecimal characters (0-9, a-f, A-F)")


def prompt_password(prompt: str) -> str:
    """
    Prompt user for password (hidden input).
    
    Args:
        prompt: Message to display
        
    Returns:
        User's password
    """
    return getpass.getpass(prompt)


def handle_generate_mode(hex_file: str, qr_flag: bool, logo_path: Optional[str] = None) -> None:
    """
    Handle key generation mode (-g).
    
    Reads hex key from file, prompts for password, encrypts and stores.
    """
    try:
        key_bytes = validate_hex_key(hex_file)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Prompt for password
    password = prompt_password("Enter encryption password: ")
    
    if len(password) < MIN_PASSWORD_LENGTH:
        print(f"Error: Password must be at least {MIN_PASSWORD_LENGTH} characters", file=sys.stderr)
        sys.exit(1)
    
    # Confirm password
    password_confirm = prompt_password("Confirm password: ")
    
    if password != password_confirm:
        print("Error: Passwords do not match", file=sys.stderr)
        sys.exit(1)
    
    # Encrypt and store key
    try:
        encrypted = encrypt_key(key_bytes, password)
        with open(KEY_FILE, 'wb') as f:
            f.write(encrypted)
        os.chmod(KEY_FILE, 0o600)  # Restrict to owner only
        print(f"Key successfully saved to {KEY_FILE}")
    except Exception as e:
        print(f"Error: Failed to save key: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Generate QR code if requested
    if qr_flag:
        try:
            # For TOTP provisioning URI (standard format for authenticator apps)
            # Format: otpauth://totp/label?secret=base64secret&issuer=issuer
            # This is a simplified version - in production include label and issuer
            import base64
            secret_b32 = base64.b32encode(key_bytes).decode()
            provisioning_uri = f"otpauth://totp/ft_otp?secret={secret_b32}&issuer=ft_otp"
            
            generate_qr_with_logo(
                provisioning_uri,
                "qrcode.png",
                logo_path=logo_path
            )
        except Exception as e:
            print(f"Warning: Failed to generate QR code: {e}", file=sys.stderr)


def handle_otp_mode(key_file: str) -> None:
    """
    Handle OTP generation mode (-k).
    
    Reads encrypted key, prompts for password, generates and displays TOTP.
    """
    if key_file != KEY_FILE:
        print(f"Error: Key file must be named {KEY_FILE}", file=sys.stderr)
        sys.exit(1)
    
    if not os.path.exists(KEY_FILE):
        print(f"Error: Key file not found: {KEY_FILE}", file=sys.stderr)
        sys.exit(1)
    
    # Read encrypted key
    with open(KEY_FILE, 'rb') as f:
        encrypted_key = f.read()
    
    # Prompt for password
    password = prompt_password("Enter password: ")
    
    # Decrypt key
    try:
        secret = decrypt_key(encrypted_key, password)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Generate and display OTP
    try:
        otp, remaining = generate_totp_with_remaining_time(secret)
        print(otp)
    except Exception as e:
        print(f"Error: Failed to generate OTP: {e}", file=sys.stderr)
        sys.exit(1)
