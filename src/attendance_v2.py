#!/usr/bin/env python3
"""
Enhanced Attendance System with Check-In/Check-Out Support
Supports two separate attendance sessions per day
"""

import os
import sys
import pandas as pd
from datetime import datetime, timedelta, time as dt_time
from pathlib import Path
import csv
import json

# Add parent directory to path for config import
sys.path.append(str(Path(__file__).parent.parent))
from src import config

class AttendanceType:
    CHECK_IN = "check_in"
    CHECK_OUT = "check_out"

class AttendanceLoggerV2:
    """
    Enhanced attendance logger with Check-In/Check-Out support
    
    Operation Hours (configurable via settings.json):
    - Check-in: Default 07:00 - 12:00 (Late after 09:00)
    - Check-out: Default 16:00 - 19:00 (No late marking)
    """
    
    def __init__(self, logs_dir=None):
        if logs_dir is None:
            # Use logs/attendance_daily as default directory
            logs_dir = Path("logs") / "attendance_daily"
        
        self.logs_dir = Path(logs_dir)
        self.attendance_daily_dir = self.logs_dir  # Alias for compatibility
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Load session times from settings (use absolute path)
        project_root = Path(__file__).parent.parent
        self.settings_file = project_root / "config" / "settings.json"
        self.load_settings()
        
        # Track today's attendance in memory
        self.attendance_today = {}
        self._load_today_attendance()
    
    def load_settings(self):
        """Load session times from settings file"""
        # Default times
        self.checkin_start = dt_time(7, 0)
        self.checkin_late_after = dt_time(9, 0)
        self.checkin_end = dt_time(12, 0)
        self.checkout_start = dt_time(16, 0)
        self.checkout_end = dt_time(19, 0)
        
        try:
            if self.settings_file.exists():
                with open(self.settings_file, 'r') as f:
                    settings = json.load(f)
                    
                    # Parse check-in times
                    if 'checkin_start' in settings:
                        h, m = map(int, settings['checkin_start'].split(':'))
                        self.checkin_start = dt_time(h, m)
                    
                    if 'checkin_late_after' in settings:
                        h, m = map(int, settings['checkin_late_after'].split(':'))
                        self.checkin_late_after = dt_time(h, m)
                    
                    if 'checkin_end' in settings:
                        h, m = map(int, settings['checkin_end'].split(':'))
                        self.checkin_end = dt_time(h, m)
                    
                    # Parse check-out times
                    if 'checkout_start' in settings:
                        h, m = map(int, settings['checkout_start'].split(':'))
                        self.checkout_start = dt_time(h, m)
                    
                    if 'checkout_end' in settings:
                        h, m = map(int, settings['checkout_end'].split(':'))
                        self.checkout_end = dt_time(h, m)
                    
                    print(f"[Attendance V2] Loaded settings: Check-in {self.checkin_start}-{self.checkin_end} (late after {self.checkin_late_after}), Check-out {self.checkout_start}-{self.checkout_end}")
        except Exception as e:
            print(f"[Attendance V2] Error loading settings, using defaults: {e}")
    
    def get_current_session(self):
        """
        Determine current attendance session based on time
        
        Returns:
            str: 'check_in', 'check_out', or None (if outside operation hours)
        """
        now = datetime.now().time()
        
        # Check-in: 07:00 - 12:00
        if self.checkin_start <= now <= self.checkin_end:
            print(f"[SESSION] Current time {now.strftime('%H:%M:%S')} is in CHECK-IN window ({self.checkin_start}-{self.checkin_end})")
            return AttendanceType.CHECK_IN
        
        # Check-out: 16:00 - 19:00
        elif self.checkout_start <= now <= self.checkout_end:
            print(f"[SESSION] Current time {now.strftime('%H:%M:%S')} is in CHECK-OUT window ({self.checkout_start}-{self.checkout_end})")
            return AttendanceType.CHECK_OUT
        
        # Outside operation hours
        print(f"[SESSION] Current time {now.strftime('%H:%M:%S')} is OUTSIDE operation hours")
        print(f"[SESSION] Check-in: {self.checkin_start}-{self.checkin_end}, Check-out: {self.checkout_start}-{self.checkout_end}")
        return None
    
    def can_record_attendance(self, name, attendance_type=None):
        """
        Check if attendance can be recorded
        
        Args:
            name: person's name
            attendance_type: 'check_in' or 'check_out' (auto-detect if None)
        
        Returns:
            tuple: (can_record: bool, message: str, session: str)
        """
        # Reload settings to get latest schedule (responsive to frontend changes)
        self.load_settings()
        
        # Auto-detect session if not specified
        if attendance_type is None:
            attendance_type = self.get_current_session()
        
        # Outside operation hours
        if attendance_type is None:
            return False, "Outside operation hours", None
        
        # Check if already recorded for this session
        if name in self.attendance_today:
            if attendance_type in self.attendance_today[name]:
                existing_time = self.attendance_today[name][attendance_type]
                print(f"[DUPLICATE] {name} already recorded {attendance_type} at {existing_time}")
                return False, f"Already recorded {attendance_type.replace('_', '-')} today at {existing_time.strftime('%H:%M:%S')}", attendance_type
        
        return True, "Can record", attendance_type
    
    def is_late(self, timestamp, attendance_type):
        """
        Check if attendance is late
        
        Args:
            timestamp: datetime object
            attendance_type: 'check_in' or 'check_out'
        
        Returns:
            tuple: (is_late: bool, late_duration: timedelta or None)
        """
        time_now = timestamp.time()
        
        if attendance_type == AttendanceType.CHECK_IN:
            # Late after 09:00
            late_threshold = self.checkin_late_after
            if time_now > late_threshold:
                # Calculate late duration
                threshold_dt = datetime.combine(timestamp.date(), late_threshold)
                late_duration = timestamp - threshold_dt
                return True, late_duration
        
        # Check-out has no late marking
        return False, None
    
    def format_late_duration(self, duration):
        """
        Format late duration as human-readable string
        
        Args:
            duration: timedelta object
        
        Returns:
            str: formatted duration (e.g., "15 minutes", "1 hour 30 minutes")
        """
        if duration is None:
            return None
        
        total_minutes = int(duration.total_seconds() / 60)
        
        if total_minutes < 60:
            return f"{total_minutes} minutes"
        else:
            hours = total_minutes // 60
            minutes = total_minutes % 60
            if minutes == 0:
                return f"{hours} hour{'s' if hours > 1 else ''}"
            else:
                return f"{hours} hour{'s' if hours > 1 else ''} {minutes} minutes"
    
    def record_attendance(self, name, attendance_type=None, image_path=None, confidence=None):
        """
        Record attendance for a person
        
        Args:
            name: person's name
            attendance_type: 'check_in' or 'check_out' (auto-detect if None)
            image_path: path to captured image (optional)
            confidence: face recognition confidence score (optional)
        
        Returns:
            dict: {success: bool, message: str, data: dict} or None
        """
        timestamp = datetime.now()
        
        # Check if can record
        can_record, message, session = self.can_record_attendance(name, attendance_type)
        
        if not can_record:
            return {
                'success': False,
                'message': message,
                'session': session
            }
        
        try:
            # Check if late
            is_late, late_duration = self.is_late(timestamp, session)
            status = "late" if is_late else "on_time"
            late_time = self.format_late_duration(late_duration) if is_late else None
            
            # Get today's CSV file
            today_str = timestamp.strftime("%Y%m%d")
            csv_file = self.attendance_daily_dir / f"attendance_{today_str}.csv"
            
            # Prepare record
            record = {
                'name': name,
                'session': session,
                'timestamp': timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                'status': status,
                'late_time': late_time or '',
                'image_path': image_path or '',
                'confidence': f"{confidence:.2f}" if confidence is not None else ''
            }
            
            # Write to CSV
            file_exists = csv_file.exists()
            with open(csv_file, 'a', newline='', encoding='utf-8') as f:
                fieldnames = ['name', 'session', 'timestamp', 'status', 'late_time', 'image_path', 'confidence']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                if not file_exists:
                    writer.writeheader()
                
                writer.writerow(record)
            
            # Update internal tracking
            if name not in self.attendance_today:
                self.attendance_today[name] = {}
            
            self.attendance_today[name][session] = timestamp
            
            print(f"[OK] Attendance recorded: {name} - {session} at {timestamp.strftime('%H:%M:%S')} - {status}")
            if confidence is not None:
                print(f"     Confidence: {confidence:.2f}")
            if late_time:
                print(f"     Late by: {late_time}")
            
            return {
                'success': True,
                'message': f'Attendance recorded: {session.replace("_", "-")}',
                'session': session,
                'data': record
            }
            
        except Exception as e:
            print(f"[ERROR] Error recording attendance for {name}: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'message': f'Error: {str(e)}',
                'session': session
            }
    
    def _load_today_attendance(self):
        """Load today's attendance to track what's already recorded"""
        try:
            today_str = datetime.now().strftime("%Y%m%d")
            csv_file = self.attendance_daily_dir / f"attendance_{today_str}.csv"
            
            print(f"[Attendance V2] Loading today's attendance from: {csv_file}")
            
            if not csv_file.exists():
                print(f"[Attendance V2] No attendance file exists for today yet")
                # Clear memory cache if file doesn't exist
                self.attendance_today = {}
                return
            
            # Clear existing data first
            self.attendance_today = {}
            
            # Try multiple encodings
            encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
            df = None
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(csv_file, encoding=encoding)
                    break
                except UnicodeDecodeError:
                    continue
            
            if df is None or df.empty:
                print(f"[Attendance V2] CSV file is empty or couldn't be read")
                return
            
            # Build attendance tracking
            for _, row in df.iterrows():
                name = str(row['name'])
                session = str(row['session'])
                timestamp = pd.to_datetime(row['timestamp'])
                
                if name not in self.attendance_today:
                    self.attendance_today[name] = {}
                
                self.attendance_today[name][session] = timestamp
                print(f"[Attendance V2] Loaded: {name} - {session} at {timestamp}")
            
            print(f"[OK] Loaded {len(df)} attendance records for today")
            
        except Exception as e:
            print(f"[WARN] Error loading today's attendance: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def reload_today_attendance(self):
        """
        Manually reload today's attendance from CSV
        Useful when CSV is modified externally or cache needs refresh
        """
        print(f"[Attendance V2] Manually reloading today's attendance...")
        self._load_today_attendance()
        return {
            'success': True,
            'message': 'Attendance data reloaded',
            'cached_people': len(self.attendance_today),
            'data': {name: list(sessions.keys()) for name, sessions in self.attendance_today.items()}
        }
    
    def clear_cache(self):
        """
        Clear memory cache
        """
        print(f"[Attendance V2] Clearing attendance cache...")
        self.attendance_today = {}
        return {
            'success': True,
            'message': 'Cache cleared'
        }
    
    def get_today_stats(self):
        """
        Get today's attendance statistics for current session
        
        Returns:
            dict: statistics for current session
        """
        current_session = self.get_current_session()
        
        if current_session is None:
            return {
                'session': None,
                'total': 0,
                'on_time': 0,
                'late': 0,
                'present_names': []
            }
        
        # Read today's CSV
        today_str = datetime.now().strftime("%Y%m%d")
        csv_file = self.attendance_daily_dir / f"attendance_{today_str}.csv"
        
        if not csv_file.exists():
            return {
                'session': current_session,
                'total': 0,
                'on_time': 0,
                'late': 0,
                'present_names': []
            }
        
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
            
            if df is None or df.empty:
                return {
                    'session': current_session,
                    'total': 0,
                    'on_time': 0,
                    'late': 0,
                    'present_names': []
                }
            
            # Filter by current session
            session_df = df[df['session'] == current_session]
            
            return {
                'session': current_session,
                'total': len(session_df),
                'on_time': len(session_df[session_df['status'] == 'on_time']),
                'late': len(session_df[session_df['status'] == 'late']),
                'present_names': session_df['name'].unique().tolist()
            }
            
        except Exception as e:
            print(f"[ERROR] Error getting stats: {str(e)}")
            return {
                'session': current_session,
                'total': 0,
                'on_time': 0,
                'late': 0,
                'present_names': []
            }
    
    def get_attendance_count_today(self, session=None):
        """
        Get count of people who attended today for specific session
        
        Args:
            session: 'check_in', 'check_out', or None (current session)
        
        Returns:
            int: number of people who attended
        """
        if session is None:
            session = self.get_current_session()
        
        if session is None:
            return 0
        
        count = sum(1 for records in self.attendance_today.values() if session in records)
        return count
    
    def is_attended_today(self, name, session=None):
        """
        Check if person attended today for specific session
        
        Args:
            name: person's name
            session: 'check_in', 'check_out', or None (current session)
        
        Returns:
            bool: True if attended, False otherwise
        """
        if session is None:
            session = self.get_current_session()
        
        if session is None:
            return False
        
        return name in self.attendance_today and session in self.attendance_today[name]
    
    def is_already_recorded_today(self, name, session=None):
        """
        Check if person already recorded attendance today for specific session
        
        Args:
            name: person's name
            session: 'check_in', 'check_out', or None (current session)
        
        Returns:
            bool: True if already recorded for the session, False otherwise
        """
        if session is None:
            session = self.get_current_session()
        
        if session is None:
            return False
        
        # Check if already recorded for this session
        return name in self.attendance_today and session in self.attendance_today[name]


# Backward compatibility alias
AttendanceLogger = AttendanceLoggerV2
