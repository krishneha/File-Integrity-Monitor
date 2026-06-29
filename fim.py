import os
import hashlib
import time

# Target directory to watch
MONITOR_DIR = "./target_dir"
baseline_hashes = {}

def calculate_sha256(file_path):
    sha256_hash = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except (FileNotFoundError, PermissionError):
        return None

def create_baseline():
    print(f"[*] Scanning target: '{MONITOR_DIR}' to establish initial baseline...")
    if not os.path.exists(MONITOR_DIR):
        print(f"[-] Error: Target directory '{MONITOR_DIR}' not found!")
        print("[*] Please create a folder named 'target_dir' in this workspace.")
        return False

    baseline_hashes.clear()
    for root, dirs, files in os.walk(MONITOR_DIR):
        for file in files:
            full_path = os.path.join(root, file)
            file_hash = calculate_sha256(full_path)
            if file_hash:
                baseline_hashes[full_path] = file_hash
                
    print(f"[+] Baseline set. Tracking {len(baseline_hashes)} files successfully.")
    return True

def monitor_files():
    print("\n[*] Live monitoring engine started... Press Ctrl+C to shut down.")
    print("-" * 65)
    
    current_baseline = dict(baseline_hashes)
    
    try:
        while True:
            time.sleep(2) # Polling interval to reduce system overhead
            seen_files = set()
            
            for root, dirs, files in os.walk(MONITOR_DIR):
                for file in files:
                    full_path = os.path.join(root, file)
                    seen_files.add(full_path)
                    
                    current_hash = calculate_sha256(full_path)
                    if not current_hash:
                        continue
                        
                    # 1. Look for brand new files
                    if full_path not in current_baseline:
                        print(f"🚨 [NEW FILE DETECTED]: {full_path}")
                        current_baseline[full_path] = current_hash
                        
                    # 2. Look for modifications in existing files
                    elif current_baseline[full_path] != current_hash:
                        print(f"⚠️  [FILE TAMPERED / MODIFIED]: {full_path}")
                        current_baseline[full_path] = current_hash
            
            # 3. Look for deletions
            for old_path in list(current_baseline.keys()):
                if old_path not in seen_files:
                    print(f"❌ [FILE DELETED / REMOVED]: {old_path}")
                    del current_baseline[old_path]
                    
    except KeyboardInterrupt:
        print("\n[-] Monitoring stopped. Exiting cleanly.")

def main():
    print("=" * 65)
    print("      🔍 CYBERSECURITY FILE INTEGRITY MONITOR (FIM) 🔍      ")
    print("=" * 65)
    
    if create_baseline():
        monitor_files()

if __name__ == "__main__":
    main()