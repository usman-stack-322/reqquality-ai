"""Shared SMTP and frontend URL configuration loader.

Never include secret or credential values in raised error messages.
"""
import os
from urllib.parse import urlsplit


def normalize_smtp_password(password):
    """Strip all whitespace from SMTP passwords (e.g. Google App Passwords pasted with spaces)."""
    return ''.join((password or '').split())


def load_smtp_config(frontend_url_keys=('INVITATION_FRONTEND_URL',)):
    """Validate and return normalized SMTP and frontend URL settings."""
    base = ''
    for key in frontend_url_keys:
        candidate = (os.getenv(key) or '').strip()
        if candidate:
            base = candidate.rstrip('/')
            break

    host = (os.getenv('SMTP_HOST') or '').strip()
    sender = (os.getenv('SMTP_FROM') or '').strip()
    username = (os.getenv('SMTP_USERNAME') or '').strip()
    password = normalize_smtp_password(os.getenv('SMTP_PASSWORD'))

    missing = []
    if not base:
        missing.append(frontend_url_keys[0] if len(frontend_url_keys) == 1 else ' or '.join(frontend_url_keys))
    if not host:
        missing.append('SMTP_HOST')
    if not sender:
        missing.append('SMTP_FROM')
    if username and not password:
        missing.append('SMTP_PASSWORD')
    if missing:
        raise ValueError(f"Missing email configuration: {', '.join(missing)}.")

    parsed = urlsplit(base)
    if parsed.scheme not in {'http', 'https'} or not parsed.netloc or parsed.query or parsed.fragment:
        raise ValueError(f"Invalid frontend URL configuration for {frontend_url_keys[0]}.")

    use_ssl = (os.getenv('SMTP_SSL') or 'false').strip().lower() == 'true'
    raw_port = (os.getenv('SMTP_PORT') or ('465' if use_ssl else '587')).strip()
    try:
        port = int(raw_port)
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        raise ValueError('SMTP_PORT must be a valid port number (1-65535).')

    return {
        'base_url': base,
        'host': host,
        'port': port,
        'sender': sender,
        'username': username,
        'password': password,
        'use_ssl': use_ssl,
    }
