from file_monitor import *

def print_menu():
    print("\n" + "=" * 60)
    print("       FILE INTEGRITY MONITOR")
    print("=" * 60)
    print("\n1. Create New Baseline")
    print("2. Check File Integrity")
    print("3. Start Real-Time Monitoring")
    print("4. View Current Baseline Info")
    print("5. Exit")
    print("\n" + "=" * 60)

def create_baseline_menu():
    """Handle baseline creation"""
    print("\n--- Create New Baseline ---")
    print("Enter directories to monitor (one per line)")
    print("Press Enter twice when done:\n")
    
    directories = []
    while True:
        directory = input("Directory path: ").strip()
        if not directory:
            break
        if os.path.exists(directory):
            directories.append(directory)
            print(f"  ✓ Added: {directory}")
        else:
            print(f"  ✗ Directory not found: {directory}")
    
    if not directories:
        print("\n✗ No valid directories entered")
        return
    
    baseline_file = input("\nBaseline filename (default: baseline.json): ").strip()
    if not baseline_file:
        baseline_file = "baseline.json"
    
    # Warn if baseline exists
    if os.path.exists(baseline_file):
        confirm = input(f"\n⚠️  {baseline_file} already exists. Overwrite? (y/N): ").strip().lower()
        if confirm != 'y':
            print("Cancelled.")
            return
    
    result = create_baseline(directories, baseline_file)
    
    if result["success"]:
        print(f"\n✓ Baseline created successfully!")
        print(f"  Files monitored: {result['total_files']}")
        print(f"  Saved to: {result['output_file']}")
    else:
        print(f"\n✗ Failed: {result['error']}")

def check_integrity_menu():
    """Handle integrity checking"""
    print("\n--- Check File Integrity ---")
    
    baseline_file = input("Baseline file (default: baseline.json): ").strip()
    if not baseline_file:
        baseline_file = "baseline.json"
    
    if not os.path.exists(baseline_file):
        print(f"\n✗ Baseline file not found: {baseline_file}")
        print("Create a baseline first (option 1)")
        return
    
    results = check_integrity(baseline_file)
    
    if results:
        display_integrity_results(results)
        
        # Save report option
        if results['alerts_found'] > 0:
            save = input("\nSave alert report? (y/N): ").strip().lower()
            if save == 'y':
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                report_file = f"integrity_report_{timestamp}.json"
                
                try:
                    with open(report_file, 'w') as f:
                        json.dump(results, f, indent=4, default=str)
                    print(f"✓ Report saved to {report_file}")
                except Exception as e:
                    print(f"✗ Failed to save: {str(e)}")

def realtime_monitor_menu():
    """Handle real-time monitoring"""
    print("\n--- Real-Time Monitoring ---")
    
    baseline_file = input("Baseline file (default: baseline.json): ").strip()
    if not baseline_file:
        baseline_file = "baseline.json"
    
    if not os.path.exists(baseline_file):
        print(f"\n✗ Baseline file not found: {baseline_file}")
        print("Create a baseline first (option 1)")
        return
    
    try:
        interval = int(input("Check interval in seconds (default: 30): ").strip() or "30")
    except ValueError:
        interval = 30
    
    monitor_realtime(baseline_file, interval)

def view_baseline_menu():
    """View current baseline information"""
    print("\n--- Baseline Information ---")
    
    baseline_file = input("Baseline file (default: baseline.json): ").strip()
    if not baseline_file:
        baseline_file = "baseline.json"
    
    result = load_baseline(baseline_file)
    
    if not result["success"]:
        print(f"\n✗ {result['error']}")
        return
    
    baseline = result["baseline"]
    files = baseline.get("files", {})
    
    print(f"\n{'=' * 60}")
    print("BASELINE INFORMATION")
    print(f"{'=' * 60}")
    print(f"Created: {result['created']}")
    print(f"Total files monitored: {result['total_files']}")
    
    # Group files by directory
    dirs = {}
    for filepath in files.keys():
        directory = os.path.dirname(filepath)
        if directory not in dirs:
            dirs[directory] = []
        dirs[directory].append(filepath)
    
    print(f"\nMonitored Directories:")
    for directory, dir_files in dirs.items():
        print(f"\n  📁 {directory} ({len(dir_files)} files)")
        for filepath in dir_files[:5]:  # Show first 5 files
            filename = os.path.basename(filepath)
            file_info = files[filepath]
            print(f"    • {filename} ({file_info['size']} bytes)")
        if len(dir_files) > 5:
            print(f"    ... and {len(dir_files) - 5} more files")
    
    print(f"\n{'=' * 60}")

def main():
    """Main application loop"""
    print("\n" + "=" * 60)
    print("   FILE INTEGRITY MONITOR & ALERT SYSTEM")
    print("   Detect unauthorized file changes instantly")
    print("=" * 60)
    
    while True:
        print_menu()
        choice = input("\nSelect option (1-5): ").strip()
        
        if choice == '1':
            create_baseline_menu()
        elif choice == '2':
            check_integrity_menu()
        elif choice == '3':
            realtime_monitor_menu()
        elif choice == '4':
            view_baseline_menu()
        elif choice == '5':
            print("\nThank you for using File Integrity Monitor!")
            print("Keep your files safe! 🔒\n")
            break
        else:
            print("\n✗ Invalid option. Please choose 1-5.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()