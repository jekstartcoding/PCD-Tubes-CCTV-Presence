#!/usr/bin/env python3
"""
Video stream handler for webcam and RTSP sources
"""

import cv2
import time
import config
from threading import Thread

class VideoStream:
    def __init__(self, src=0):
        """
        Initialize video stream
        Args:
            src: video source (0 for webcam, string for RTSP URL)
        """
        self.src = src
        self.cap = None
        self.frame = None
        self.running = False
        self.thread = None
        self.reconnect_attempts = 0
        
    def start(self):
        """Start video capture"""
        self.running = True
        self._connect()
        
        if self.cap and self.cap.isOpened():
            self.thread = Thread(target=self._update)
            self.thread.start()
            return True
        return False
    
    def _connect(self):
        """Establish connection to video source"""
        try:
            print(f"Connecting to video source: {self.src}")
            
            # For RTSP, use simple direct connection (proven method from successful project)
            if isinstance(self.src, str):  # RTSP
                print("  Using RTSP stream...")
                print("  Using simple direct connection (auto backend selection)")
                
                # Simple connection - let OpenCV choose best backend automatically
                # This approach has proven successful in previous projects
                self.cap = cv2.VideoCapture(self.src)
                
                # Set properties for better H264 handling and reduced latency
                if self.cap.isOpened():
                    # Buffer settings to reduce latency and handle packet loss
                    self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 3)  # Small buffer for real-time
                    
                    # Try to set FPS limit (may not work on all backends)
                    try:
                        self.cap.set(cv2.CAP_PROP_FPS, 15)  # Limit to 15 FPS
                    except:
                        pass
            else:
                # For camera index
                print(f"  Using camera index: {self.src}")
                self.cap = cv2.VideoCapture(self.src, cv2.CAP_DSHOW)  # DirectShow for Windows
                
                # Set camera properties for better performance
                if self.cap.isOpened():
                    self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    self.cap.set(cv2.CAP_PROP_FPS, 30)
                    self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce buffer for real-time
            
            if self.cap.isOpened():
                print("  Stream opened, testing frame read...")
                # Test read to ensure connection works
                ret, frame = self.cap.read()
                if ret:
                    self.frame = frame
                    self.reconnect_attempts = 0
                    print("✓ Video stream connected successfully")
                    
                    # Print stream info
                    width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    fps = self.cap.get(cv2.CAP_PROP_FPS)
                    print(f"  Resolution: {width}x{height}")
                    print(f"  FPS: {fps if fps > 0 else 'Unknown'}")
                    
                    return True
                else:
                    print("✗ Could not read frame from video source")
                    print("  Possible issues:")
                    print("    - Stream is not active")
                    print("    - Incorrect RTSP path")
                    print("    - Camera is offline")
                    print("    - Sub-stream not enabled on camera")
                    self.cap.release()
                    self.cap = None
            else:
                print("✗ Could not open video source")
                print("  Possible issues:")
                if isinstance(self.src, str):
                    print("    - Incorrect RTSP URL format")
                    print("    - Network connectivity problem")
                    print("    - Authentication failed (check username/password)")
                    print("    - Firewall blocking connection")
                    print("    - Camera port closed or wrong port number")
                    print()
                    print("  RTSP URL format:")
                    print("    rtsp://username:password@IP:PORT/path")
                    print()
                    print("  Common RTSP ports:")
                    print("    - 554 (default)")
                    print("    - 8554 (alternative)")
                    print()
                    print("  Try testing with: python test_rtsp.py \"YOUR_RTSP_URL\"")
                else:
                    print("    - Camera not found")
                    print("    - Camera in use by another application")
                    print()
                    print("  Try detecting cameras: python detect_cameras.py")
                self.cap = None
                
        except KeyboardInterrupt:
            print()
            print("✗ Connection attempt cancelled by user")
            if self.cap:
                self.cap.release()
                self.cap = None
            raise
        except Exception as e:
            print(f"✗ Error connecting to video source: {str(e)}")
            if self.cap:
                self.cap.release()
                self.cap = None
        
        return False
    
    def _update(self):
        """Update frames in background thread"""
        while self.running:
            if self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()
                
                if ret:
                    self.frame = frame
                    self.reconnect_attempts = 0
                else:
                    print("✗ Failed to read frame, attempting reconnection...")
                    self._reconnect()
            else:
                self._reconnect()
            
            time.sleep(0.01)  # Small delay to prevent excessive CPU usage
    
    def _reconnect(self):
        """Attempt to reconnect to video source"""
        if self.reconnect_attempts >= config.MAX_RECONNECT_ATTEMPTS:
            print(f"✗ Maximum reconnection attempts ({config.MAX_RECONNECT_ATTEMPTS}) reached")
            self.running = False
            return
        
        self.reconnect_attempts += 1
        print(f"Reconnection attempt {self.reconnect_attempts}/{config.MAX_RECONNECT_ATTEMPTS}")
        
        if self.cap:
            self.cap.release()
        
        time.sleep(config.RECONNECT_DELAY)
        
        if self._connect():
            print("✓ Reconnection successful")
        else:
            print(f"✗ Reconnection failed, waiting {config.RECONNECT_DELAY} seconds...")
    
    def read(self):
        """
        Read current frame
        Returns:
            tuple: (success, frame) where success is bool and frame is numpy array
        """
        if self.frame is not None:
            return True, self.frame.copy()
        return False, None
    
    def stop(self):
        """Stop video capture"""
        self.running = False
        
        if self.thread and self.thread.is_alive():
            self.thread.join()
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        print("Video stream stopped")
    
    def is_running(self):
        """Check if video stream is running"""
        return self.running and self.cap and self.cap.isOpened()
    
    def get_fps(self):
        """Get FPS of video source"""
        if self.cap and self.cap.isOpened():
            return self.cap.get(cv2.CAP_PROP_FPS)
        return 0
    
    def get_resolution(self):
        """Get resolution of video source"""
        if self.cap and self.cap.isOpened():
            width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            return width, height
        return 0, 0

def create_video_stream():
    """
    Create video stream based on config
    Returns:
        VideoStream: configured video stream object
    """
    if isinstance(config.VIDEO_SOURCE, int):
        # Camera index (0, 1, 2, etc.)
        print(f"Using camera {config.VIDEO_SOURCE} as video source")
        return VideoStream(config.VIDEO_SOURCE)
    else:
        # RTSP URL
        print("Using RTSP as video source")
        return VideoStream(config.VIDEO_SOURCE)
