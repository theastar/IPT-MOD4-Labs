from cryptography.fernet import Fernet
from django.conf import settings

def encrypt_data(data: str) -> str:
    """Converts plain text into an encrypted string."""
    f = Fernet(settings.ENCRYPTION_KEY.encode())
    return f.encrypt(data.encode()).decode()

def decrypt_data(encrypted_data: str) -> str:
    """Converts an encrypted string back into plain text."""
    f = Fernet(settings.ENCRYPTION_KEY.encode())
    return f.decrypt(encrypted_data.encode()).decode()