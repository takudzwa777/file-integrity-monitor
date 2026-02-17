import hashlib
import os 
import json
from datetime import datetime

##hash a file 
import hashlib
import os
import json
from datetime import datetime

def hash_file(filepath):
    """Create SHA-256 hash of a file"""
    sha256 = hashlib.sha256()
    
    try:
        with open(filepath, 'rb') as f:
            # Read in chunks (handles large files)
            for chunk in iter(lambda: f.read(4096), b""):
                sha256.update(chunk)
        
        return {
            "success": True,
            "filepath": filepath,
            "hash": sha256.hexdigest(),
            "size": os.path.getsize(filepath),
            "last_modified": datetime.fromtimestamp(
                os.path.getmtime(filepath)
            ).isoformat()
        }
    
    except FileNotFoundError:
        return {
            "success": False,
            "filepath": filepath,
            "error": "File not found"
        }
    
    except PermissionError:
        return {
            "success": False,
            "filepath": filepath,
            "error": "Permission denied"
        }
    
    except Exception as e:
        return {
            "success": False,
            "filepath": filepath,
            "error": str(e)
        }
    

    ## create a baseline 
def create_baseline(directories, output_file="baseline.json"):
    """Create a baseline of file hashes for monitoring"""
    
    print("\n[+] Creating file integrity baseline...")
    baseline = {
        "created": datetime.now().isoformat(),
        "files": {}
    }
    
    total_files = 0
    failed_files = 0
    
    for directory in directories:
        if not os.path.exists(directory):
            print(f"  ✗ Directory not found: {directory}")
            continue
        
        print(f"  [+] Scanning: {directory}")
        
        # Walk through all files in directory
        for root, dirs, files in os.walk(directory):
            for filename in files:
                filepath = os.path.join(root, filename)
                result = hash_file(filepath)
                
                if result["success"]:
                    baseline["files"][filepath] = {
                        "hash": result["hash"],
                        "size": result["size"],
                        "last_modified": result["last_modified"]
                    }
                    total_files += 1
                    print(f"  ✓ Hashed: {filepath}", end='\r')
                else:
                    failed_files += 1
    
    print()  # New line
    
    # Save baseline to file
    try:
        with open(output_file, 'w') as f:
            json.dump(baseline, f, indent=4)
        
        print(f"\n✓ Baseline created successfully!")
        print(f"  Files hashed: {total_files}")
        print(f"  Files failed: {failed_files}")
        print(f"  Saved to: {output_file}")
        
        return {
            "success": True,
            "total_files": total_files,
            "failed_files": failed_files,
            "output_file": output_file,
            "baseline": baseline
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
    
    ##load existing baseline
def load_baseline(baseline_file="baseline.json"):
    """Load existing baseline from file"""
    
    try:
        with open(baseline_file, 'r') as f:
            baseline = json.load(f)
        
        return {
            "success": True,
            "baseline": baseline,
            "created": baseline.get("created"),
            "total_files": len(baseline.get("files", {}))
        }
    
    except FileNotFoundError:
        return {
            "success": False,
            "error": "Baseline file not found. Create one first!"
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
    
    ##check file against baseline
def check_integrity(baseline_file="baseline.json"):
    """Compare current files against baseline"""
    
    print("\n[+] Loading baseline...")
    baseline_result = load_baseline(baseline_file)
    
    if not baseline_result["success"]:
        print(f"✗ {baseline_result['error']}")
        return None
    
    baseline = baseline_result["baseline"]
    baseline_files = baseline.get("files", {})
    
    print(f"✓ Baseline loaded ({baseline_result['total_files']} files)")
    print(f"  Created: {baseline_result['created']}")
    print(f"\n[+] Checking file integrity...")
    
    alerts = []
    checked = 0
    total = len(baseline_files)
    
    for filepath, original_info in baseline_files.items():
        checked += 1
        print(f"[+] Progress: {checked}/{total}", end='\r')
        
        # Check if file still exists
        if not os.path.exists(filepath):
            alerts.append({
                "type": "File Deleted",
                "severity": "HIGH",
                "filepath": filepath,
                "description": f"File has been deleted: {filepath}",
                "original_hash": original_info["hash"],
                "current_hash": None
            })
            continue
        
        # Rehash the file
        current = hash_file(filepath)
        
        if not current["success"]:
            continue
        
        # Compare hashes
        if current["hash"] != original_info["hash"]:
            alerts.append({
                "type": "File Modified",
                "severity": "HIGH",
                "filepath": filepath,
                "description": f"File has been modified: {filepath}",
                "original_hash": original_info["hash"],
                "current_hash": current["hash"],
                "original_size": original_info["size"],
                "current_size": current["size"]
            })
        
        # Check for size changes
        elif current["size"] != original_info["size"]:
            alerts.append({
                "type": "Size Changed",
                "severity": "MEDIUM",
                "filepath": filepath,
                "description": f"File size changed: {filepath}",
                "original_size": original_info["size"],
                "current_size": current["size"]
            })
    
    # Check for NEW files not in baseline
    print()  # New line after progress
    
    # Get current directory list
    for directory in set(os.path.dirname(fp) for fp in baseline_files.keys()):
        if not os.path.exists(directory):
            continue
        
        for root, dirs, files in os.walk(directory):
            for filename in files:
                filepath = os.path.join(root, filename)
                
                if filepath not in baseline_files:
                    alerts.append({
                        "type": "New File Detected",
                        "severity": "MEDIUM",
                        "filepath": filepath,
                        "description": f"New file found (not in baseline): {filepath}",
                        "original_hash": None,
                        "current_hash": hash_file(filepath).get("hash")
                    })
    
    return {
        "alerts": alerts,
        "total_checked": total,
        "alerts_found": len(alerts),
        "check_time": datetime.now().isoformat()
    }

##diplay intergrity check results
def display_integrity_results(results):
    """Display file integrity check results"""
    
    if not results:
        return
    
    print("\n" + "=" * 60)
    print("FILE INTEGRITY CHECK RESULTS")
    print("=" * 60)
    print(f"Files checked: {results['total_checked']}")
    print(f"Alerts found: {results['alerts_found']}")
    print(f"Check time: {results['check_time']}")
    
    if not results['alerts']:
        print("\n✓ All files intact! No changes detected.")
        return
    
    print("\n⚠️  CHANGES DETECTED:\n")
    
    # Group by type
    modified = [a for a in results['alerts'] if a['type'] == 'File Modified']
    deleted = [a for a in results['alerts'] if a['type'] == 'File Deleted']
    new_files = [a for a in results['alerts'] if a['type'] == 'New File Detected']
    size_changed = [a for a in results['alerts'] if a['type'] == 'Size Changed']
    
    if modified:
        print(f"🔴 MODIFIED FILES ({len(modified)}):")
        for alert in modified:
            print(f"  File: {alert['filepath']}")
            print(f"  Original hash: {alert['original_hash'][:32]}...")
            print(f"  Current hash:  {alert['current_hash'][:32]}...")
            print()
    
    if deleted:
        print(f"🔴 DELETED FILES ({len(deleted)}):")
        for alert in deleted:
            print(f"  File: {alert['filepath']}")
            print()
    
    if new_files:
        print(f"🟡 NEW FILES ({len(new_files)}):")
        for alert in new_files:
            print(f"  File: {alert['filepath']}")
            print()
    
    if size_changed:
        print(f"🟡 SIZE CHANGED ({len(size_changed)}):")
        for alert in size_changed:
            print(f"  File: {alert['filepath']}")
            print(f"  Original: {alert['original_size']} bytes")
            print(f"  Current: {alert['current_size']} bytes")
            print()
    
    print("=" * 60)


##real time monitoring (optional)
import time

def monitor_realtime(baseline_file="baseline.json", interval=30):
    """Monitor files in real-time, checking every X seconds"""
    
    print("\n" + "=" * 60)
    print("REAL-TIME FILE MONITORING STARTED")
    print("=" * 60)
    print(f"Checking every {interval} seconds")
    print("Press Ctrl+C to stop\n")
    
    check_count = 0
    
    try:
        while True:
            check_count += 1
            print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Running check #{check_count}...")
            
            results = check_integrity(baseline_file)
            
            if results:
                if results['alerts_found'] > 0:
                    print(f"\n🚨 ALERT! {results['alerts_found']} changes detected!")
                    display_integrity_results(results)
                else:
                    print(f"✓ Check #{check_count} complete - All files intact")
            
            print(f"Next check in {interval} seconds... (Ctrl+C to stop)")
            time.sleep(interval)
    
    except KeyboardInterrupt:
        print(f"\n\n[+] Monitoring stopped after {check_count} checks")
        print("✓ File integrity monitoring complete")




    ##test code

if __name__ == "__main__":
    print("=" * 60)
    print("FILE INTEGRITY MONITOR")
    print("=" * 60)
    
    # Create test directory with sample files
    os.makedirs("test_files", exist_ok=True)
    
    # Create some test files
    test_files = {
        "test_files/config.txt": "database_password=super_secret_123",
        "test_files/index.html": "<html><body>Welcome to my site</body></html>",
        "test_files/app.py": "print('Hello World')"
    }
    
    print("\n[+] Creating test files...")
    for filepath, content in test_files.items():
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"  ✓ Created: {filepath}")
    
    # Create baseline
    print("\n[+] Step 1: Creating baseline...")
    baseline_result = create_baseline(["test_files"])
    
    if not baseline_result["success"]:
        print("✗ Failed to create baseline")
        exit()
    
    # Simulate file tampering
    print("\n[+] Step 2: Simulating file tampering...")
    
    # Modify a file
    with open("test_files/config.txt", "w") as f:
        f.write("database_password=hacked_by_attacker")
    print("  ✗ Modified: test_files/config.txt")
    
    # Delete a file
    os.remove("test_files/index.html")
    print("  ✗ Deleted: test_files/index.html")
    
    # Add a new suspicious file
    with open("test_files/suspicious_file.txt", "w") as f:
        f.write("This file was not in the original baseline - simulating attacker adding a file!")
    print("  ✗ Added: test_files/suspicious_file.txt (suspicious file!)")
    
    # Check integrity
    print("\n[+] Step 3: Checking integrity against baseline...")
    results = check_integrity("baseline.json")
    