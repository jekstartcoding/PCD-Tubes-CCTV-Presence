#!/usr/bin/env python3
"""
Enhanced CSV Manager for Attendance System
Handles attendance records, statistics, and exports
"""

import pandas as pd
import csv
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict
import json

class CSVManager:
    """Enhanced CSV manager with statistics and export capabilities"""
    
    def __init__(self, attendance_file="logs/attendance.csv", 
                 people_file="logs/people.csv"):
        # Get project root directory (parent of src folder)
        project_root = Path(__file__).parent.parent
        
        # New structure paths (PRIMARY) - use absolute paths
        self.logs_dir = project_root / "logs"
        self.attendance_daily_dir = self.logs_dir / "attendance_daily"
        self.attendance_images_dir = self.logs_dir / "attendance_images"
        
        # Legacy files (NOT USED - kept for backward compatibility only)
        self.attendance_file = project_root / Path(attendance_file)
        self.people_file = project_root / Path(people_file)
        
        # Ensure directories exist
        self.attendance_daily_dir.mkdir(parents=True, exist_ok=True)
        self.attendance_images_dir.mkdir(parents=True, exist_ok=True)
        
        # No need to init legacy files - we don't use them anymore
        # self._init_files()  # DISABLED
    
    def _init_files(self):
        """Initialize CSV files if they don't exist - DEPRECATED"""
        # Legacy function - no longer used with new structure
        # New structure creates CSV files automatically when recording attendance
        pass
    
    # ==================== ATTENDANCE OPERATIONS (NEW STRUCTURE) ====================
    # All functions below read from logs/attendance_daily/ and logs/attendance_images/
    
    def add_attendance(self, name, confidence=0.0, status="Present"):
        """
        DEPRECATED - Use web dashboard API /api/attendance/record instead
        This function is kept for backward compatibility only
        """
        print("⚠️  Warning: add_attendance() is deprecated. Use web dashboard API instead.")
        pass
    
    def get_today_attendance(self):
        """Get today's attendance records from new structure"""
        today = datetime.now().strftime("%Y%m%d")
        csv_file = self.attendance_daily_dir / f"attendance_{today}.csv"
        
        if not csv_file.exists():
            return []
        
        try:
            # Try multiple encodings to handle different file formats
            encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
            df = None
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(csv_file, encoding=encoding)
                    break
                except UnicodeDecodeError:
                    continue
            
            if df is None or df.empty:
                return []
            
            # Convert to list of dicts with proper format
            records = []
            for _, row in df.iterrows():
                records.append({
                    'timestamp': row['timestamp'],
                    'name': row['name'],
                    'image_path': row['image_path'],
                    'status': 'present'  # Default status
                })
            
            return records
        except Exception as e:
            print(f"Error reading today's attendance: {e}")
            return []
    
    def get_attendance_by_date_range(self, start_date, end_date):
        """
        Get attendance records within date range from new structure
        
        Args:
            start_date: Start date (datetime or string 'YYYY-MM-DD')
            end_date: End date (datetime or string 'YYYY-MM-DD')
        """
        if isinstance(start_date, str):
            start_date = datetime.strptime(start_date, '%Y-%m-%d')
        if isinstance(end_date, str):
            end_date = datetime.strptime(end_date, '%Y-%m-%d')
        
        all_records = []
        current_date = start_date
        
        while current_date <= end_date:
            date_str = current_date.strftime("%Y%m%d")
            csv_file = self.attendance_daily_dir / f"attendance_{date_str}.csv"
            
            if csv_file.exists():
                try:
                    # Try multiple encodings
                    encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
                    df = None
                    
                    for encoding in encodings:
                        try:
                            df = pd.read_csv(csv_file, encoding=encoding)
                            break
                        except UnicodeDecodeError:
                            continue
                    
                    if df is not None and not df.empty:
                        for _, row in df.iterrows():
                            all_records.append({
                                'timestamp': row['timestamp'],
                                'name': row['name'],
                                'image_path': row['image_path'],
                                'status': 'present'
                            })
                except Exception as e:
                    print(f"Error reading {csv_file}: {e}")
            
            current_date += timedelta(days=1)
        
        return all_records
    
    def get_attendance_by_person(self, name, days=30):
        """Get all attendance records for a specific person"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days-1)
        
        all_records = self.get_attendance_by_date_range(
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d')
        )
        
        # Filter by person name
        person_records = [r for r in all_records if r['name'] == name]
        return person_records
    
    # ==================== STATISTICS ====================
    
    def get_today_summary(self):
        """Get summary statistics for today"""
        today_records = self.get_today_attendance()
        all_people = self.get_all_people()
        
        total_registered = len(all_people)
        
        # Count unique people present today
        unique_names = set()
        late_count = 0
        
        for record in today_records:
            unique_names.add(record['name'])
            
            # Check if late (after 08:30)
            try:
                timestamp = datetime.strptime(record['timestamp'], "%Y-%m-%d %H:%M:%S")
                if timestamp.time() > datetime.strptime('08:30:00', '%H:%M:%S').time():
                    late_count += 1
            except:
                pass
        
        present_today = len(unique_names)
        absent_today = total_registered - present_today
        
        return {
            'total_registered': total_registered,
            'present': present_today,
            'absent': absent_today,
            'late': late_count,
            'on_time': present_today - late_count
        }
    
    def get_weekly_attendance(self):
        """Get attendance statistics for the past 7 days"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=6)
        
        records = self.get_attendance_by_date_range(
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d')
        )
        
        all_people = self.get_all_people()
        total_registered = len(all_people)
        
        # Group by date
        daily_counts = defaultdict(set)
        for record in records:
            try:
                timestamp = datetime.strptime(record['timestamp'], "%Y-%m-%d %H:%M:%S")
                date_str = timestamp.strftime('%Y-%m-%d')
                daily_counts[date_str].add(record['name'])
            except:
                pass
        
        # Fill missing dates
        result = []
        current = start_date
        
        while current <= end_date:
            date_str = current.strftime('%Y-%m-%d')
            count = len(daily_counts.get(date_str, set()))
            percentage = (count / total_registered * 100) if total_registered > 0 else 0
            
            result.append({
                'date': date_str,
                'day': current.strftime('%a'),
                'count': count,
                'percentage': round(percentage, 1)
            })
            
            current += timedelta(days=1)
        
        return result
    
    def get_person_statistics(self, name, days=30):
        """Get attendance statistics for a specific person"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days-1)
        
        records = self.get_attendance_by_person(name, days)
        
        if not records:
            return {
                'name': name,
                'total_days': days,
                'present_days': 0,
                'attendance_rate': 0,
                'on_time_rate': 0
            }
        
        # Count unique days present
        unique_dates = set()
        on_time_count = 0
        
        for record in records:
            try:
                timestamp = datetime.strptime(record['timestamp'], "%Y-%m-%d %H:%M:%S")
                date_str = timestamp.date().isoformat()
                unique_dates.add(date_str)
                
                # Count on-time (before 08:30)
                if timestamp.time() <= datetime.strptime('08:30:00', '%H:%M:%S').time():
                    on_time_count += 1
            except:
                pass
        
        present_days = len(unique_dates)
        
        return {
            'name': name,
            'total_days': days,
            'present_days': present_days,
            'attendance_rate': round(present_days / days * 100, 1),
            'on_time_rate': round(on_time_count / present_days * 100, 1) if present_days > 0 else 0
        }
    
    def get_top_performers(self, days=30, limit=10):
        """Get top performers by attendance rate"""
        all_people = self.get_all_people()
        
        performers = []
        for person in all_people:
            stats = self.get_person_statistics(person['name'], days)
            performers.append(stats)
        
        # Sort by attendance rate
        performers.sort(key=lambda x: x['attendance_rate'], reverse=True)
        
        return performers[:limit]
    
    # ==================== PEOPLE MANAGEMENT (NEW STRUCTURE) ====================
    # Reads from dataset/ folder instead of legacy people.csv
    
    def register_person(self, name, photo_count=0, encoding_count=0, notes=""):
        """
        DEPRECATED - People are registered by adding folder to dataset/
        This function is kept for backward compatibility only
        """
        print(f"⚠️  Warning: register_person() is deprecated. Add photos to dataset/{name}/ instead.")
        return False
    
    def update_person_last_seen(self, name, timestamp):
        """
        DEPRECATED - Last seen info is now in attendance CSV
        This function is kept for backward compatibility only
        """
        pass
    
    def get_all_people(self):
        """Get all registered people from dataset folder"""
        # Use absolute path from project root
        project_root = Path(__file__).parent.parent
        dataset_dir = project_root / "dataset"
        
        if not dataset_dir.exists():
            return []
        
        people = []
        for person_dir in dataset_dir.iterdir():
            if person_dir.is_dir():
                people.append({
                    'name': person_dir.name,
                    'registered_date': '',
                    'photo_count': len(list(person_dir.glob('*.jpg'))) + len(list(person_dir.glob('*.png'))),
                    'last_seen': ''
                })
        
        return people
    
    def get_person_info(self, name):
        """Get information about a specific person"""
        all_people = self.get_all_people()
        
        for person in all_people:
            if person['name'] == name:
                # Get attendance count from images folder
                user_image_dir = self.attendance_images_dir / name
                attendance_count = 0
                
                if user_image_dir.exists():
                    attendance_count = len(list(user_image_dir.glob('*.jpg')))
                
                person['attendance_count'] = attendance_count
                return person
        
        return None
    
    # ==================== EXPORT (UPDATED FOR NEW STRUCTURE) ====================
    
    def export_to_excel(self, output_file=None, date_range=None):
        """
        Export attendance to Excel with multiple sheets from NEW structure
        
        Args:
            output_file: Output file path (default: attendance_export_YYYYMMDD.xlsx)
            date_range: Tuple of (start_date, end_date) or None for all
        """
        if output_file is None:
            output_file = f"attendance_export_{datetime.now().strftime('%Y%m%d')}.xlsx"
        
        # Read attendance data from NEW structure
        if date_range:
            df_attendance = pd.DataFrame(self.get_attendance_by_date_range(date_range[0], date_range[1]))
        else:
            # Get last 30 days
            end_date = datetime.now()
            start_date = end_date - timedelta(days=30)
            df_attendance = pd.DataFrame(self.get_attendance_by_date_range(
                start_date.strftime('%Y-%m-%d'),
                end_date.strftime('%Y-%m-%d')
            ))
        
        # Get people data from dataset
        people = self.get_all_people()
        df_people = pd.DataFrame(people)
        
        # Create Excel writer
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            # Sheet 1: Attendance Records
            if not df_attendance.empty:
                df_attendance.to_excel(writer, sheet_name='Attendance', index=False)
            
            # Sheet 2: People Registry
            if not df_people.empty:
                df_people.to_excel(writer, sheet_name='People', index=False)
            
            # Sheet 3: Summary Statistics
            summary = self.get_today_summary()
            df_summary = pd.DataFrame([summary])
            df_summary.to_excel(writer, sheet_name='Summary', index=False)
            
            # Sheet 4: Top Performers
            performers = self.get_top_performers(days=30)
            if performers:
                df_performers = pd.DataFrame(performers)
                df_performers.to_excel(writer, sheet_name='Top Performers', index=False)
        
        print(f"✓ Exported to {output_file}")
        return output_file
    
    def export_daily_report(self, date=None):
        """Export daily attendance report from NEW structure"""
        if date is None:
            date = datetime.now().date()
        elif isinstance(date, str):
            date = datetime.strptime(date, '%Y-%m-%d').date()
        
        output_file = f"daily_report_{date.strftime('%Y%m%d')}.xlsx"
        
        start_datetime = datetime.combine(date, datetime.min.time())
        end_datetime = datetime.combine(date, datetime.max.time())
        
        return self.export_to_excel(output_file, (start_datetime, end_datetime))
    
    # ==================== UTILITY ====================
    
    def get_recent_records(self, limit=10):
        """Get most recent attendance records from new structure"""
        all_records = []
        
        # Get last 7 days of CSV files
        for i in range(7):
            date = datetime.now() - timedelta(days=i)
            date_str = date.strftime("%Y%m%d")
            csv_file = self.attendance_daily_dir / f"attendance_{date_str}.csv"
            
            if csv_file.exists():
                try:
                    # Try multiple encodings
                    encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
                    df = None
                    
                    for encoding in encodings:
                        try:
                            df = pd.read_csv(csv_file, encoding=encoding)
                            break
                        except UnicodeDecodeError:
                            continue
                    
                    if df is not None and not df.empty:
                        for _, row in df.iterrows():
                            all_records.append({
                                'timestamp': row['timestamp'],
                                'name': row['name'],
                                'image_path': row['image_path'],
                                'status': 'present'
                            })
                except Exception as e:
                    print(f"Error reading {csv_file}: {e}")
        
        # Sort by timestamp descending
        all_records.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return all_records[:limit]
    
    def clear_old_records(self, days_to_keep=90):
        """
        Clear attendance records older than specified days from NEW structure
        Removes old daily CSV files and their associated images
        """
        removed_files = 0
        removed_images = 0
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        
        # Remove old CSV files
        if self.attendance_daily_dir.exists():
            for csv_file in self.attendance_daily_dir.glob('attendance_*.csv'):
                try:
                    # Extract date from filename (attendance_YYYYMMDD.csv)
                    date_str = csv_file.stem.split('_')[1]  # Get YYYYMMDD part
                    file_date = datetime.strptime(date_str, '%Y%m%d')
                    
                    if file_date < cutoff_date:
                        csv_file.unlink()
                        removed_files += 1
                        print(f"✓ Removed old CSV: {csv_file.name}")
                except Exception as e:
                    print(f"⚠️  Error processing {csv_file}: {e}")
        
        # Remove old images (optional - based on CSV removal)
        # You can uncomment if you want to remove old images too
        # if self.attendance_images_dir.exists():
        #     for user_dir in self.attendance_images_dir.iterdir():
        #         if user_dir.is_dir():
        #             for img_file in user_dir.glob('*.jpg'):
        #                 # Extract date from filename (username_YYYYMMDD_HHMMSS.jpg)
        #                 try:
        #                     parts = img_file.stem.split('_')
        #                     date_str = parts[-2]  # YYYYMMDD
        #                     file_date = datetime.strptime(date_str, '%Y%m%d')
        #                     if file_date < cutoff_date:
        #                         img_file.unlink()
        #                         removed_images += 1
        #                 except:
        #                     pass
        
        print(f"✓ Removed {removed_files} old CSV files (older than {days_to_keep} days)")
        return removed_files

# Example usage
if __name__ == "__main__":
    manager = CSVManager()
    
    # Test operations
    print("CSV Manager Test - NEW STRUCTURE")
    print("="*50)
    print("Reading from:")
    print(f"  - logs/attendance_daily/")
    print(f"  - logs/attendance_images/")
    print(f"  - dataset/ (for people)")
    print("="*50)
    
    # Get today's summary
    summary = manager.get_today_summary()
    print("\nToday's Summary:")
    print(f"  Total Registered: {summary['total_registered']}")
    print(f"  Present: {summary['present']}")
    print(f"  Absent: {summary['absent']}")
    
    # Get recent records
    recent = manager.get_recent_records(5)
    print(f"\nRecent Records ({len(recent)}):")
    for record in recent:
        print(f"  {record['timestamp']} - {record['name']}")
    
    # Get all people
    people = manager.get_all_people()
    print(f"\nRegistered People ({len(people)}):")
    for person in people[:5]:  # Show first 5
        print(f"  {person['name']} ({person['photo_count']} photos)")
