"""
Key management for storing and organizing multiple TOTP keys.

This module handles:
- Storing encrypted keys in individual files
- Tracking key metadata (name, issuer, created date)
- Loading and listing keys
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional


KEYS_DIR = Path('../data/keys')


def ensure_keys_directory():
    """Create keys directory if it doesn't exist."""
    KEYS_DIR.mkdir(exist_ok=True)


def get_key_metadata_file(key_name: str) -> Path:
    """Get path to metadata JSON for a key."""
    return KEYS_DIR / f"{key_name}.json"


def get_key_file(key_name: str) -> Path:
    """Get path to encrypted key file."""
    return KEYS_DIR / f"{key_name}.key"


def save_key(key_name: str, encrypted_key: bytes, issuer: str = "", label: str = "") -> None:
    """
    Save an encrypted key with metadata.
    
    Args:
        key_name: Unique identifier for the key (e.g., 'gmail', 'github')
        encrypted_key: The encrypted key bytes
        issuer: Issuer name (e.g., 'Google', 'GitHub')
        label: User label (e.g., 'Work Account')
    """
    ensure_keys_directory()
    
    # Check if key already exists
    if get_key_file(key_name).exists():
        raise ValueError(f"Key '{key_name}' already exists")
    
    # Save encrypted key
    with open(get_key_file(key_name), 'wb') as f:
        f.write(encrypted_key)
    os.chmod(get_key_file(key_name), 0o600)  # Restrict to owner only
    
    # Save metadata
    metadata = {
        'name': key_name,
        'issuer': issuer,
        'label': label,
        'created': datetime.now().isoformat(),
        'updated': datetime.now().isoformat()
    }
    
    with open(get_key_metadata_file(key_name), 'w') as f:
        json.dump(metadata, f, indent=2)


def load_key(key_name: str) -> bytes:
    """Load encrypted key from file."""
    key_file = get_key_file(key_name)
    
    if not key_file.exists():
        raise FileNotFoundError(f"Key file not found: {key_name}")
    
    with open(key_file, 'rb') as f:
        return f.read()


def get_key_metadata(key_name: str) -> Optional[Dict[str, Any]]:
    """Get metadata for a key."""
    metadata_file = get_key_metadata_file(key_name)
    
    if not metadata_file.exists():
        return None
    
    with open(metadata_file, 'r') as f:
        return json.load(f)


def list_keys() -> List[Dict[str, Any]]:
    """
    List all available keys with their metadata.
    
    Returns:
        List of dicts with key info: name, issuer, label, created
    """
    ensure_keys_directory()
    
    keys = []
    for key_file in KEYS_DIR.glob('*.key'):
        key_name = key_file.stem  # filename without .key extension
        metadata = get_key_metadata(key_name)
        
        if metadata:
            keys.append(metadata)
    
    # Sort by created date (newest first)
    keys.sort(key=lambda x: x.get('created', ''), reverse=True)
    return keys


def delete_key(key_name: str) -> None:
    """Delete a key and its metadata."""
    key_file = get_key_file(key_name)
    metadata_file = get_key_metadata_file(key_name)
    
    if key_file.exists():
        os.remove(key_file)
    
    if metadata_file.exists():
        os.remove(metadata_file)


def rename_key(old_name: str, new_name: str) -> None:
    """Rename a key."""
    old_key = get_key_file(old_name)
    new_key = get_key_file(new_name)
    
    old_metadata = get_key_metadata_file(old_name)
    new_metadata = get_key_metadata_file(new_name)
    
    if new_key.exists():
        raise ValueError(f"Key '{new_name}' already exists")
    
    # Rename files
    if old_key.exists():
        old_key.rename(new_key)
    
    if old_metadata.exists():
        metadata = get_key_metadata(old_name)
        if metadata:
            metadata['name'] = new_name
            metadata['updated'] = datetime.now().isoformat()
            with open(new_metadata, 'w') as f:
                json.dump(metadata, f, indent=2)
        old_metadata.unlink()


def key_exists(key_name: str) -> bool:
    """Check if a key exists."""
    return get_key_file(key_name).exists()
