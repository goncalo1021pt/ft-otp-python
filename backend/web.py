import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify
from crypto import encrypt_key, decrypt_key
from totp import generate_totp_with_remaining_time
from qr_generator import generate_qr_base64
from key_manager import save_key, load_key, list_keys, delete_key, rename_key, key_exists
import base64
import binascii

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')
app.config['MAX_CONTENT_LENGTH'] = 1 * 1024 * 1024  # 1MB max file size
app.config['DEBUG'] = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-change-in-production')

LOGO_PATH = "../frontend/static/42_Logo.png"


@app.route('/')
def index():
    """Serve the web interface."""
    return render_template('index.html')


# ============================================================================
# Key Management Endpoints
# ============================================================================

@app.route('/api/keys', methods=['GET'])
def api_list_keys():
    """
    List all stored keys with metadata.
    
    Returns JSON array of keys with name, issuer, label, created date
    """
    try:
        keys = list_keys()
        return jsonify(keys), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/keys', methods=['POST'])
def api_add_key():
    """
    Add a new encrypted key.
    
    Expected JSON:
    {
        "key_name": "gmail",
        "hex_key": "hexadecimal string (min 64 chars)",
        "password": "encryption password",
        "issuer": "Google",
        "label": "Personal Email"
    }
    """
    data = request.get_json()
    key_name = data.get('key_name', '').strip().lower()
    hex_key = data.get('hex_key', '').strip()
    password = data.get('password', '')
    issuer = data.get('issuer', '').strip()
    label = data.get('label', '').strip()
    
    # Validate key name
    if not key_name or not key_name.replace('_', '').replace('-', '').isalnum():
        return jsonify({'error': 'Key name must be alphanumeric (-, _, allowed)'}), 400
    
    if key_exists(key_name):
        return jsonify({'error': f'Key "{key_name}" already exists'}), 409
    
    # Validate hex key
    if len(hex_key) < 64:
        return jsonify({'error': 'Key must be at least 64 hex characters'}), 400
    
    try:
        key_bytes = binascii.unhexlify(hex_key)
    except (ValueError, binascii.Error):
        return jsonify({'error': 'Invalid hexadecimal key'}), 400
    
    # Validate password
    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400
    
    # Encrypt and store key
    try:
        encrypted = encrypt_key(key_bytes, password)
        save_key(key_name, encrypted, issuer, label)
        return jsonify({'message': 'Key added successfully', 'name': key_name}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/keys/<key_name>', methods=['DELETE'])
def api_delete_key(key_name):
    """Delete a key."""
    try:
        if not key_exists(key_name):
            return jsonify({'error': 'Key not found'}), 404
        
        delete_key(key_name)
        return jsonify({'message': 'Key deleted'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/keys/<key_name>', methods=['PUT'])
def api_rename_key(key_name):
    """Rename a key."""
    data = request.get_json()
    new_name = data.get('new_name', '').strip().lower()
    
    if not new_name:
        return jsonify({'error': 'New name required'}), 400
    
    try:
        if not key_exists(key_name):
            return jsonify({'error': 'Key not found'}), 404
        
        rename_key(key_name, new_name)
        return jsonify({'message': 'Key renamed', 'new_name': new_name}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


# ============================================================================
# TOTP Generation Endpoints
# ============================================================================

@app.route('/api/keys/<key_name>/otp', methods=['POST'])
def api_generate_otp(key_name):
    """
    Generate TOTP code for a specific key.
    
    Expected JSON:
    {
        "password": "decryption password"
    }
    """
    data = request.get_json()
    password = data.get('password', '')
    
    if not key_exists(key_name):
        return jsonify({'error': 'Key not found'}), 404
    
    try:
        encrypted_key = load_key(key_name)
        secret = decrypt_key(encrypted_key, password)
        otp, remaining = generate_totp_with_remaining_time(secret)
        
        return jsonify({
            'otp': otp,
            'remaining': remaining,
            'key_name': key_name
        }), 200
    except ValueError:
        return jsonify({'error': 'Wrong password or invalid key file'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/keys/<key_name>/qr', methods=['POST'])
def api_generate_qr(key_name):
    """
    Generate QR code for a key's provisioning URI.
    
    Expected JSON:
    {
        "hex_key": "hexadecimal string"
    }
    """
    data = request.get_json()
    hex_key = data.get('hex_key', '').strip()
    
    if len(hex_key) < 64:
        return jsonify({'error': 'Key must be at least 64 hex characters'}), 400
    
    try:
        key_bytes = binascii.unhexlify(hex_key)
    except (ValueError, binascii.Error):
        return jsonify({'error': 'Invalid hexadecimal key'}), 400
    
    # Generate provisioning URI
    secret_b32 = base64.b32encode(key_bytes).decode()
    provisioning_uri = f"otpauth://totp/{key_name}?secret={secret_b32}&issuer=ft_otp"
    
    try:
        logo_path = LOGO_PATH if os.path.exists(LOGO_PATH) else None
        qr_base64 = generate_qr_base64(provisioning_uri, logo_path=logo_path)
        return jsonify({'qr_code': qr_base64}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(debug=debug, port=port, host='127.0.0.1')
