import pandas as pd
import numpy as np
import random
import string
from datetime import datetime, timedelta

class ImprovedDataGenerator:
    def __init__(self):
        self.extensions = ['txt', 'pdf', 'docx', 'xlsx', 'zip', 'js', 'png', 'jpg', 'mp4', 'csv']
        self.mime_map = {
            'txt': 'text/plain', 
            'pdf': 'application/pdf', 
            'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 
            'zip': 'application/zip', 
            'js': 'application/javascript',
            'png': 'image/png',
            'jpg': 'image/jpeg', 
            'mp4': 'video/mp4',
            'csv': 'text/csv'
        }
        
        # Realistic file size distributions by type (in KB)
        self.size_distributions = {
            'txt': (1, 500),
            'pdf': (50, 5000), 
            'docx': (20, 2000),
            'xlsx': (30, 3000),
            'zip': (100, 50000),
            'js': (1, 200),
            'png': (50, 2000),
            'jpg': (100, 5000),
            'mp4': (1000, 100000),
            'csv': (5, 10000)
        }

    def generate_realistic_filename(self, extension, threat_level=0.0):
        """
        Generate filename based on threat level (0.0 = normal, 1.0 = highly suspicious)
        """
        if threat_level < 0.2:
            # Normal business files
            prefixes = ['report', 'document', 'file', 'data', 'presentation', 'analysis']
            suffixes = ['2024', '2025', 'final', 'v1', 'draft', 'backup']
            
            if random.random() < 0.7:
                name = random.choice(prefixes)
                if random.random() < 0.5:
                    name += '_' + random.choice(suffixes)
            else:
                name = ''.join(random.choices(string.ascii_lowercase, k=random.randint(6, 12)))
                
        elif threat_level < 0.5:
            # Moderately suspicious - mixed normal/random
            if random.random() < 0.5:
                name = ''.join(random.choices(string.ascii_letters, k=random.randint(8, 15)))
            else:
                name = ''.join(random.choices(string.ascii_letters + string.digits, k=random.randint(10, 18)))
                
        else:
            # Highly suspicious - random/encrypted looking
            charset = string.ascii_letters + string.digits
            if threat_level > 0.7:
                charset += '@#$%^&*!+=~'
            name = ''.join(random.choices(charset, k=random.randint(15, 30)))
        
        return name + '.' + extension

    def calculate_entropy(self, text):
        """Calculate Shannon entropy"""
        if not text:
            return 0
        probs = [text.count(c) / len(text) for c in set(text)]
        return -sum(p * np.log2(p) for p in probs if p > 0)

    def generate_realistic_access_pattern(self, threat_level=0.0):
        """Generate realistic access patterns based on threat level"""
        
        # Time patterns
        if threat_level < 0.3:
            # Normal business hours (with some variation)
            hour = np.random.choice([8,9,10,11,12,13,14,15,16,17,18])
        else:
            # Suspicious hours (off-hours bias) - weighted towards night/early morning
            hours = list(range(24))
            # More weight on off-hours: 0-6, 19-23
            weights = [0.06, 0.06, 0.06, 0.06, 0.06, 0.06,  # 0-5 AM
                      0.02, 0.02, 0.03, 0.03, 0.03, 0.03,   # 6-11 AM  
                      0.03, 0.03, 0.03, 0.03, 0.03, 0.03,   # 12-5 PM
                      0.03, 0.05, 0.05, 0.06, 0.06, 0.05]   # 6-11 PM (fixed last one)
            hour = np.random.choice(hours, p=weights)
        
        access_time = datetime.now() - timedelta(hours=random.randint(0, 168)) # Past week
        access_time = access_time.replace(hour=hour, minute=random.randint(0, 59))
        
        # Access frequency based on threat level
        if threat_level < 0.2:
            access_freq = max(1, int(np.random.lognormal(mean=1.5, sigma=0.8)))  # 1-10 typically
        elif threat_level < 0.5:
            access_freq = max(1, int(np.random.lognormal(mean=2.0, sigma=1.0)))  # 1-20 typically  
        else:
            # Suspicious: either very low (0-2) or very high (50-200)
            if random.random() < 0.4:
                access_freq = random.randint(0, 2)
            else:
                access_freq = random.randint(40, 200)
        
        is_off_hours = hour < 6 or hour > 20  # More realistic work hours
        
        return access_time, access_freq, is_off_hours

    def generate_record(self, suspicious_probability=0.25):
        """Generate a single record with realistic patterns"""
        
        # Determine threat level (0.0 to 1.0)
        if random.random() < suspicious_probability:
            threat_level = random.uniform(0.6, 1.0)  # Suspicious
            label = 'suspicious'
        else:
            threat_level = random.uniform(0.0, 0.4)  # Normal (with some edge cases)
            label = 'normal'
        
        # File properties
        ext = random.choice(self.extensions)
        filename = self.generate_realistic_filename(ext, threat_level)
        
        # Realistic file sizes
        min_size, max_size = self.size_distributions[ext]
        if threat_level > 0.7:
            # Suspicious files might be very small (malware) or very large (data exfiltration)
            if random.random() < 0.3:
                file_size = random.randint(1, 10)  # Very small
            else:
                file_size = random.randint(max_size//2, max_size*3)  # Large
        else:
            file_size = random.randint(min_size, max_size)
        
        # Access patterns
        access_time, access_freq, is_off_hours = self.generate_realistic_access_pattern(threat_level)
        
        # Actions (suspicious users more likely to delete/write)
        if threat_level > 0.5:
            action = np.random.choice(['read', 'write', 'delete'], p=[0.3, 0.4, 0.3])
        else:
            action = np.random.choice(['read', 'write', 'delete'], p=[0.6, 0.3, 0.1])
        
        # Calculate features
        name_entropy = self.calculate_entropy(filename)
        num_special_chars = sum(1 for c in filename if c in "@#$%^&*!+=~<>?/\\|[]{}();:")
        
        # User assignment (suspicious users might have patterns)
        if threat_level > 0.6 and random.random() < 0.3:
            user_id = f"temp_user_{random.randint(1000, 9999)}"  # Temporary accounts
        else:
            user_id = f"user_{random.randint(1, 20)}"  # Regular users
        
        return {
            'user_id': user_id,
            'file_name': filename,
            'file_size_kb': file_size,
            'file_type': ext,
            'mime_type': self.mime_map[ext],
            'name_entropy': name_entropy,
            'num_special_chars': num_special_chars,
            'access_time': access_time,
            'is_off_hours': int(is_off_hours),
            'action': action,
            'access_frequency': access_freq,
            'threat_level': threat_level,  # For analysis (remove in production)
            'label': label
        }

    def generate_dataset(self, n=3000, suspicious_ratio=0.25):
        """Generate complete dataset with realistic patterns"""
        print(f"🔄 Generating {n} records with {suspicious_ratio:.1%} suspicious ratio...")
        
        records = []
        for i in range(n):
            if i % 500 == 0:
                print(f"   Generated {i} records...")
            records.append(self.generate_record(suspicious_ratio))
        
        df = pd.DataFrame(records)
        
        # Add some correlated features for more realistic patterns
        df = self.add_user_behavior_patterns(df)
        
        print(f"✅ Generated {len(df)} records")
        print(f"📊 Distribution: {(df['label'] == 'normal').sum()} normal, {(df['label'] == 'suspicious').sum()} suspicious")
        print(f"📈 Feature ranges:")
        print(f"   Name entropy: {df['name_entropy'].min():.2f} - {df['name_entropy'].max():.2f}")
        print(f"   File size: {df['file_size_kb'].min()} - {df['file_size_kb'].max()} KB")
        print(f"   Access frequency: {df['access_frequency'].min()} - {df['access_frequency'].max()}")
        
        return df
    
    def add_user_behavior_patterns(self, df):
        """Add realistic user behavior patterns"""
        # Some users are naturally more active
        user_activity = {}
        for user in df['user_id'].unique():
            if 'temp_user' in user:
                user_activity[user] = random.uniform(0.1, 0.3)  # Low activity temp users
            else:
                user_activity[user] = random.uniform(0.3, 1.0)   # Regular users
        
        # Adjust access frequency based on user activity
        df['user_activity_factor'] = df['user_id'].map(user_activity)
        df['access_frequency'] = (df['access_frequency'] * df['user_activity_factor']).astype(int)
        df = df.drop('user_activity_factor', axis=1)
        
        return df

# Generate improved dataset
if __name__ == "__main__":
    generator = ImprovedDataGenerator()
    
    # Generate larger, more realistic dataset
    df = generator.generate_dataset(n=5000, suspicious_ratio=0.22)
    
    # Remove threat_level column (was for analysis)
    df_clean = df.drop('threat_level', axis=1)
    
    # Save dataset
    output_file = "synthetic_file_access_improved.csv"
    df_clean.to_csv(output_file, index=False)
    print(f"💾 Saved to {output_file}")
    
    # Basic analysis
    print("\n📊 Dataset Analysis:")
    print(f"Shape: {df_clean.shape}")
    print("\nSuspicious patterns characteristics:")
    suspicious = df[df['label'] == 'suspicious']
    print(f"Average entropy (suspicious): {suspicious['name_entropy'].mean():.2f}")
    print(f"Average entropy (normal): {df[df['label'] == 'normal']['name_entropy'].mean():.2f}")
    print(f"Off-hours % (suspicious): {suspicious['is_off_hours'].mean():.1%}")
    print(f"Off-hours % (normal): {df[df['label'] == 'normal']['is_off_hours'].mean():.1%}")