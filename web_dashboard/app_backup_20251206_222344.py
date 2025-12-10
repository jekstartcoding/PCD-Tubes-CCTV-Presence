"""
Flask Web Dashboard for Face Recognition Attendance System
Provides REST API and web interface for monitoring and managing attendance
WITH REAL-TIME UPDATES & CAMERA INTEGRATION
"""

from flask import Flask, render_template, jsonify, request, send_file, Response
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import sys
from pathlib import Path
from datetime import datetime, timedelta
import os
import cv2
import threading
import base64
import numpy as np
import pickle
import pandas as pd

# Add parent directory to path to import modules
sys.path.append(str(Path(__file__).parent.parent))
from src.csv_manager import CSVManager
from src.attendance import AttendanceLogger
from src.settings import get_settings
import face_recognition

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'face-recognition-attendance-2024'
CORS(app)  # Enable CORS for API requests

# Initialize Socket.IO for real-time updates
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize CSV Manager, Attendance Logger & Settings
csv_manager = CSVManager()
attendance_logger = AttendanceLogger()
settings = get_settings()

# Define logs directory
LOGS_DIR = Path(__file__).parent.parent / 'logs'
LOGS_DIR.mkdir(exist_ok=True)

# Create attendance_images directory
ATTENDANCE_IMAGES_DIR = LOGS_DIR / 'attendance_images'
ATTENDANCE_IMAGES_DIR.mkdir(exist_ok=True)

# Global variables for camera
camera_lock = threading.Lock()
active_camera = None
known_encodings = []
known_names = []

# Load face encodings
def load_encodings():
    """Load pre-computed face encodings"""
    global known_encodings, known_names
    encodings_file = Path(__file__).parent.parent / 'encodings' / 'encodings.pkl'
    
    if encodings_file.exists():
        with open(encodings_file, 'rb') as f:
            data = pickle.load(f)
            known_encodings = data['encodings']
            known_names = data['names']
            print(f"[OK] Loaded {len(known_names)} face encodings")
    else:
        print("[WARN] No encodings file found. Run build_encodings.py first!")

# Load encodings on startup
load_encodings()

# ============================================================================
# WEB PAGES (HTML Templates)
# ============================================================================

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/attendance')
def attendance_page():
    """Attendance records page"""
    return render_template('attendance.html')

@app.route('/people')
def people_page():
    """People management page"""
    return render_template('people.html')

@app.route('/statistics')
def statistics_page():
    """Statistics and charts page"""
    return render_template('statistics.html')

@app.route('/user/attendance')
def user_attendance_page():
    """User attendance page with auto-detection and gesture control"""
    return render_template('user_attendance_auto.html')

@app.route('/settings')
def settings_page():
    """Settings page for admin"""
    return render_template('settings.html')

# ============================================================================
# WEBSOCKET EVENTS - Real-time Updates
# ============================================================================

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print(f'Client connected: {request.sid}')
    emit('connection_response', {'status': 'connected'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print(f'Client disconnected: {request.sid}')

@socketio.on('request_update')
def handle_update_request():
    """Handle manual update request from client"""
    try:
        summary = csv_manager.get_today_summary()
        recent = csv_manager.get_recent_records(limit=5)
        emit('dashboard_update', {
            'summary': summary,
            'recent': recent,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
    except Exception as e:
        emit('error', {'message': str(e)})

def broadcast_attendance_update(name, confidence=0.0):
    """Broadcast new attendance to all connected clients"""
    try:
        summary = csv_manager.get_today_summary()
        recent = csv_manager.get_recent_records(limit=10)
        
        socketio.emit('new_attendance', {
            'name': name,
            'confidence': confidence,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'summary': summary,
            'recent': recent
        })
        
        print(f"[OK] Broadcasted attendance: {name}")
    except Exception as e:
        print(f"[ERROR] Broadcast error: {str(e)}")

# ============================================================================
# API ENDPOINTS - Camera & Face Recognition
# ============================================================================

@app.route('/api/camera/status')
def get_camera_status():
    """Get camera status"""
    return jsonify({
        'success': True,
        'active': active_camera is not None,
        'encodings_loaded': len(known_names) > 0
    })

@app.route('/api/camera/recognize', methods=['POST'])
def recognize_face():
    """Recognize face from uploaded image"""
    try:
        # Get image from request
        if 'image' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No image provided'
            }), 400
        
        image_file = request.files['image']
        
        # Read image
        img_bytes = image_file.read()
        nparr = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect faces
        face_locations = face_recognition.face_locations(rgb_frame, model='hog')
        
        if not face_locations:
            return jsonify({
                'success': False,
                'error': 'No face detected in image'
            })
        
        # Get face encodings
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
        
        results = []
        for face_encoding, face_location in zip(face_encodings, face_locations):
            # Compare with known faces
            matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.6)
            face_distances = face_recognition.face_distance(known_encodings, face_encoding)
            
            if len(face_distances) > 0:
                best_match_index = np.argmin(face_distances)
                
                if matches[best_match_index]:
                    name = known_names[best_match_index]
                    confidence = 1.0 - face_distances[best_match_index]
                    
                    # Check if can record attendance
                    can_record = attendance_logger.can_record_attendance(name)
                    
                    results.append({
                        'name': name,
                        'confidence': float(confidence),
                        'location': face_location,
                        'can_record_attendance': can_record
                    })
                else:
                    results.append({
                        'name': 'Unknown',
                        'confidence': 0.0,
                        'location': face_location,
                        'can_record_attendance': False
                    })
        
        return jsonify({
            'success': True,
            'faces_detected': len(results),
            'results': results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/attendance/record', methods=['POST'])
def record_attendance():
    """Record attendance from web interface with image capture"""
    try:
        # Check if request has file (new format with image)
        if 'image' in request.files:
            # New format: FormData with image
            image_file = request.files['image']
            name = request.form.get('name')
            confidence = float(request.form.get('confidence', 0.0))
            
            if not name:
                return jsonify({
                    'success': False,
                    'error': 'Name is required'
                }), 400
            
            # Check if already recorded today
            if attendance_logger.is_already_recorded_today(name):
                return jsonify({
                    'success': False,
                    'error': 'Attendance already recorded today',
                    'already_recorded': True
                })
            
            # Create timestamp and date
            now = datetime.now()
            timestamp = now.strftime('%Y%m%d_%H%M%S')
            date_str = now.strftime('%Y%m%d')
            timestamp_full = now.strftime('%Y-%m-%d %H:%M:%S')
            
            # Create user-specific folder structure
            # logs/attendance_images/{username}/
            user_image_dir = LOGS_DIR / 'attendance_images' / name
            user_image_dir.mkdir(parents=True, exist_ok=True)
            
            # Save image with timestamp
            image_filename = f"{name}_{timestamp}.jpg"
            image_path = user_image_dir / image_filename
            image_file.save(str(image_path))
            
            # Relative path for CSV (from logs folder)
            relative_image_path = f"attendance_images/{name}/{image_filename}"
            
            print(f"[OK] Image saved: {image_path}")
            
            # Create daily attendance CSV directory
            # logs/attendance_daily/
            daily_csv_dir = LOGS_DIR / 'attendance_daily'
            daily_csv_dir.mkdir(parents=True, exist_ok=True)
            
            # Daily CSV filename: attendance_YYYYMMDD.csv
            daily_csv_file = daily_csv_dir / f"attendance_{date_str}.csv"
            
            # Create/Append to daily CSV with new format
            # Format: image_path, name, timestamp
            import csv
            file_exists = daily_csv_file.exists()
            
            with open(daily_csv_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # Write header if file is new
                if not file_exists:
                    writer.writerow(['image_path', 'name', 'timestamp'])
                # Write attendance record
                writer.writerow([relative_image_path, name, timestamp_full])
            
            print(f"[OK] Attendance recorded to: {daily_csv_file}")
            
            # Also record to old format for backward compatibility
            attendance_logger.record_attendance(name, confidence=confidence)
            
            # Broadcast to all connected clients
            broadcast_attendance_update(name, confidence)
            
            return jsonify({
                'success': True,
                'message': f'Attendance recorded for {name}',
                'timestamp': timestamp_full,
                'image_path': relative_image_path,
                'csv_file': f"attendance_{date_str}.csv"
            })
            
        else:
            # Old format: JSON (backward compatibility)
            data = request.get_json()
            
            if not data or 'name' not in data:
                return jsonify({
                    'success': False,
                    'error': 'Name is required'
                }), 400
            
            name = data['name']
            confidence = data.get('confidence', 0.0)
            
            # Check if already recorded today
            if attendance_logger.is_already_recorded_today(name):
                return jsonify({
                    'success': False,
                    'error': 'Attendance already recorded today',
                    'already_recorded': True
                })
            
            # Record attendance with confidence
            success = attendance_logger.record_attendance(name, confidence=confidence)
            
            if success:
                # Broadcast to all connected clients
                broadcast_attendance_update(name, confidence)
                
                return jsonify({
                    'success': True,
                    'message': f'Attendance recorded for {name}',
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
            else:
                return jsonify({
                    'success': False,
                    'error': 'Failed to record attendance'
                })
    
    except Exception as e:
        print(f"[ERROR] Error in record_attendance: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - Dashboard Summary (NEW STRUCTURE)
# ============================================================================

@app.route('/api/dashboard/stats')
def get_dashboard_stats():
    """Get dashboard statistics from new log structure"""
    try:
        from datetime import datetime
        import csv
        import glob
        
        # Get today's date
        today_str = datetime.now().strftime('%Y%m%d')
        today_csv = LOGS_DIR / 'attendance_daily' / f'attendance_{today_str}.csv'
        
        # Initialize counters
        present_today = 0
        late_today = 0
        absent_today = 0
        
        # Read today's attendance
        if today_csv.exists():
            # Try multiple encodings
            encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
            for encoding in encodings:
                try:
                    with open(today_csv, 'r', encoding=encoding) as f:
                        reader = csv.DictReader(f)
                        records = list(reader)
                        present_today = len(records)
                    break
                except UnicodeDecodeError:
                    continue
        
        # Count total registered people (from dataset folders or encodings)
        dataset_dir = Path(__file__).parent.parent / 'dataset'
        total_registered = 0
        if dataset_dir.exists():
            total_registered = len([d for d in dataset_dir.iterdir() if d.is_dir()])
        
        # Calculate absent
        absent_today = total_registered - present_today
        
        # Count total photos in attendance_images
        total_photos = 0
        if ATTENDANCE_IMAGES_DIR.exists():
            for user_dir in ATTENDANCE_IMAGES_DIR.iterdir():
                if user_dir.is_dir():
                    total_photos += len(list(user_dir.glob('*.jpg')))
        
        # Count total attendance records (all CSV files)
        attendance_daily_dir = LOGS_DIR / 'attendance_daily'
        total_attendance_records = 0
        if attendance_daily_dir.exists():
            for csv_file in attendance_daily_dir.glob('attendance_*.csv'):
                # Try multiple encodings
                encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
                for encoding in encodings:
                    try:
                        with open(csv_file, 'r', encoding=encoding) as f:
                            reader = csv.DictReader(f)
                            total_attendance_records += len(list(reader))
                        break
                    except UnicodeDecodeError:
                        continue
        
        # Get last updated time
        last_updated = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if today_csv.exists():
            last_modified = datetime.fromtimestamp(today_csv.stat().st_mtime)
            last_updated = last_modified.strftime('%Y-%m-%d %H:%M:%S')
        
        return jsonify({
            'success': True,
            'data': {
                'present_today': present_today,
                'late_today': late_today,
                'absent_today': absent_today,
                'total_registered': total_registered,
                'registered_people': total_registered,
                'total_photos': total_photos,
                'attendance_records': total_attendance_records,
                'last_updated': last_updated
            }
        })
        
    except Exception as e:
        print(f"[ERROR] Error in get_dashboard_stats: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/dashboard/recent-activity')
def get_recent_activity():
    """Get recent attendance activity from new log structure"""
    try:
        from datetime import datetime
        import csv
        
        # Get today's date
        today_str = datetime.now().strftime('%Y%m%d')
        today_csv = LOGS_DIR / 'attendance_daily' / f'attendance_{today_str}.csv'
        
        recent_records = []
        
        if today_csv.exists():
            # Try multiple encodings
            encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
            for encoding in encodings:
                try:
                    with open(today_csv, 'r', encoding=encoding) as f:
                        reader = csv.DictReader(f)
                        records = list(reader)
                        
                        # Get last 10 records (most recent)
                        for record in reversed(records[-10:]):
                            recent_records.append({
                                'name': record['name'],
                                'timestamp': record['timestamp'],
                                'image_path': record['image_path'],
                                'status': 'Present'  # Can be enhanced based on time
                            })
                    break
                except UnicodeDecodeError:
                    continue
        
        return jsonify({
            'success': True,
            'data': recent_records
        })
        
    except Exception as e:
        print(f"[ERROR] Error in get_recent_activity: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/dashboard/weekly-trend')
def get_weekly_trend():
    """Get weekly attendance trend from new log structure"""
    try:
        from datetime import datetime, timedelta
        import csv
        
        # Get last 7 days
        trend_data = []
        for i in range(6, -1, -1):
            date = datetime.now() - timedelta(days=i)
            date_str = date.strftime('%Y%m%d')
            csv_file = LOGS_DIR / 'attendance_daily' / f'attendance_{date_str}.csv'
            
            count = 0
            if csv_file.exists():
                # Try multiple encodings
                encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
                for encoding in encodings:
                    try:
                        with open(csv_file, 'r', encoding=encoding) as f:
                            reader = csv.DictReader(f)
                            count = len(list(reader))
                        break
                    except UnicodeDecodeError:
                        continue
            
            trend_data.append({
                'date': date.strftime('%Y-%m-%d'),
                'day': date.strftime('%a'),  # Mon, Tue, etc.
                'count': count
            })
        
        return jsonify({
            'success': True,
            'data': trend_data
        })
        
    except Exception as e:
        print(f"[ERROR] Error in get_weekly_trend: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - Dashboard Summary (OLD - For Backward Compatibility)
# ============================================================================

@app.route('/api/summary')
def get_summary():
    """Get today's attendance summary"""
    try:
        summary = csv_manager.get_today_summary()
        return jsonify({
            'success': True,
            'data': summary
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/summary/weekly')
def get_weekly_summary():
    """Get weekly attendance summary"""
    try:
        weekly = csv_manager.get_weekly_attendance()
        return jsonify({
            'success': True,
            'data': weekly
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - Attendance Records
# ============================================================================

@app.route('/api/attendance/today')
def get_today_attendance():
    """Get today's attendance records"""
    try:
        records = csv_manager.get_today_attendance()
        return jsonify({
            'success': True,
            'count': len(records),
            'data': records
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/attendance/range')
def get_attendance_range():
    """Get attendance records for a date range"""
    try:
        # Get query parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date or not end_date:
            return jsonify({
                'success': False,
                'error': 'start_date and end_date parameters required'
            }), 400
        
        records = csv_manager.get_attendance_by_date_range(start_date, end_date)
        return jsonify({
            'success': True,
            'count': len(records),
            'data': records
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/attendance/person/<person_name>')
def get_person_attendance(person_name):
    """Get attendance records for a specific person"""
    try:
        days = request.args.get('days', default=30, type=int)
        records = csv_manager.get_attendance_by_person(person_name, days=days)
        
        return jsonify({
            'success': True,
            'person': person_name,
            'count': len(records),
            'data': records
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/attendance/recent')
def get_recent_attendance():
    """Get recent attendance records"""
    try:
        limit = request.args.get('limit', default=10, type=int)
        records = csv_manager.get_recent_records(limit=limit)
        
        return jsonify({
            'success': True,
            'count': len(records),
            'data': records
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - People Management
# ============================================================================

@app.route('/api/people')
def get_all_people():
    """Get all registered people"""
    try:
        people = csv_manager.get_all_people()
        return jsonify({
            'success': True,
            'count': len(people),
            'data': people
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/people/<person_name>')
def get_person_info(person_name):
    """Get information about a specific person"""
    try:
        info = csv_manager.get_person_info(person_name)
        
        if info:
            return jsonify({
                'success': True,
                'data': info
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Person not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/people/<person_name>/statistics')
def get_person_statistics(person_name):
    """Get statistics for a specific person"""
    try:
        days = request.args.get('days', default=30, type=int)
        stats = csv_manager.get_person_statistics(person_name, days=days)
        
        return jsonify({
            'success': True,
            'person': person_name,
            'period_days': days,
            'data': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - Statistics & Analytics
# ============================================================================

@app.route('/api/statistics/overview')
def get_statistics_overview():
    """Get overall statistics"""
    try:
        # Get various statistics
        today_summary = csv_manager.get_today_summary()
        weekly_data = csv_manager.get_weekly_attendance()
        top_performers = csv_manager.get_top_performers(limit=10)
        
        return jsonify({
            'success': True,
            'data': {
                'today': today_summary,
                'weekly': weekly_data,
                'top_performers': top_performers
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/statistics/top-performers')
def get_top_performers():
    """Get top performers (highest attendance rate)"""
    try:
        days = request.args.get('days', default=30, type=int)
        limit = request.args.get('limit', default=10, type=int)
        
        top = csv_manager.get_top_performers(days=days, limit=limit)
        
        return jsonify({
            'success': True,
            'period_days': days,
            'count': len(top),
            'data': top
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/statistics/attendance-trend')
def get_attendance_trend():
    """Get attendance trend for the last N days"""
    try:
        days = request.args.get('days', default=7, type=int)
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days-1)
        
        # Get attendance for each day
        trend_data = []
        current_date = start_date
        
        while current_date <= end_date:
            date_str = current_date.strftime('%Y-%m-%d')
            records = csv_manager.get_attendance_by_date_range(date_str, date_str)
            
            trend_data.append({
                'date': date_str,
                'count': len(records),
                'unique_people': len(set(r['name'] for r in records))
            })
            
            current_date += timedelta(days=1)
        
        return jsonify({
            'success': True,
            'period_days': days,
            'data': trend_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - Export
# ============================================================================

@app.route('/api/export/excel')
def export_excel():
    """Export attendance data to Excel"""
    try:
        # Get date range from query parameters (optional)
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'attendance_report_{timestamp}.xlsx'
        filepath = Path(__file__).parent.parent / 'logs' / filename
        
        # Export to Excel
        csv_manager.export_to_excel(
            str(filepath),
            start_date=start_date,
            end_date=end_date
        )
        
        # Send file for download
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/export/daily-report')
def export_daily_report():
    """Export today's attendance report to Excel"""
    try:
        date_str = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
        
        # Generate filename
        filename = f'daily_report_{date_str}.xlsx'
        filepath = Path(__file__).parent.parent / 'logs' / filename
        
        # Export daily report
        csv_manager.export_daily_report(str(filepath), date_str)
        
        # Send file for download
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - System Info
# ============================================================================

@app.route('/api/system/info')
def get_system_info():
    """Get system information"""
    try:
        # Count files in dataset
        dataset_path = Path(__file__).parent.parent / 'dataset'
        people_folders = [d for d in dataset_path.iterdir() if d.is_dir()]
        total_photos = sum(len(list(folder.glob('*.jpg'))) + len(list(folder.glob('*.png'))) 
                          for folder in people_folders)
        
        # Check if encodings exist
        encodings_file = Path(__file__).parent.parent / 'encodings' / 'encodings.pkl'
        encodings_exist = encodings_file.exists()
        encodings_modified = datetime.fromtimestamp(encodings_file.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S') if encodings_exist else None
        
        # Count attendance records from new structure (last 30 days)
        attendance_records = 0
        for i in range(30):
            date = datetime.now() - timedelta(days=i)
            date_str = date.strftime("%Y%m%d")
            csv_file = ATTENDANCE_DAILY_DIR / f"attendance_{date_str}.csv"
            
            if csv_file.exists():
                try:
                    # Try multiple encodings
                    encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
                    for encoding in encodings:
                        try:
                            df = pd.read_csv(csv_file, encoding=encoding)
                            attendance_records += len(df)
                            break
                        except UnicodeDecodeError:
                            continue
                except:
                    pass
        
        return jsonify({
            'success': True,
            'data': {
                'registered_people': len(people_folders),
                'total_photos': total_photos,
                'encodings_exist': encodings_exist,
                'encodings_last_updated': encodings_modified,
                'attendance_records': attendance_records,
                'logs_dir': str(LOGS_DIR),
                'server_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - Settings
# ============================================================================

@app.route('/api/settings', methods=['GET'])
def get_settings_api():
    """Get all settings"""
    try:
        return jsonify({
            'success': True,
            'data': settings.get_all()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/settings', methods=['POST'])
def update_settings_api():
    """Update settings"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        # Validate time formats if present
        for time_key in ['start_time', 'late_after', 'end_time']:
            if time_key in data and not settings.validate_time(data[time_key]):
                return jsonify({
                    'success': False,
                    'error': f'Invalid time format for {time_key}. Use HH:MM'
                }), 400
        
        # Update settings
        success = settings.update(data)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Settings updated successfully',
                'data': settings.get_all()
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to save settings'
            }), 500
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/settings/reset', methods=['POST'])
def reset_settings_api():
    """Reset settings to defaults"""
    try:
        success = settings.reset_to_defaults()
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Settings reset to defaults',
                'data': settings.get_all()
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to reset settings'
            }), 500
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# Error Handlers
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500

# ============================================================================
# Main
# ============================================================================

if __name__ == '__main__':
    # Ensure logs directory exists
    logs_dir = Path(__file__).parent.parent / 'logs'
    logs_dir.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("Face Recognition Attendance - Web Dashboard")
    print("=" * 60)
    print(f"Server starting at: http://localhost:5000")
    print(f"Admin Dashboard: http://localhost:5000/")
    print(f"User Attendance: http://localhost:5000/user/attendance")
    print(f"API Docs: See IMPLEMENTATION_GUIDE.md")
    print("=" * 60)
    print("\nPress CTRL+C to stop the server\n")
    
    # Run Flask app with Socket.IO
    socketio.run(
        app,
        host='0.0.0.0',  # Allow external connections
        port=5000,
        debug=True,  # Enable debug mode for development
        allow_unsafe_werkzeug=True
    )
