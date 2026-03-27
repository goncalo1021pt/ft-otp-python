"""
QR Code generation with logo overlay.

Generates QR codes suitable for Google Authenticator and other TOTP apps.
Optionally overlays a logo in the center for branding.
"""

import base64
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer
from qrcode.image.styles.colormasks import SolidFillColorMask
from PIL import Image
from io import BytesIO
from typing import Optional


def generate_qr_code(data: str, version: int = 1, box_size: int = 10) -> Image.Image:
    """
    Generate a basic QR code image.
    
    Args:
        data: The data to encode in the QR code
        version: QR code version (1-40, higher = more capacity)
        box_size: Size of each module (pixel) in the grid
        
    Returns:
        PIL Image object
    """
    qr = qrcode.QRCode(
        version=version,
        error_correction=qrcode.constants.ERROR_CORRECT_H,  # High (30%) error correction
        box_size=box_size,
        border=2,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    return qr.make_image(fill_color="black", back_color="white")


def add_logo_to_qr(qr_image: Image.Image, logo_path: str, logo_size_ratio: float = 0.30) -> Image.Image:
    """
    Overlay a logo in the center of a QR code.
    
    Args:
        qr_image: The QR code PIL Image
        logo_path: Path to logo image file
        logo_size_ratio: Logo size as ratio of QR code (0.1 - 0.4, default 0.30)
        
    Returns:
        QR code PIL Image with logo overlay
        
    Note: QR code has error correction, so logo can be up to 30% without breaking it
    """
    try:
        logo = Image.open(logo_path)
    except FileNotFoundError:
        print(f"Warning: Logo file not found at {logo_path}. Returning QR without logo.")
        return qr_image
    
    # Ensure logo is RGB (handle PNG with transparency)
    if logo.mode in ('RGBA', 'LA', 'P'):
        # Create white background
        bg = Image.new('RGB', logo.size, (255, 255, 255))
        if logo.mode == 'P':
            logo = logo.convert('RGBA')
        bg.paste(logo, mask=logo.split()[-1] if 'A' in logo.mode else None)
        logo = bg
    
    # Convert QR to RGB if needed
    if qr_image.mode != 'RGB':
        qr_image = qr_image.convert('RGB')
    
    # Calculate logo size
    qr_width, qr_height = qr_image.size
    logo_width = int(qr_width * logo_size_ratio)
    logo_height = int(qr_height * logo_size_ratio)
    
    # Resize logo
    logo = logo.resize((logo_width, logo_height), Image.Resampling.LANCZOS)
    
    # Calculate position (center)
    logo_x = (qr_width - logo_width) // 2
    logo_y = (qr_height - logo_height) // 2
    
    # Paste logo into QR code
    qr_image.paste(logo, (logo_x, logo_y))
    
    return qr_image


def generate_qr_with_logo(data: str, output_path: str, logo_path: Optional[str] = None) -> None:
    """
    Generate QR code and save to file, optionally with logo overlay.
    
    Args:
        data: The data to encode (typically TOTP provisioning URI)
        output_path: Where to save the QR code image
        logo_path: Optional path to logo image for overlay
    """
    qr_image = generate_qr_code(data)
    
    if logo_path:
        qr_image = add_logo_to_qr(qr_image, logo_path)
    
    qr_image.save(output_path)
    print(f"QR code saved to {output_path}")


def generate_qr_base64(data: str, logo_path: Optional[str] = None) -> str:
    """
    Generate QR code and return as base64 string for embedding in web pages.
    
    Args:
        data: The data to encode
        logo_path: Optional path to logo image for overlay
        
    Returns:
        Base64-encoded PNG image
    """
    qr_image = generate_qr_code(data)
    
    if logo_path:
        qr_image = add_logo_to_qr(qr_image, logo_path)
    
    # Save to bytes buffer
    buffer = BytesIO()
    qr_image.save(buffer, format='PNG')
    buffer.seek(0)
    
    # Encode to base64
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    return f"data:image/png;base64,{img_base64}"
