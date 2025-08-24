import os

# Directory to store encrypted files
STORAGE_DIR = "storage"

# Ensure the storage folder exists
os.makedirs(STORAGE_DIR, exist_ok=True)

def save_file(filename, data):
    """
    Saves encrypted file data to the storage directory.
    
    Args:
        filename (str): name of the file.
        data (bytes): encrypted content to be saved.
    """
    file_path = os.path.join(STORAGE_DIR, filename)
    with open(file_path, 'wb') as f:
        f.write(data)
    print(f"✔️ File saved: {file_path}")

def get_file(filename):
    """
    Retrieves encrypted file data from the storage directory.
    
    Args:
        filename (str): name of the file to retrieve.
    
    Returns:
        bytes: encrypted file content.
    """
    file_path = os.path.join(STORAGE_DIR, filename)
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File '{filename}' not found in storage.")
    with open(file_path, 'rb') as f:
        return f.read()
