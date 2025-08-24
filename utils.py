import math
import datetime

def calculate_entropy(s):
    """Calculates Shannon entropy of a string."""
    prob = [float(s.count(c)) / len(s) for c in set(s)]
    return -sum(p * math.log2(p) for p in prob)

def is_off_hours(timestamp=None):
    """Returns True if access is during off hours (e.g., 8pm–6am or weekends)."""
    if timestamp is None:
        timestamp = datetime.datetime.now()
    hour = timestamp.hour
    weekday = timestamp.weekday()  # 0=Monday, 6=Sunday
    return hour < 6 or hour > 20 or weekday >= 5
