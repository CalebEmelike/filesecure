import os
import json
import datetime
from collections import defaultdict

from utils import calculate_entropy, is_off_hours
from ml_model import predict_threat

# Path to access logs
LOG_PATH = "logs/access_log.json"
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

# In-memory tracker for filename access frequency
access_frequency_map = {}

# In-memory tracker for user files (user_id -> list of files)
user_files_map = defaultdict(list)

def log_access(user_id, file_path, action, return_features=False):
    """
    Logs a file access event and optionally returns prediction or feature vector.

    Args:
        user_id (str): User performing the action.
        file_path (str): Full path to the accessed file.
        action (str): Type of access, e.g., 'upload' or 'download'.
        return_features (bool): If True, return extracted feature dict.

    Returns:
        str or dict: Threat label ("normal"/"suspicious") or feature dict.
    """
    timestamp = datetime.datetime.now()
    filename = os.path.basename(file_path)

    # Update access frequency
    access_frequency_map[filename] = access_frequency_map.get(filename, 0) + 1

    # Track user files for uploads
    if action == "upload":
        file_info = {
            "filename": filename,
            "upload_time": timestamp.isoformat(),
            "file_size": 0  # Will be updated below
        }
        
        # Try to get actual file size
        try:
            storage_path = os.path.join("storage", filename)
            if os.path.exists(storage_path):
                file_info["file_size"] = os.path.getsize(storage_path)
        except:
            pass
        
        # Add to user files (avoid duplicates)
        existing_files = [f["filename"] for f in user_files_map[user_id]]
        if filename not in existing_files:
            user_files_map[user_id].append(file_info)

    log_entry = {
        "user_id": user_id,
        "filename": filename,
        "action": action,
        "timestamp": timestamp.isoformat()
    }

    # Save log entry
    with open(LOG_PATH, 'a') as log_file:
        log_file.write(json.dumps(log_entry) + '\n')

    # Extract features for ML model
    features = extract_features(file_path, filename, timestamp)

    if return_features:
        return features

    # Predict threat
    threat_label = predict_threat(features)
    return threat_label


def extract_features(file_path, filename, timestamp):
    """
    Extracts features required for ML-based threat detection.

    Args:
        file_path (str): Full path to the file.
        filename (str): File name only.
        timestamp (datetime): Timestamp of access.

    Returns:
        dict: Feature vector for prediction.
    """
    # Try to get file size from storage directory if file_path is just filename
    try:
        if not os.path.exists(file_path):
            # If file_path doesn't exist, try in storage directory
            storage_path = os.path.join("storage", filename)
            if os.path.exists(storage_path):
                file_size_kb = os.path.getsize(storage_path) / 1024
            else:
                # Fallback: estimate from filename or use default
                file_size_kb = 100.0  # Default size in KB
        else:
            file_size_kb = os.path.getsize(file_path) / 1024
    except (OSError, FileNotFoundError):
        # Fallback for file size if we can't determine it
        file_size_kb = 100.0  # Default size in KB
    
    name_entropy = calculate_entropy(filename)
    special_char_count = sum(1 for c in filename if not c.isalnum() and c != '.')

    return {
        "file_size_kb": file_size_kb,
        "name_entropy": name_entropy,
        "access_frequency": access_frequency_map.get(filename, 1),
        "is_off_hours": is_off_hours(timestamp),
        "num_special_chars": special_char_count
    }


def get_user_files(user_id):
    """
    Get all files uploaded by a specific user
    
    Args:
        user_id (str): User ID to get files for
        
    Returns:
        list: List of file info dictionaries
    """
    # First, try to load from memory
    if user_id in user_files_map:
        files = user_files_map[user_id].copy()
    else:
        files = []
    
    # Also check log file for historical data
    if os.path.exists(LOG_PATH):
        try:
            with open(LOG_PATH, 'r') as f:
                for line in f:
                    try:
                        log_entry = json.loads(line.strip())
                        if (log_entry.get("user_id") == user_id and 
                            log_entry.get("action") == "upload"):
                            
                            filename = log_entry.get("filename")
                            
                            # Check if already in memory
                            existing_files = [f["filename"] for f in files]
                            if filename not in existing_files:
                                # Add from log
                                file_info = {
                                    "filename": filename,
                                    "upload_time": log_entry.get("timestamp"),
                                    "file_size": 0
                                }
                                
                                # Try to get current file size
                                try:
                                    storage_path = os.path.join("storage", filename)
                                    if os.path.exists(storage_path):
                                        file_info["file_size"] = os.path.getsize(storage_path)
                                except:
                                    pass
                                
                                files.append(file_info)
                    except json.JSONDecodeError:
                        continue
        except:
            pass
    
    # Sort by upload time (newest first)
    files.sort(key=lambda x: x.get("upload_time", ""), reverse=True)
    
    return files


def load_user_files_from_logs():
    """Load user files from existing log file on startup"""
    global user_files_map
    
    if not os.path.exists(LOG_PATH):
        return
        
    try:
        with open(LOG_PATH, 'r') as f:
            for line in f:
                try:
                    log_entry = json.loads(line.strip())
                    if log_entry.get("action") == "upload":
                        user_id = log_entry.get("user_id")
                        filename = log_entry.get("filename")
                        
                        if user_id and filename:
                            # Check if already exists
                            existing_files = [f["filename"] for f in user_files_map[user_id]]
                            if filename not in existing_files:
                                file_info = {
                                    "filename": filename,
                                    "upload_time": log_entry.get("timestamp"),
                                    "file_size": 0
                                }
                                
                                # Try to get file size
                                try:
                                    storage_path = os.path.join("storage", filename)
                                    if os.path.exists(storage_path):
                                        file_info["file_size"] = os.path.getsize(storage_path)
                                except:
                                    pass
                                
                                user_files_map[user_id].append(file_info)
                except json.JSONDecodeError:
                    continue
    except:
        pass

# Load existing files on module import
load_user_files_from_logs()
