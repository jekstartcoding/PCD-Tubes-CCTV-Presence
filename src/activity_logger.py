"""
Activity Logger - System Activity Log
Tracks system events like schedule changes, settings updates, etc.
"""

from pathlib import Path
from datetime import datetime, timedelta
import csv
import json
from typing import Dict, List, Optional


class ActivityLogger:
    """
    Logs system activities like schedule changes, settings updates, etc.
    Stored in logs/activity_log.csv
    """
    
    def __init__(self, logs_dir: str = None):
        """
        Initialize activity logger
        
        Args:
            logs_dir: Directory for logs, defaults to project/logs
        """
        if logs_dir is None:
            project_root = Path(__file__).parent.parent
            logs_dir = project_root / "logs"
        else:
            logs_dir = Path(logs_dir)
        
        self.logs_dir = logs_dir
        self.logs_dir.mkdir(exist_ok=True)
        
        self.activity_log_file = self.logs_dir / "activity_log.csv"
        
        # Create log file with headers if not exists
        if not self.activity_log_file.exists():
            self._create_log_file()
        
        print(f"[Activity Logger] Initialized with log file: {self.activity_log_file}")
    
    def _create_log_file(self):
        """Create activity log file with CSV headers"""
        headers = [
            'timestamp',
            'activity_type',
            'category',
            'description',
            'details',
            'user'
        ]
        
        with open(self.activity_log_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
    
    def log_activity(
        self, 
        activity_type: str, 
        category: str,
        description: str,
        details: Optional[Dict] = None,
        user: str = "system"
    ) -> bool:
        """
        Log an activity
        
        Args:
            activity_type: Type of activity (e.g., 'schedule_change', 'settings_update', 'system_event')
            category: Category (e.g., 'check_in', 'check_out', 'general')
            description: Human-readable description
            details: Additional details as dictionary (will be stored as JSON)
            user: User who performed the action (default: "system")
        
        Returns:
            True if successful, False otherwise
        """
        try:
            timestamp = datetime.now().isoformat()
            
            # Convert details dict to JSON string
            details_json = json.dumps(details) if details else ""
            
            # Append to CSV
            with open(self.activity_log_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    timestamp,
                    activity_type,
                    category,
                    description,
                    details_json,
                    user
                ])
            
            print(f"[Activity Log] {activity_type} - {description}")
            return True
            
        except Exception as e:
            print(f"[Activity Logger] Error logging activity: {e}")
            return False
    
    def log_schedule_change(
        self, 
        session: str,
        old_values: Dict,
        new_values: Dict,
        user: str = "admin"
    ) -> bool:
        """
        Log schedule change (check-in or check-out time changes)
        
        Args:
            session: 'check_in' or 'check_out'
            old_values: Previous schedule values
            new_values: New schedule values
            user: User who made the change
        
        Returns:
            True if successful
        """
        description = f"Schedule changed for {session.replace('_', '-')}"
        
        details = {
            'session': session,
            'old_values': old_values,
            'new_values': new_values,
            'changes': self._get_changes(old_values, new_values)
        }
        
        return self.log_activity(
            activity_type='schedule_change',
            category=session,
            description=description,
            details=details,
            user=user
        )
    
    def log_settings_update(
        self,
        setting_name: str,
        old_value: any,
        new_value: any,
        user: str = "admin"
    ) -> bool:
        """
        Log general settings update
        
        Args:
            setting_name: Name of the setting
            old_value: Previous value
            new_value: New value
            user: User who made the change
        
        Returns:
            True if successful
        """
        description = f"Setting '{setting_name}' updated"
        
        details = {
            'setting': setting_name,
            'old_value': old_value,
            'new_value': new_value
        }
        
        return self.log_activity(
            activity_type='settings_update',
            category='general',
            description=description,
            details=details,
            user=user
        )
    
    def log_system_event(
        self,
        event_name: str,
        description: str,
        details: Optional[Dict] = None
    ) -> bool:
        """
        Log general system event
        
        Args:
            event_name: Name of the event
            description: Description of the event
            details: Additional details
        
        Returns:
            True if successful
        """
        return self.log_activity(
            activity_type='system_event',
            category='general',
            description=description,
            details=details or {'event': event_name},
            user='system'
        )
    
    def get_recent_activities(
        self,
        limit: int = 50,
        activity_type: Optional[str] = None,
        category: Optional[str] = None
    ) -> List[Dict]:
        """
        Get recent activities
        
        Args:
            limit: Maximum number of activities to return
            activity_type: Filter by activity type (optional)
            category: Filter by category (optional)
        
        Returns:
            List of activity records
        """
        try:
            activities = []
            
            with open(self.activity_log_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for row in reader:
                    # Apply filters
                    if activity_type and row['activity_type'] != activity_type:
                        continue
                    
                    if category and row['category'] != category:
                        continue
                    
                    # Parse details JSON
                    if row['details']:
                        try:
                            row['details'] = json.loads(row['details'])
                        except json.JSONDecodeError:
                            row['details'] = {}
                    else:
                        row['details'] = {}
                    
                    activities.append(row)
            
            # Sort by timestamp descending and limit
            activities.sort(key=lambda x: x['timestamp'], reverse=True)
            return activities[:limit]
            
        except Exception as e:
            print(f"[Activity Logger] Error reading activities: {e}")
            return []
    
    def get_schedule_change_history(
        self,
        session: Optional[str] = None,
        limit: int = 20
    ) -> List[Dict]:
        """
        Get history of schedule changes
        
        Args:
            session: Filter by session ('check_in' or 'check_out'), optional
            limit: Maximum number of records
        
        Returns:
            List of schedule change records
        """
        activities = self.get_recent_activities(
            limit=limit,
            activity_type='schedule_change',
            category=session
        )
        
        return activities
    
    def _get_changes(self, old_dict: Dict, new_dict: Dict) -> Dict:
        """
        Get differences between two dictionaries
        
        Args:
            old_dict: Old values
            new_dict: New values
        
        Returns:
            Dictionary of changes
        """
        changes = {}
        
        all_keys = set(old_dict.keys()) | set(new_dict.keys())
        
        for key in all_keys:
            old_val = old_dict.get(key)
            new_val = new_dict.get(key)
            
            if old_val != new_val:
                changes[key] = {
                    'old': old_val,
                    'new': new_val
                }
        
        return changes
    
    def clear_old_logs(self, days: int = 90):
        """
        Clear activity logs older than specified days
        
        Args:
            days: Keep logs from last N days
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            activities = []
            
            # Read all activities
            with open(self.activity_log_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                activities = list(reader)
            
            # Filter activities newer than cutoff
            recent_activities = [
                act for act in activities
                if datetime.fromisoformat(act['timestamp']) > cutoff_date
            ]
            
            # Rewrite file
            if len(recent_activities) < len(activities):
                with open(self.activity_log_file, 'w', newline='', encoding='utf-8') as f:
                    fieldnames = ['timestamp', 'activity_type', 'category', 'description', 'details', 'user']
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(recent_activities)
                
                removed = len(activities) - len(recent_activities)
                print(f"[Activity Logger] Cleared {removed} old logs (older than {days} days)")
            
        except Exception as e:
            print(f"[Activity Logger] Error clearing old logs: {e}")


# Convenience function
def log_schedule_change(session: str, old_values: Dict, new_values: Dict, user: str = "admin"):
    """Convenience function to log schedule changes"""
    logger = ActivityLogger()
    return logger.log_schedule_change(session, old_values, new_values, user)
