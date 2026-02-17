# File Integrity Monitor 🛡️

A Python-based file integrity monitoring system that creates cryptographic baselines of important files and detects unauthorized modifications, deletions, and new file additions in real-time.

## Features

### 🔐 Cryptographic File Hashing
- SHA-256 hashing for tamper-evident file fingerprinting
- Chunk-based reading for efficient large file handling
- File metadata tracking (size, modification time)

### 📸 Baseline Management
- Create baselines of entire directories
- Store baselines securely in JSON format
- Load and compare against existing baselines
- View detailed baseline information

### 🚨 Change Detection
- **Modified Files** - Detects content changes via hash comparison
- **Deleted Files** - Alerts when monitored files go missing
- **New Files** - Flags unexpected files added to monitored directories
- **Size Changes** - Catches metadata-only modifications

### ⏱️ Real-Time Monitoring
- Continuous monitoring with configurable intervals
- Instant alerts when changes are detected
- Clean Ctrl+C interrupt handling

### 📊 Reporting
- Severity classification (HIGH, MEDIUM)
- Detailed change descriptions with evidence
- Export alerts to JSON reports
- Timestamped report files

## Installation

### Prerequisites
- Python 3.7 or higher
- No external dependencies required!

### Setup

1. Clone this repository:
```bash
git clone https://github.com/takudzwa777/file-integrity-monitor.git
cd file-integrity-monitor
```

2. Run the monitor:
```bash
python main.py
```

## Usage

### Interactive Menu

```
===========================================================
       FILE INTEGRITY MONITOR
===========================================================

1. Create New Baseline
2. Check File Integrity
3. Start Real-Time Monitoring
4. View Current Baseline Info
5. Exit
```

### Example: Creating a Baseline

```bash
Select option (1-5): 1

--- Create New Baseline ---
Enter directories to monitor (one per line):
Press Enter twice when done:

Directory path: C:\important_files
  ✓ Added: C:\important_files
Directory path: 

Baseline filename (default: baseline.json): 

[+] Creating file integrity baseline...
  [+] Scanning: C:\important_files
  ✓ Hashed: C:\important_files\config.txt

✓ Baseline created successfully!
  Files monitored: 24
  Saved to: baseline.json
```

### Example: Integrity Check Results

```bash
FILE INTEGRITY CHECK RESULTS
===========================================================
Files checked: 24
Alerts found: 3
Check time: 2026-01-27T14:30:22

⚠️  CHANGES DETECTED:

🔴 MODIFIED FILES (1):
  File: C:\important_files\config.txt
  Original hash: a1b2c3d4e5f6789...
  Current hash:  x9y8z7w6v5u4321...

🔴 DELETED FILES (1):
  File: C:\important_files\index.html

🟡 NEW FILES (1):
  File: C:\important_files\suspicious_file.txt
```

### Example: Real-Time Monitoring

```bash
Select option (1-5): 3
Baseline file (default: baseline.json): 
Check interval in seconds (default: 30): 10

===========================================================
REAL-TIME FILE MONITORING STARTED
===========================================================
Checking every 10 seconds
Press Ctrl+C to stop

[14:30:22] Running check #1...
✓ Check #1 complete - All files intact
Next check in 10 seconds... (Ctrl+C to stop)

[14:30:32] Running check #2...
🚨 ALERT! 1 changes detected!
```

## Technical Details

### SHA-256 Hashing

SHA-256 produces a unique 256-bit fingerprint of any file:
- Any change to even a single byte changes the hash completely
- Computationally impossible to reverse (one-way function)
- Industry standard for file integrity verification

### Baseline Format

Baselines are stored as JSON:
```json
{
    "created": "2026-01-27T14:30:22",
    "files": {
        "C:\\important_files\\config.txt": {
            "hash": "a1b2c3d4e5f6...",
            "size": 1024,
            "last_modified": "2026-01-27T10:00:00"
        }
    }
}
```

### Detection Logic

1. **Modified:** `current_hash != original_hash`
2. **Deleted:** `not os.path.exists(filepath)`
3. **New File:** `filepath not in baseline_files`
4. **Size Changed:** `current_size != original_size`

## Real-World Applications

### What This Tool Protects Against

**Malware Detection:**
- Ransomware modifying system files
- Trojans replacing legitimate executables
- Rootkits hiding in system directories

**Web Security:**
- Attackers defacing websites
- Backdoor shells being uploaded
- Configuration file tampering

**Insider Threats:**
- Unauthorized configuration changes
- Data exfiltration attempts
- Policy violations

### Industries That Use FIM
- Banking and finance (PCI DSS compliance)
- Healthcare (HIPAA compliance)
- Government (security clearance systems)
- E-commerce (protecting customer data)

## Project Structure

```
file-integrity-monitor/
├── file_monitor.py     # Core hashing and detection functions
├── main.py            # Interactive menu interface
├── requirements.txt   # Dependencies (none required!)
├── README.md         # This file
├── LICENSE           # MIT License
└── .gitignore       # Git ignore rules
```

### Core Functions

**file_monitor.py:**
- `hash_file(filepath)` - SHA-256 hash single file
- `create_baseline(directories, output_file)` - Create file baseline
- `load_baseline(baseline_file)` - Load existing baseline
- `check_integrity(baseline_file)` - Compare files vs baseline
- `display_integrity_results(results)` - Format and show results
- `monitor_realtime(baseline_file, interval)` - Continuous monitoring

## Compliance Standards

This tool helps meet requirements for:
- **PCI DSS** - Requirement 11.5 (File Integrity Monitoring)
- **HIPAA** - Security Rule (Audit Controls)
- **SOX** - IT General Controls
- **ISO 27001** - Asset Management

## Learning Outcomes

Building this project taught me:
- **Cryptographic Hashing** - SHA-256 for tamper detection
- **File System Operations** - Python os module for directory traversal
- **Baseline Comparison** - Change detection algorithms
- **Real-Time Monitoring** - Continuous security checking
- **JSON Data Storage** - Persisting security baselines
- **Security Compliance** - How FIM meets regulatory requirements
- **Threat Detection** - Identifying unauthorized changes

## Future Enhancements

- [ ] Email/SMS alerts for critical changes
- [ ] Windows Registry monitoring
- [ ] Scheduled automatic checks
- [ ] Web dashboard for monitoring status
- [ ] Multiple baseline profiles
- [ ] Whitelist trusted changes
- [ ] Integration with SIEM systems
- [ ] Digital signatures for baseline files
- [ ] Cloud backup for baselines
- [ ] Automated response (quarantine modified files)

## Recommended Use

### Files to Monitor
- Configuration files (config.php, .env, settings.py)
- Web server files (index.html, main application files)
- System files (hosts file, SSH keys)
- Database configuration (database.yml, db.config)
- Authentication files (password hashes, certificates)

### Files to Exclude
- Log files (constantly changing)
- Cache files (frequently updated)
- Temporary files (created/deleted regularly)
- Database files (use database-specific tools instead)

## Troubleshooting

**"Permission denied" errors:**
- Run as administrator for system directories
- Avoid monitoring system-protected folders
- Use user-accessible directories for testing

**"Baseline file not found":**
- Create a baseline first (option 1)
- Verify baseline.json exists in current directory
- Check file path if using custom baseline name

**Too many false positives:**
- Exclude frequently changing files
- Increase check interval for dynamic directories
- Use specific file paths instead of entire directories

## Contributing

Suggestions welcome:
- Add new detection methods
- Improve performance for large directories
- Add support for new platforms
- Enhance reporting capabilities

## License

MIT License - see LICENSE file for details.

## Acknowledgments

- Inspired by tools like Tripwire, AIDE, and Samhain
- Built as part of a cybersecurity learning journey
- SHA-256 implementation via Python's hashlib module

## Author

**Takudzwa**
- GitHub: [@takudzwa777](https://github.com/takudzwa777)

---

**Important:** Always store your baseline files securely and separately from the files being monitored. A compromised baseline defeats the purpose of integrity monitoring!