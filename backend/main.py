#!/usr/bin/env python3
"""
ft_otp - Time-based One-Time Password Generator

Main entry point for the application.
"""

import sys
from cli import parse_arguments, handle_generate_mode, handle_otp_mode
from web import app


def main():
    """Main entry point."""
    try:
        generate_file, key_file, qr_flag, web_flag = parse_arguments()
        
        if web_flag:
            # Start web interface
            print("Starting web interface at http://localhost:5000")
            print("Press Ctrl+C to stop")
            app.run(debug=False, port=5000)
        
        elif generate_file:
            # Generate mode
            handle_generate_mode(generate_file, qr_flag)
        
        elif key_file:
            # OTP generation mode
            handle_otp_mode(key_file)
    
    except KeyboardInterrupt:
        print("\nExiting...", file=sys.stderr)
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
