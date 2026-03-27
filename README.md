# ft_otp - Time-based One-Time Password Generator (Python Edition)

A clean, educational Python implementation of TOTP (Time-based One-Time Password) with secure encryption, QR code generation, and web interface.

## Features

- 🔐 **Secure Encryption**: Password-based AES-256-GCM with PBKDF2 key derivation
- 🔑 **TOTP Algorithm**: RFC 6238 compliant time-based one-time passwords
- 📱 **QR Code Generation**: Create QR codes for authenticator apps
- 🌐 **Web Interface**: Beautiful, responsive Flask UI
- 📚 **Educational**: Well-commented code explaining cryptographic concepts

## Project Structure

```
ft_otp_python/
├── backend/                 # Python source code
│   ├── main.py              # Entry point
│   ├── web.py               # Flask web server
│   ├── cli.py               # Command-line interface
│   ├── crypto.py            # Encryption/Decryption (PBKDF2 + AES-256-GCM)
│   ├── totp.py              # TOTP algorithm (RFC 6238)
│   ├── key_manager.py       # Multi-key storage & management
│   ├── qr_generator.py      # QR code generation
│   └── test_otp.py          # Unit tests
├── config/
│   └── requirements.txt     # Python dependencies
├── data/
│   └── keys/                # Encrypted keys storage (git-ignored)
├── frontend/                # Web interface
│   ├── templates/
│   │   └── index.html       # Web UI
│   └── static/
│       ├── script.js        # Web UI interactions
│       └── style.css        # Web UI styling
├── docs/
│   └── QUICKSTART.md        # Setup guide
├── .env                     # Configuration (git-ignored)
├── .env.example             # Configuration template
├── .gitignore               # Git ignore rules
├── Makefile                 # Build & run commands
└── README.md                # This file
```

## Quick Start (2 minutes)

### Prerequisites
- Python 3.8+
- `make` (or use `bash` commands directly)

### Setup

```bash
# Clone and navigate to project
git clone <repo-url>
cd ft_otp_python

# One-command setup: creates venv + installs dependencies
make setup

# Activate virtual environment
source venv/bin/activate  # Linux/macOS
# or on Windows:
venv\Scripts\activate
```

### Available Commands

```bash
make web         # Start web server (http://localhost:5000)
make dev         # Start with debug mode
make test        # Run tests
make clean       # Remove venv and cache
make help        # Show all commands
```

## Usage

### CLI Mode

#### 1. Generate and Store an Encrypted Key

```bash
python3 main.py -g <hex_key_file>
```

Example:
```bash
# Create a hex key file
echo "a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2" > key.hex

# Generate encrypted key
python3 main.py -g key.hex
```

This will:
1. Prompt you for an encryption password (min 6 characters)
2. Ask for password confirmation
3. Store encrypted key in `ft_otp.key`
4. Set file permissions to 600 (owner-only)

#### 2. Generate TOTP Code

```bash
python3 main.py -k ft_otp.key
```

This will:
1. Prompt for the decryption password
2. Display a 6-digit OTP code

#### 3. Generate QR Code

```bash
python3 main.py -g key.hex -qr
```

This generates:
- `ft_otp.key` - Encrypted key
- `qrcode.png` - QR code image for authenticator apps

#### 4. Start Web Interface

**Using Makefile** (recommended):
```bash
make web
```

**Or directly**:
```bash
cd backend
../venv/bin/python3 main.py --web
```

Then open `http://localhost:5000` in your browser.

### Multi-Key Management (Web Interface)

The new web interface supports storing multiple TOTP keys:

1. **Add Key**: Upload a hex key, set name/issuer/label
2. **View Keys**: Click on stored keys to generate OTPs
3. **Delete Keys**: Remove keys from storage
4. **Manage Password**: Enter password to generate OTP on-demand

## Cryptography Concepts

### PBKDF2 (Password-Based Key Derivation Function 2)

**What**: Converts a user password into a strong encryption key.

**Why**: 
- Prevents brute-force attacks by using 100,000 iterations
- Makes it slow for attackers, fast for legitimate users (once)
- Industry standard for password-based encryption

**In Code**:
```python
kdf = PBKDF2(
    algorithm=hashes.SHA256(),
    length=32,                    # 256-bit key
    salt=salt,                    # Random per encryption
    iterations=100000,            # Computational cost
    backend=default_backend()
)
key = kdf.derive(password.encode())
```

### AES-256-GCM (Advanced Encryption Standard - Galois/Counter Mode)

**What**: Encrypts data using AES with 256-bit keys.

**Why**:
- AES-256 is unbreakable with known algorithms
- GCM mode provides authentication (detects tampering)
- Industry standard for secure data encryption

**In Code**:
```python
cipher = AESGCM(key)
ciphertext = cipher.encrypt(nonce, plaintext, None)
# Decryption fails if data was modified
plaintext = cipher.decrypt(nonce, ciphertext, None)
```

### TOTP Algorithm (RFC 6238)

**Steps**:
1. Get current Unix time → divide by 30s → get counter
2. HMAC-SHA1(secret, counter) → 20-byte hash
3. Dynamic truncation → extract 31-bit number
4. Modulo 1,000,000 → 6-digit code

**Why**:
- Time-based: Valid for 30 seconds
- HMAC-SHA1: Secret is required to generate codes
- Can only generate present/past 1-2 codes
- Used by Google Authenticator, Authy, etc.

**In Code** (see totp.py):
```python
counter = int(time.time()) // 30
hmac_obj = hmac.new(secret, struct.pack('>Q', counter), hashlib.sha1)
# Dynamic truncation...
code = code % 1000000
```

## Learning Concepts

This project covers:

✅ **Cryptography**:
- Key derivation (PBKDF2)
- Symmetric encryption (AES-256-GCM)
- HMAC-SHA1
- Random number generation

✅ **Algorithms**:
- RFC 6238 TOTP specification
- Dynamic truncation
- Time-based computation

✅ **Python**:
- Command-line argument parsing
- File I/O and binary data
- Password input (getpass module)
- Exception handling
- Type hints

✅ **Web Development**:
- Flask basics
- REST API design
- JavaScript fetch API
- File uploads
- Real-time updates

✅ **Security Best Practices**:
- Minimal dependencies
- No plaintext password storage
- Secure file permissions
- Input validation

## Code Examples

### Using the Crypto Module

```python
from backend.crypto import encrypt_key, decrypt_key

# Encrypt a secret
secret = b"my-secret-key"
password = "secure-password"
encrypted = encrypt_key(secret, password)

# Decrypt later
secret = decrypt_key(encrypted, password)
```

### Using the TOTP Module

```python
from backend.totp import generate_totp, generate_totp_with_remaining_time
import binascii

# Generate code
secret = binascii.unhexlify("a1b2c3d4...")
otp = generate_totp(secret)  # "123456"

# With expiration
otp, remaining = generate_totp_with_remaining_time(secret)
print(f"Code: {otp}, expires in: {remaining}s")
```

### Using QR Generator

```python
from backend.qr_generator import generate_qr_with_logo, generate_qr_base64
import base64

# Generate QR for authenticator app
secret = b"..."
secret_b32 = base64.b32encode(secret).decode()
uri = f"otpauth://totp/user?secret={secret_b32}&issuer=MyApp"

# Save as file (with optional logo)
generate_qr_with_logo(uri, "qrcode.png", logo_path="logo.png")

# Or embed in web page
qr_data_uri = generate_qr_base64(uri)
# Use in HTML: <img src="{{ qr_data_uri }}">
```

## Web Interface Features

**Keys Tab**:
- Lists all stored authentication keys
- Click on a key card to generate OTP
- Enter password to decrypt and display current code
- Delete or rename keys
- Real-time countdown timer
- Copy OTP to clipboard

**Add Key Tab**:
- Name: Unique identifier for the key
- Issuer: Provider name (e.g., "Google", "GitHub")
- Label: User-friendly label (e.g., "Work Account")
- Hex Key: 64-character hex string (paste or generate)
- Password: Encryption password for storage
- Auto-generate: Click button to create random hex key

## Testing

The code includes type hints and docstrings for learning:

```python
def generate_totp(secret: bytes, time_step: int = 30, digits: int = 6) -> str:
    """Generate a 6-digit TOTP code based on the current time.
    
    Args:
        secret: The shared secret key (bytes)
        time_step: Time period in seconds (default: 30)
        digits: Number of digits in output (default: 6)
        
    Returns:
        A 6-digit OTP code as a string (e.g., "123456")
    """
```

## Common Issues

### "ModuleNotFoundError"
```bash
make setup
make clean  # Then setup again
```

### "venv not found"
```bash
make venv      # Create just the venv
make install   # Install dependencies
```

### "Permission denied" on Linux/macOS
```bash
chmod +x venv/bin/python3
```

### Web server not starting
```bash
# Check if port 5000 is in use
lsof -i :5000

# Kill the process if needed
kill -9 <PID>

# Then try again
make web
```

### Keys directory not found
The `data/keys/` directory is created automatically. If missing:
```bash
mkdir -p data/keys
```

## Security Notes

✅ **This implementation is secure for educational purposes**

- Uses industry-standard algorithms
- Passwords never logged or printed
- File permissions restricted (0600)
- No plaintext secrets in memory longer than needed
- Cryptographic random number generation

⚠️ **For production use**:
- Consider hardware security modules
- Implement rate limiting
- Add audit logging
- Regular security updates (dependencies)
- Professional security review

## References

- [RFC 6238 - TOTP Specification](https://tools.ietf.org/html/rfc6238)
- [PBKDF2 - Key Derivation Function](https://en.wikipedia.org/wiki/PBKDF2)
- [AES-GCM Encryption](https://en.wikipedia.org/wiki/Galois/Counter_Mode)
- [Cryptography Library](https://cryptography.io/)
- [Flask Documentation](https://flask.palletsprojects.com/)

## Documentation

- **[QUICKSTART.md](docs/QUICKSTART.md)** - Detailed setup guide for all platforms
- **[Makefile](Makefile)** - All available commands
- **[.env.example](.env.example)** - Configuration template

## License

This project is for educational purposes. Adapt freely for learning!

---

Python implementation of ft_otp - Teaching TOTP, encryption, and Python fundamentals.
