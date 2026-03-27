# ft_otp - Quick Start Guide

## Setup (5 minutes)

### Step 1: Create a Virtual Environment (venv)

**What is venv?**
- Virtual environment = isolated Python space on your computer
- Each project gets its own packages (no conflicts between projects)
- Industry standard for Python development
- Keeps your system Python clean

**Create and activate:**

**Linux/macOS:**
```bash
# Create venv folder
python3 -m venv venv

# Activate it
source venv/bin/activate

# You should see (venv) in terminal prompt
```

**Windows:**
```bash
# Create venv
python -m venv venv

# Activate it
venv\Scripts\activate
```

**Deactivate later:**
```bash
deactivate
```

### Step 2: Install Dependencies

```bash
# Make sure venv is activated first!
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables (.env)

**What is .env?**
- Configuration file that stores settings (port, debug mode, secrets)
- Never committed to git (stays private on your machine)
- Each developer can have different settings
- Industry standard for separating config from code

**Setup:**

```bash
# Copy the example file
cp .env.example .env

# Edit .env (optional)
# nano .env          # Linux/macOS
# notepad .env       # Windows
```

**.env file contains:**
```
FLASK_DEBUG=True              # Enable debug mode (auto-reload)
FLASK_PORT=5000               # Port for web interface
SECRET_KEY=dev-key-...        # Flask session security
ENV=development               # Environment type
```

**Why this is important:**
- Your dev machine: `FLASK_DEBUG=True`, development port
- Production server: `FLASK_DEBUG=False`, different `SECRET_KEY`
- No code changes needed when deploying!

### Step 4: Create a Test Hex Key

```bash
echo "a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2" > test-key.hex
```

## Usage Examples

**Always make sure venv is activated first!**

```bash
# Activate venv
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate      # Windows
```

### CLI - Generate Key
```bash
python3 main.py -g test-key.hex
# Follow prompts to set password
# Creates: ft_otp.key
```

### CLI - Generate OTP
```bash
python3 main.py -k ft_otp.key
# Enter password
# Output: 123456
```

### CLI - Generate QR Code
```bash
python3 main.py -g test-key.hex -qr
# Creates: qrcode.png for scanning with Google Authenticator
```

### Web Interface

```bash
python3 main.py --web
# Opens: http://localhost:5000 (from .env FLASK_PORT)
# Debug mode enabled (from .env FLASK_DEBUG)
# Settings auto-reload on code changes
```

**To change port/debug settings:**
- Edit `.env` file
- Restart Flask
- No code changes needed!

### Testing
```bash
# Run examples and tests
python3 test_otp.py
```

## Understanding venv and .env

### Virtual Environments (venv)

**Why use venv?**
- Your system has a Python with certain packages
- Each project has different package needs
- venv separates them so there are no conflicts
- You can use different package versions in different projects

**Visual explanation:**
```
System Python
├─ requests==2.25.0
├─ flask==1.0.0
└─ ...

Project A (venv)          Project B (venv)
├─ flask==3.0.0          ├─ flask==2.0.0
└─ requests==2.31.0      └─ django==5.0.0
```

**Common commands:**
```bash
source venv/bin/activate    # Start using project's Python
(venv) $ pip install -r requirements.txt
(venv) $ python main.py     # Uses project packages
deactivate                  # Back to system Python
```

### Environment Variables (.env)

**Why use .env?**
- Config changes without editing code
- Secrets stay private (not in git)
- Different settings per machine (dev vs production)

**Pattern:**
```
Code: app.config['DEBUG'] = os.getenv('FLASK_DEBUG')
      ↓
.env: FLASK_DEBUG=True
      ↓
Result: Debug mode is enabled
```

**Security important:** 
- Development: `.env` created locally
- Production: `.env` created on server, never in git
- See `.env.example` for what variables exist

**Check it in:**
```bash
git add .env.example  # Template with all variables
git add .gitignore    # Tells git to ignore .env
git add requirements.txt  # Reproducible packages
# But NOT .env (that's local/private)
```

## File Breakdown

| File | Purpose |
|------|---------|
| `main.py` | Entry point, routes to CLI or web |
| `cli.py` | Command-line argument parsing and handlers |
| `crypto.py` | PBKDF2 + AES-256-GCM encryption |
| `totp.py` | RFC 6238 TOTP algorithm |
| `qr_generator.py` | QR code generation with logo overlay |
| `web.py` | Flask application with REST API |
| `templates/index.html` | Web UI |
| `static/style.css` | Web UI styling |
| `static/script.js` | Web UI interactions |
| `test_otp.py` | Unit tests and examples |

## Key Concepts for Students

### 1. **Encryption (crypto.py)**
- **PBKDF2**: Makes password strong enough for AES-256
- **AES-256-GCM**: Encrypts data + detects tampering
- **Salt & Nonce**: Make each encryption unique

### 2. **TOTP (totp.py)**
```
Time → Counter → HMAC-SHA1 → Truncate → 6 digits
```

### 3. **Security**
- Never log passwords
- Use random salts/nonces
- Restrict file permissions (0600)
- Validate all input

## Common Commands

```bash
# Test specific module
python3 -c "from crypto import *; print('OK')"

# Generate random hex key
python3 -c "import secrets; print(secrets.token_hex(32))"

# Install dev dependencies
pip install pytest black flake8
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "No module named cryptography" | Make sure venv is **activated**: `source venv/bin/activate` |
| "command not found: pip" | venv not activated |
| "ModuleNotFoundError" | Run: `pip install -r requirements.txt` in activated venv |
| "Wrong password" | Check you're using the correct password |
| "Port 5000 in use" | Edit `.env`: `FLASK_PORT=5001` and restart |
| "QR code not generating" | Ensure PIL is installed: `pip install Pillow` |
| "InvalidToken error" | Flask SECRET_KEY changed. Restart Flask. |

**Deactivate venv when done:**
```bash
deactivate
```

## Next Steps

1. ✅ Activate venv: `source venv/bin/activate`
2. ✅ Copy .env: `cp .env.example .env`
3. ✅ Run the examples: `python test_otp.py`
4. ✅ Try the CLI: `python main.py --help`
5. ✅ Start the web UI: `python main.py --web`
6. ✅ Change port in `.env`: `FLASK_PORT=5001`
7. ✅ Add to Google Authenticator using generated QR code
8. ✅ Read the code comments (especially crypto.py and totp.py)
9. 🔧 Modify and experiment!
10. 📚 When done: `deactivate` (exit venv)

---

## Tips for Students

**venv is essential:**
- Every Python project needs its own venv
- First line after cloning a repo: `python -m venv venv && source venv/bin/activate`
- Before installing packages: activate venv
- In production: same pattern, but automated in deployment scripts

**.env is a best practice:**
- Never hardcode settings in your code
- Never commit `.env` to git (`gitignore` prevents accidents)
- Always commit `.env.example` to show what variables exist
- Real-world example: Flask debug mode, database URLs, API keys

**Quick reference card:**
```bash
# Every time you start working:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Edit .env with your settings
nano .env

# Run your project
python main.py --web

# When done:
deactivate
```

This is a learning project. Feel free to modify, break, and fix things!
