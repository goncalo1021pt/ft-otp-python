"""
Unit tests demonstrating usage of ft_otp modules.

Run with:
    python -m pytest test_otp.py -v
    
Or without pytest:
    python test_otp.py
"""

import unittest
import os
import binascii
from crypto import encrypt_key, decrypt_key, derive_key_from_password
from totp import generate_totp, generate_totp_with_remaining_time
from qr_generator import generate_qr_code
import secrets


class TestCrypto(unittest.TestCase):
    """Test encryption and decryption."""
    
    def test_encrypt_decrypt_roundtrip(self):
        """Test that we can encrypt and then decrypt."""
        secret = b"supersecret"
        password = "mypassword"
        
        # Encrypt
        encrypted = encrypt_key(secret, password)
        
        # Should be different from original
        self.assertNotEqual(encrypted, secret)
        
        # Decrypt
        decrypted = decrypt_key(encrypted, password)
        
        # Should match original
        self.assertEqual(decrypted, secret)
    
    def test_wrong_password_fails(self):
        """Test that wrong password causes decryption to fail."""
        secret = b"supersecret"
        password = "correct-password"
        wrong_password = "wrong-password"
        
        encrypted = encrypt_key(secret, password)
        
        # Should raise ValueError
        with self.assertRaises(ValueError):
            decrypt_key(encrypted, wrong_password)
    
    def test_encryption_is_random(self):
        """Test that same plaintext + password produce different ciphertexts."""
        secret = b"test"
        password = "password"
        
        encrypted1 = encrypt_key(secret, password)
        encrypted2 = encrypt_key(secret, password)
        
        # Should be different (due to random salt/nonce)
        self.assertNotEqual(encrypted1, encrypted2)
        
        # But both should decrypt to same plaintext
        self.assertEqual(decrypt_key(encrypted1, password), secret)
        self.assertEqual(decrypt_key(encrypted2, password), secret)
    
    def test_large_secret(self):
        """Test encryption of large secrets."""
        secret = secrets.token_bytes(1000)  # 1KB random data
        password = "password"
        
        encrypted = encrypt_key(secret, password)
        decrypted = decrypt_key(encrypted, password)
        
        self.assertEqual(decrypted, secret)


class TestTOTP(unittest.TestCase):
    """Test TOTP generation."""
    
    def test_totp_is_6_digits(self):
        """Test that TOTP code is always 6 digits."""
        secret = b"secret"
        
        for _ in range(100):
            otp = generate_totp(secret)
            
            # Should be string
            self.assertIsInstance(otp, str)
            
            # Should be exactly 6 characters
            self.assertEqual(len(otp), 6)
            
            # Should be all digits
            self.assertTrue(otp.isdigit())
    
    def test_totp_consistency_within_window(self):
        """Test that TOTP is consistent within 30-second window."""
        secret = b"test-secret"
        
        # Generate two codes quickly (within same 30-sec window)
        otp1 = generate_totp(secret)
        otp2 = generate_totp(secret)
        
        # Should be same (very unlikely to cross 30-sec boundary)
        self.assertEqual(otp1, otp2)
    
    def test_with_remaining_time(self):
        """Test that remaining time is between 0 and 30."""
        secret = b"test"
        
        otp, remaining = generate_totp_with_remaining_time(secret)
        
        self.assertEqual(len(otp), 6)
        self.assertGreater(remaining, 0)
        self.assertLessEqual(remaining, 30)


class TestQRCode(unittest.TestCase):
    """Test QR code generation."""
    
    def test_qr_generation(self):
        """Test that QR code generates without error."""
        data = "https://example.com"
        
        qr = generate_qr_code(data)
        
        # Should return PIL Image
        self.assertIsNotNone(qr)
        self.assertTrue(hasattr(qr, 'save'))
    
    def test_qr_with_provisioning_uri(self):
        """Test QR code with TOTP provisioning URI."""
        secret = secrets.token_bytes(20)
        secret_b32 = binascii.hexlify(secret).decode()
        
        uri = f"otpauth://totp/user?secret={secret_b32}&issuer=test"
        
        qr = generate_qr_code(uri)
        
        self.assertIsNotNone(qr)


class TestIntegration(unittest.TestCase):
    """Integration tests combining multiple modules."""
    
    def test_full_workflow(self):
        """Test complete workflow: encrypt, store, decrypt, generate OTP."""
        # 1. Create a random secret
        secret = secrets.token_bytes(20)
        password = "integration-test-password"
        
        # 2. Encrypt it
        encrypted = encrypt_key(secret, password)
        
        # 3. Decrypt it (simulating loading from file)
        decrypted_secret = decrypt_key(encrypted, password)
        
        # 4. Generate TOTP code
        otp = generate_totp(decrypted_secret)
        
        # 5. Verify
        self.assertEqual(decrypted_secret, secret)
        self.assertEqual(len(otp), 6)
        self.assertTrue(otp.isdigit())


def run_examples():
    """Run example usage patterns."""
    print("\n" + "="*60)
    print("EXAMPLE USAGE")
    print("="*60)
    
    # Example 1: Encryption
    print("\n1. ENCRYPTION EXAMPLE")
    print("-" * 60)
    secret = b"very-secret-key"
    password = "my-password"
    
    encrypted = encrypt_key(secret, password)
    print(f"Original secret: {secret}")
    print(f"Encrypted (hex): {binascii.hexlify(encrypted)[:50]}...")
    print(f"Encrypted size: {len(encrypted)} bytes")
    
    decrypted = decrypt_key(encrypted, password)
    print(f"Decrypted: {decrypted}")
    print(f"Match: {decrypted == secret}")
    
    # Example 2: TOTP Generation
    print("\n2. TOTP GENERATION EXAMPLE")
    print("-" * 60)
    test_secret = secrets.token_bytes(20)
    
    for i in range(3):
        otp, remaining = generate_totp_with_remaining_time(test_secret)
        print(f"Code {i+1}: {otp} (expires in {remaining}s)")
    
    # Example 3: QR Code
    print("\n3. QR CODE EXAMPLE")
    print("-" * 60)
    secret_b32 = binascii.hexlify(test_secret).decode()[:32]
    uri = f"otpauth://totp/alice@example.com?secret={secret_b32}&issuer=ACME"
    
    qr = generate_qr_code(uri)
    print(f"QR Code generated for: {uri[:50]}...")
    print(f"QR Code dimensions: {qr.size}")
    
    print("\n" + "="*60)


if __name__ == '__main__':
    # Run examples first
    run_examples()
    
    # Then run tests
    print("\n\nRUNNING UNIT TESTS\n")
    unittest.main(verbosity=2)
