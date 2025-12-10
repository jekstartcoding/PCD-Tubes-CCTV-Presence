#!/usr/bin/env python3
"""
Attendance logging system
"""

import os
import sys
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path for config import
sys.path.append(str(Path(__file__).parent.parent))
from src import config

class AttendanceLogger:
    def __init__(self):
        # Legacy file (not used anymore)
        self.attendance_file = config.ATTENDANCE_LOG
        
        # NEW structure paths
        self.logs_dir = Path("logs")
        self.attendance_daily_dir = self.logs_dir / "attendance_daily"
        self.attendance_images_dir = self.logs_dir / "attendance_images"
        
        # Ensure directories exist
        self.attendance_daily_dir.mkdir(parents=True, exist_ok=True)
        self.attendance_images_dir.mkdir(parents=True, exist_ok=True)
        
        # Tracking data
        self.attended_today = set()
        self.last_attendance = {}
        
        # Load today's attendance from new structure
        self._load_today_attendance()
    
    def _ensure_log_file(self):
        """DEPRECATED - No longer needed with new structure"""
        pass
    
    def _load_today_attendance(self):
        """Load today's attendance to avoid duplicates - NEW STRUCTURE"""
        try:
            # Read from NEW structure: logs/attendance_daily/attendance_YYYYMMDD.csv
            today = datetime.now().strftime("%Y%m%d")
            today_csv = self.attendance_daily_dir / f"attendance_{today}.csv"
            
            if today_csv.exists():
                # Try multiple encodings to handle different file formats
                encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
                df = None
                
                for encoding in encodings:
                    try:
                        df = pd.read_csv(today_csv, encoding=encoding)
                        break
                    except UnicodeDecodeError:
                        continue
                
                if df is None:
                    print(f"[WARN] Could not read attendance file with any encoding")
                    return
                
                if not df.empty:
                    # Store names who already attended today
                    self.attended_today = set(df['name'].unique())
                    
                    # Store last attendance time for each person
                    for _, row in df.iterrows():
                        name = row['name']
                        timestamp = pd.to_datetime(row['timestamp'])
                        
                        if name not in self.last_attendance or timestamp > self.last_attendance[name]:
                            self.last_attendance[name] = timestamp
                    
                    if self.attended_today:
                        print(f"[OK] Loaded {len(self.attended_today)} attendance records for today")
                        
        except Exception as e:
            print(f"[WARN] Error loading today's attendance: {str(e)}")
            # Continue without loading - attendance will work fine
    
    def can_record_attendance(self, name):
        """
        Check if attendance can be recorded for a person
        Args:
            name: person's name
        Returns:
            bool: True if attendance can be recorded, False otherwise
        """
        # Check if already attended today
        if name in self.attended_today:
            # Check cooldown period
            if name in self.last_attendance:
                time_diff = datetime.now() - self.last_attendance[name]
                if time_diff.total_seconds() < config.ATTENDANCE_COOLDOWN:
                    return False
        
        return True
    
    def is_already_recorded_today(self, name):
        """
        Check if person already recorded today (strict check)
        Args:
            name: person's name
        Returns:
            bool: True if already recorded today, False otherwise
        """
        return name in self.attended_today
    
    def record_attendance(self, name, confidence=0.0, status=None, image_path=None):
        """
        Record attendance for a person to NEW structure
        Args:
            name: person's name
            confidence: recognition confidence (0-1)
            status: attendance status (auto-calculated if None)
            image_path: relative path to attendance image
        Returns:
            dict: {'success': bool, 'message': str, 'data': {}}
        """
        # Strict: Don't allow re-recording same day
        if self.is_already_recorded_today(name):
            return {
                'success': False,
                'message': 'Attendance already recorded today',
                'data': {}
            }
        
        try:
            timestamp = datetime.now()
            date_str = timestamp.strftime('%Y%m%d')
            timestamp_full = timestamp.strftime('%Y-%m-%d %H:%M:%S')
            
            # Auto-calculate status based on operation hours
            if status is None:
                status = self._calculate_status(timestamp)
            
            # Write to NEW structure: logs/attendance_daily/attendance_YYYYMMDD.csv
            daily_csv_file = self.attendance_daily_dir / f"attendance_{date_str}.csv"
            
            # Check if file exists to determine if we need header
            file_exists = daily_csv_file.exists()
            
            # Write to CSV using csv module (more reliable than pandas for append)
            import csv
            with open(daily_csv_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # Write header if file is new
                if not file_exists:
                    writer.writerow(['image_path', 'name', 'timestamp'])
                # Write attendance record
                writer.writerow([image_path or '', name, timestamp_full])
            
            # Update internal tracking
            self.attended_today.add(name)
            self.last_attendance[name] = timestamp
            
            print(f"[OK] Attendance recorded: {name} at {timestamp.strftime('%H:%M:%S')} - {status} ({confidence:.1%})")
            print(f"[OK] Written to: {daily_csv_file}")
            
            return {
                'success': True,
                'message': f'Attendance recorded for {name}',
                'data': {
                    'timestamp': timestamp_full,
                    'status': status,
                    'confidence': confidence
                }
            }
            
        except Exception as e:
            print(f"[ERROR] Error recording attendance for {name}: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'message': f'Error: {str(e)}',
                'data': {}
            }
    
    def _calculate_status(self, timestamp):
        """
        Calculate attendance status based on operation hours
        Args:
            timestamp: datetime object
        Returns:
            str: 'Present', 'Late', or 'Early'
        """
        time_now = timestamp.time()
        
        # Load settings (default if not available)
        try:
            from src.settings import Settings
            settings = Settings()
            start_time = datetime.strptime(settings.get('start_time', '08:00'), '%H:%M').time()
            late_after = datetime.strptime(settings.get('late_after', '08:30'), '%H:%M').time()
        except:
            # Default operation hours
            start_time = datetime.strptime('08:00', '%H:%M').time()
            late_after = datetime.strptime('08:30', '%H:%M').time()
        
        if time_now < start_time:
            return 'Early'
        elif time_now > late_after:
            return 'Late'
        else:
            return 'Present'
    
    def get_today_attendance(self):
        """
        Get today's attendance list
        Returns:
            list: list of names who attended today
        """
        return list(self.attended_today)
    
    def get_attendance_count_today(self):
        """
        Get count of people who attended today
        Returns:
            int: number of people who attended today
        """
        return len(self.attended_today)
    
    def is_attended_today(self, name):
        """
        Check if person already attended today
        Args:
            name: person's name
        Returns:
            bool: True if already attended, False otherwise
        """
        return name in self.attended_today
    
    def get_last_attendance_time(self, name):
        """
        Get last attendance time for a person today
        Args:
            name: person's name
        Returns:
            datetime or None: last attendance time or None if not attended today
        """
        return self.last_attendance.get(name, None)
    
    def export_attendance_report(self, output_file=None):
        """
        Export attendance report
        Args:
            output_file: output file path (optional)
        Returns:
            str: path to exported file
        """
        try:
            if output_file is None:
                today = datetime.now().strftime("%Y-%m-%d")
                output_file = f"logs/attendance_report_{today}.csv"
            
            if os.path.exists(self.attendance_file):
                df = pd.read_csv(self.attendance_file)
                df['date'] = pd.to_datetime(df['timestamp']).dt.date
                df['time'] = pd.to_datetime(df['timestamp']).dt.time
                
                # Reorder columns
                df = df[['date', 'time', 'name', 'timestamp']]
                df.to_csv(output_file, index=False)
                
                print(f"[OK] Attendance report exported to: {output_file}")
                return output_file
            else:
                print("No attendance data found")
                return None
                
        except Exception as e:
            print(f"✗ Error exporting attendance report: {str(e)}")
            return None
