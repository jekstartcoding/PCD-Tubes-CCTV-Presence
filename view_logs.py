"""
Log Viewer untuk CCTV Monitoring
Analyze dan tampilkan log dari monitoring session
"""
import json
import os
import sys
from datetime import datetime
from collections import Counter
import glob


def list_available_logs():
    """List all available log files"""
    log_files = glob.glob("logs/cctv_monitor_*.json")
    
    if not log_files:
        print("❌ No log files found in logs/ directory")
        return []
    
    print("\n📁 Available Log Files:")
    print("=" * 70)
    
    logs_info = []
    for i, log_file in enumerate(sorted(log_files, reverse=True), 1):
        try:
            with open(log_file, 'r') as f:
                data = json.load(f)
            
            session_id = data.get('session_id', 'unknown')
            start_time = data.get('start_time', 'unknown')
            total_detections = data.get('total_detections', 0)
            unique_persons = data.get('unique_persons', 0)
            
            if start_time != 'unknown':
                dt = datetime.fromisoformat(start_time)
                start_time = dt.strftime('%Y-%m-%d %H:%M:%S')
            
            print(f"{i}. {session_id}")
            print(f"   Time: {start_time}")
            print(f"   Detections: {total_detections} | Persons: {unique_persons}")
            print()
            
            logs_info.append({
                'number': i,
                'file': log_file,
                'data': data
            })
        
        except Exception as e:
            print(f"{i}. {log_file} (Error loading: {e})")
    
    print("=" * 70)
    return logs_info


def view_log_summary(log_data):
    """Display summary of a log file"""
    print("\n" + "=" * 70)
    print("📊 MONITORING SESSION SUMMARY")
    print("=" * 70)
    
    session_id = log_data.get('session_id', 'unknown')
    start_time = log_data.get('start_time')
    end_time = log_data.get('end_time')
    duration = log_data.get('duration_seconds', 0)
    total_frames = log_data.get('total_frames', 0)
    total_detections = log_data.get('total_detections', 0)
    unique_persons = log_data.get('unique_persons', 0)
    unknown_detections = log_data.get('unknown_detections', 0)
    
    print(f"\n📅 Session Information:")
    print(f"   Session ID: {session_id}")
    
    if start_time:
        dt = datetime.fromisoformat(start_time)
        print(f"   Start: {dt.strftime('%Y-%m-%d %H:%M:%S')}")
    
    if end_time:
        dt = datetime.fromisoformat(end_time)
        print(f"   End: {dt.strftime('%Y-%m-%d %H:%M:%S')}")
    
    hours = int(duration // 3600)
    minutes = int((duration % 3600) // 60)
    seconds = int(duration % 60)
    print(f"   Duration: {hours}h {minutes}m {seconds}s")
    
    print(f"\n📊 Statistics:")
    print(f"   Total Frames: {total_frames:,}")
    print(f"   Total Detections: {total_detections}")
    print(f"   Unique Persons: {unique_persons}")
    print(f"   Unknown Detections: {unknown_detections}")
    
    if total_frames > 0:
        detection_rate = (total_detections / total_frames) * 100
        print(f"   Detection Rate: {detection_rate:.2f}%")


def view_person_details(log_data):
    """Display detailed person information"""
    person_summary = log_data.get('person_summary', {})
    
    if not person_summary:
        print("\n❌ No persons detected in this session")
        return
    
    print("\n" + "=" * 70)
    print("👥 DETECTED PERSONS")
    print("=" * 70)
    
    # Sort by visit count
    sorted_persons = sorted(
        person_summary.items(),
        key=lambda x: x[1]['visit_count'],
        reverse=True
    )
    
    for name, info in sorted_persons:
        visit_count = info['visit_count']
        first_seen = info.get('first_seen')
        last_seen = info.get('last_seen')
        visits = info.get('visits', [])
        
        print(f"\n🔹 {name}")
        print(f"   Times detected: {visit_count}")
        
        if visits:
            confidences = [v['confidence'] for v in visits]
            avg_conf = sum(confidences) / len(confidences)
            max_conf = max(confidences)
            min_conf = min(confidences)
            print(f"   Confidence: avg={avg_conf:.2f}, max={max_conf:.2f}, min={min_conf:.2f}")
        
        if first_seen:
            dt = datetime.fromisoformat(first_seen)
            print(f"   First seen: {dt.strftime('%Y-%m-%d %H:%M:%S')}")
        
        if last_seen:
            dt = datetime.fromisoformat(last_seen)
            print(f"   Last seen: {dt.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Calculate time spent (rough estimate)
        if first_seen and last_seen:
            first_dt = datetime.fromisoformat(first_seen)
            last_dt = datetime.fromisoformat(last_seen)
            time_span = last_dt - first_dt
            print(f"   Time span: {time_span}")


def view_timeline(log_data, limit=20):
    """Display detection timeline"""
    detections = log_data.get('detections', [])
    
    if not detections:
        print("\n❌ No detections in this session")
        return
    
    print("\n" + "=" * 70)
    print(f"📅 DETECTION TIMELINE (Last {min(limit, len(detections))} detections)")
    print("=" * 70)
    
    for detection in detections[-limit:]:
        timestamp = detection.get('timestamp')
        status = detection.get('status')
        name = detection.get('name', 'unknown')
        confidence = detection.get('confidence', 0.0)
        frame = detection.get('frame', 0)
        
        if timestamp:
            dt = datetime.fromisoformat(timestamp)
            time_str = dt.strftime('%H:%M:%S')
        else:
            time_str = 'unknown'
        
        if status == 'recognized':
            icon = "✅"
            text = f"{name} (conf: {confidence:.2f})"
        else:
            icon = "❓"
            text = "Unknown person"
        
        print(f"{icon} [{time_str}] Frame {frame:6d}: {text}")


def view_statistics(log_data):
    """Display detailed statistics"""
    detections = log_data.get('detections', [])
    
    if not detections:
        print("\n❌ No detections to analyze")
        return
    
    print("\n" + "=" * 70)
    print("📈 DETAILED STATISTICS")
    print("=" * 70)
    
    # Detection by status
    status_counter = Counter(d['status'] for d in detections)
    
    print("\n📊 Detection by Status:")
    for status, count in status_counter.items():
        percentage = (count / len(detections)) * 100
        print(f"   {status}: {count} ({percentage:.1f}%)")
    
    # Detection by person
    recognized = [d for d in detections if d['status'] == 'recognized']
    
    if recognized:
        person_counter = Counter(d['name'] for d in recognized)
        
        print("\n👥 Detection by Person:")
        for name, count in person_counter.most_common():
            percentage = (count / len(recognized)) * 100
            print(f"   {name}: {count} ({percentage:.1f}%)")
    
    # Confidence statistics
    confidences = [d['confidence'] for d in recognized if d['confidence'] > 0]
    
    if confidences:
        avg_conf = sum(confidences) / len(confidences)
        max_conf = max(confidences)
        min_conf = min(confidences)
        
        print("\n🎯 Confidence Statistics:")
        print(f"   Average: {avg_conf:.4f}")
        print(f"   Maximum: {max_conf:.4f}")
        print(f"   Minimum: {min_conf:.4f}")
        
        # Confidence ranges
        high = sum(1 for c in confidences if c >= 0.8)
        medium = sum(1 for c in confidences if 0.6 <= c < 0.8)
        low = sum(1 for c in confidences if c < 0.6)
        
        print(f"\n   High (≥0.8): {high} ({high/len(confidences)*100:.1f}%)")
        print(f"   Medium (0.6-0.8): {medium} ({medium/len(confidences)*100:.1f}%)")
        print(f"   Low (<0.6): {low} ({low/len(confidences)*100:.1f}%)")
    
    # Time distribution (hourly)
    if detections and detections[0].get('timestamp'):
        hourly_counter = Counter()
        
        for detection in detections:
            timestamp = detection.get('timestamp')
            if timestamp:
                dt = datetime.fromisoformat(timestamp)
                hour = dt.hour
                hourly_counter[hour] += 1
        
        print("\n🕐 Detection by Hour:")
        for hour in sorted(hourly_counter.keys()):
            count = hourly_counter[hour]
            bar = "█" * (count // 2)  # Simple bar chart
            print(f"   {hour:02d}:00 | {bar} {count}")


def export_attendance(log_data, output_file=None):
    """Export attendance summary"""
    person_summary = log_data.get('person_summary', {})
    
    if not person_summary:
        print("\n❌ No persons to export")
        return
    
    if not output_file:
        session_id = log_data.get('session_id', 'export')
        output_file = f"logs/attendance_{session_id}.csv"
    
    import csv
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Name', 'First Seen', 'Last Seen', 'Visit Count', 'Avg Confidence'])
        
        for name, info in sorted(person_summary.items()):
            first_seen = info.get('first_seen', '')
            last_seen = info.get('last_seen', '')
            visit_count = info.get('visit_count', 0)
            
            visits = info.get('visits', [])
            if visits:
                avg_conf = sum(v['confidence'] for v in visits) / len(visits)
            else:
                avg_conf = 0.0
            
            writer.writerow([name, first_seen, last_seen, visit_count, f"{avg_conf:.4f}"])
    
    print(f"\n✅ Attendance exported to: {output_file}")


def interactive_viewer():
    """Interactive log viewer"""
    logs_info = list_available_logs()
    
    if not logs_info:
        return
    
    while True:
        choice = input("\nEnter log number to view (or 'q' to quit): ").strip()
        
        if choice.lower() == 'q':
            break
        
        try:
            log_num = int(choice)
            selected = next((log for log in logs_info if log['number'] == log_num), None)
            
            if not selected:
                print("❌ Invalid log number")
                continue
            
            log_data = selected['data']
            
            # Sub-menu
            while True:
                print("\n" + "=" * 70)
                print("📊 LOG VIEWER")
                print("=" * 70)
                print("1. View Summary")
                print("2. View Person Details")
                print("3. View Timeline")
                print("4. View Statistics")
                print("5. Export Attendance")
                print("6. View All")
                print("7. Back to log selection")
                print("=" * 70)
                
                sub_choice = input("Choose option (1-7): ").strip()
                
                if sub_choice == "1":
                    view_log_summary(log_data)
                elif sub_choice == "2":
                    view_person_details(log_data)
                elif sub_choice == "3":
                    limit = input("Number of entries to show (default 20): ").strip()
                    limit = int(limit) if limit.isdigit() else 20
                    view_timeline(log_data, limit)
                elif sub_choice == "4":
                    view_statistics(log_data)
                elif sub_choice == "5":
                    export_attendance(log_data)
                elif sub_choice == "6":
                    view_log_summary(log_data)
                    view_person_details(log_data)
                    view_statistics(log_data)
                elif sub_choice == "7":
                    break
                else:
                    print("❌ Invalid option")
        
        except ValueError:
            print("❌ Please enter a valid number")
        except Exception as e:
            print(f"❌ Error: {e}")


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='CCTV Monitoring Log Viewer')
    parser.add_argument('log_file', nargs='?', help='Log file to view')
    parser.add_argument('--summary', action='store_true', help='Show summary only')
    parser.add_argument('--persons', action='store_true', help='Show person details')
    parser.add_argument('--timeline', action='store_true', help='Show timeline')
    parser.add_argument('--stats', action='store_true', help='Show statistics')
    parser.add_argument('--export', action='store_true', help='Export attendance')
    parser.add_argument('--all', action='store_true', help='Show all information')
    
    args = parser.parse_args()
    
    if args.log_file:
        # View specific log file
        try:
            with open(args.log_file, 'r') as f:
                log_data = json.load(f)
            
            if args.all or (not args.summary and not args.persons and not args.timeline and not args.stats):
                view_log_summary(log_data)
                view_person_details(log_data)
                view_statistics(log_data)
            else:
                if args.summary:
                    view_log_summary(log_data)
                if args.persons:
                    view_person_details(log_data)
                if args.timeline:
                    view_timeline(log_data)
                if args.stats:
                    view_statistics(log_data)
                if args.export:
                    export_attendance(log_data)
        
        except FileNotFoundError:
            print(f"❌ File not found: {args.log_file}")
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON file: {args.log_file}")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    else:
        # Interactive mode
        print("=" * 70)
        print("📊 CCTV MONITORING LOG VIEWER")
        print("=" * 70)
        interactive_viewer()


if __name__ == "__main__":
    main()
