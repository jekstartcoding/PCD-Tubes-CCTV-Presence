#!/usr/bin/env python3
"""
Attendance logging system
"""

import os
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
import config

class AttendanceLogger:
    def __init__(self):
        self.attendance_file = config.ATTENDANCE_LOG
        self.attended_today = set()
        self.last_attendance = {}
        self._ensure_log_file()
        self._load_today_attendance()
    
    def _ensure_log_file(self):
        """Ensure attendance log file exists with proper headers"""
        log_path = Path(self.attendance_file)
        log_path.parent.mkdir(exist_ok=True)
        
        if not log_path.exists():
            # Create CSV with headers
            df = pd.DataFrame(columns=['timestamp', 'name'])
            df.to_csv(self.attendance_file, index=False)
            print(f"Created attendance log: {self.attendance_file}")
    
    def _load_today_attendance(self):
        """Load today's attendance to avoid duplicates"""
        try:
            if os.path.exists(self.attendance_file):
                df = pd.read_csv(self.attendance_file)
                if not df.empty:
                    today = datetime.now().strftime("%Y-%m-%d")
                    
                    # Filter today's records
                    df['date'] = pd.to_datetime(df['timestamp']).dt.date.astype(str)
                    today_records = df[df['date'] == today]
                    
                    # Store names who already attended today
                    self.attended_today = set(today_records['name'].unique())
                    
                    # Store last attendance time for each person
                    for _, row in today_records.iterrows():
                        name = row['name']
                        timestamp = pd.to_datetime(row['timestamp'])
                        
                        if name not in self.last_attendance or timestamp > self.last_attendance[name]:
                            self.last_attendance[name] = timestamp
                    
                    if self.attended_today:
                        print(f"Today's attendance loaded: {list(self.attended_today)}")
                        
        except Exception as e:
            print(f"Error loading today's attendance: {str(e)}")
    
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
    
    def record_attendance(self, name):
        """
        Record attendance for a person
        Args:
            name: person's name
        Returns:
            bool: True if recorded successfully, False otherwise
        """
        if not self.can_record_attendance(name):
            return False
        
        try:
            timestamp = datetime.now()
            
            # Create new record
            new_record = pd.DataFrame({
                'timestamp': [timestamp.strftime("%Y-%m-%d %H:%M:%S")],
                'name': [name]
            })
            
            # Append to existing CSV
            if os.path.exists(self.attendance_file):
                new_record.to_csv(self.attendance_file, mode='a', header=False, index=False)
            else:
                new_record.to_csv(self.attendance_file, mode='w', header=True, index=False)
            
            # Update internal tracking
            self.attended_today.add(name)
            self.last_attendance[name] = timestamp
            
            print(f"✓ Attendance recorded: {name} at {timestamp.strftime('%H:%M:%S')}")
            return True
            
        except Exception as e:
            print(f"✗ Error recording attendance for {name}: {str(e)}")
            return False
    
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
                
                print(f"✓ Attendance report exported to: {output_file}")
                return output_file
            else:
                print("No attendance data found")
                return None
                
        except Exception as e:
            print(f"✗ Error exporting attendance report: {str(e)}")
            return None
