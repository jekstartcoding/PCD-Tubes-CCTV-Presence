#!/usr/bin/env python3
"""
Settings management for attendance system
"""

import json
from pathlib import Path
from datetime import datetime

class Settings:
    """Manage system settings"""
    
    def __init__(self, settings_file=None):
        # Use absolute path from project root
        if settings_file is None:
            project_root = Path(__file__).parent.parent
            self.settings_file = project_root / "config" / "settings.json"
        else:
            self.settings_file = Path(settings_file)
        
        print(f"[Settings] Loading from: {self.settings_file}")
        self.settings = self._load_settings()
    
    def _load_settings(self):
        """Load settings from JSON file"""
        # Ensure config directory exists
        self.settings_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Default settings
        defaults = {
            'start_time': '08:00',
            'late_after': '08:30',
            'end_time': '17:00',
            'tolerance': 0.6,
            'min_confidence': 0.65,
            'attendance_cooldown': 3600,
            'enable_liveness': True,
            'required_blinks': 1,
            'blink_timeout': 8.0,
            'ear_threshold': 0.30
        }
        
        # Load from file if exists
        if self.settings_file.exists():
            try:
                with open(self.settings_file, 'r') as f:
                    loaded = json.load(f)
                    # Merge with defaults (keep defaults for missing keys)
                    defaults.update(loaded)
            except Exception as e:
                print(f"Warning: Could not load settings: {e}")
        else:
            # Save defaults
            self._save_settings(defaults)
        
        return defaults
    
    def _save_settings(self, settings=None):
        """Save settings to JSON file"""
        if settings is None:
            settings = self.settings
        
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(settings, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False
    
    def get(self, key, default=None):
        """Get a setting value"""
        return self.settings.get(key, default)
    
    def set(self, key, value):
        """Set a setting value"""
        self.settings[key] = value
        return self._save_settings()
    
    def update(self, updates):
        """Update multiple settings at once"""
        self.settings.update(updates)
        return self._save_settings()
    
    def get_all(self):
        """Get all settings"""
        return self.settings.copy()
    
    def reset_to_defaults(self):
        """Reset all settings to defaults"""
        self.settings = {
            'start_time': '08:00',
            'late_after': '08:30',
            'end_time': '17:00',
            'tolerance': 0.6,
            'min_confidence': 0.65,
            'attendance_cooldown': 3600,
            'enable_liveness': True,
            'required_blinks': 1,
            'blink_timeout': 8.0,
            'ear_threshold': 0.30
        }
        return self._save_settings()
    
    def validate_time(self, time_str):
        """Validate time format (HH:MM)"""
        try:
            datetime.strptime(time_str, '%H:%M')
            return True
        except:
            return False
    
    def get_operation_hours(self):
        """Get operation hours as dict"""
        return {
            'start_time': self.get('start_time'),
            'late_after': self.get('late_after'),
            'end_time': self.get('end_time')
        }
    
    def get_recognition_settings(self):
        """Get face recognition settings"""
        return {
            'tolerance': self.get('tolerance'),
            'min_confidence': self.get('min_confidence'),
            'attendance_cooldown': self.get('attendance_cooldown')
        }
    
    def get_liveness_settings(self):
        """Get anti-spoofing settings"""
        return {
            'enable_liveness': self.get('enable_liveness'),
            'required_blinks': self.get('required_blinks'),
            'blink_timeout': self.get('blink_timeout'),
            'ear_threshold': self.get('ear_threshold', 0.30)
        }

# Singleton instance
_settings_instance = None

def get_settings():
    """Get global settings instance"""
    global _settings_instance
    if _settings_instance is None:
        _settings_instance = Settings()
    return _settings_instance
