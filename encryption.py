from Crypto.Cipher import AES
import os

# 256-bit (32-byte) key for AES
# In a real system, this should be stored securely (e.g., key vault or derived from a user password)
def get_encryption_key():
    """Get or create a consistent encryption key"""
    key_file = "encryption_key.bin"
    
    if os.path.exists(key_file):
        # Load existing key
        with open(key_file, 'rb') as f:
            return f.read()
    else:
        # Create new key and save it
        key = os.urandom(32)
        with open(key_file, 'wb') as f:
            f.write(key)
        print("🔑 New encryption key generated and saved")
        return key

# Get the encryption key once at module load
key = os.environ.get("STORAGE_ENCRYPTION_KEY")
if key:
    key = key.encode()[:32].ljust(32, b'\0')  # Ensure 32 bytes
else:
    key = get_encryption_key()

def encrypt_file(file):
    """
    Encrypts a file-like object using AES (EAX mode).
    Returns filename and encrypted bytes (nonce + tag + ciphertext).
    Optimized for performance with large files.
    """
    # Read file data efficiently
    file.seek(0)  # Ensure we start from beginning
    data = file.read()
    
    # Fast AES encryption
    cipher = AES.new(key, AES.MODE_EAX)
    ciphertext, tag = cipher.encrypt_and_digest(data)
    
    # Combine nonce, tag, and ciphertext for storage
    encrypted = cipher.nonce + tag + ciphertext
    return file.filename, encrypted

def decrypt_file(filename, encrypted):
    """
    Decrypts AES-encrypted data (nonce + tag + ciphertext).
    Returns the original file content.
    """
    nonce = encrypted[:16]
    tag = encrypted[16:32]
    ciphertext = encrypted[32:]
    cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
    try:
        data = cipher.decrypt_and_verify(ciphertext, tag)
        return data
    except ValueError:
        raise Exception(f"Decryption failed for file {filename}. Data may be tampered.")
