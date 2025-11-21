# RTSP/CCTV Configuration File
# Edit this file to configure your CCTV connection

# ONVIF Credentials
USER = "admin"
PASSWORD = "Rafli2025"

# CCTV Network Configuration
IP = "192.168.137.73"
PORT = "8554"
CHANNEL = "101"

# RTSP URL Format (Standard Tuya/Bardi)
# Do not edit this unless you know what you're doing
RTSP_URL_FORMAT = "rtsp://{user}:{password}@{ip}:{port}/Streaming/Channels/{channel}"

# Alternative RTSP URL formats for different camera brands
# Uncomment and use if the default doesn't work:

# Hikvision format:
# RTSP_URL_FORMAT = "rtsp://{user}:{password}@{ip}:{port}/Streaming/Channels/{channel}01"

# Dahua format:
# RTSP_URL_FORMAT = "rtsp://{user}:{password}@{ip}:{port}/cam/realmonitor?channel={channel}&subtype=0"

# Generic format:
# RTSP_URL_FORMAT = "rtsp://{user}:{password}@{ip}:{port}/stream{channel}"

def get_rtsp_url():
    """Generate RTSP URL from configuration"""
    return RTSP_URL_FORMAT.format(
        user=USER,
        password=PASSWORD,
        ip=IP,
        port=PORT,
        channel=CHANNEL
    )

if __name__ == "__main__":
    print("RTSP Configuration")
    print("=" * 60)
    print(f"User: {USER}")
    print(f"Password: {'*' * len(PASSWORD)}")
    print(f"IP: {IP}")
    print(f"Port: {PORT}")
    print(f"Channel: {CHANNEL}")
    print(f"\nRTSP URL: rtsp://{USER}:***@{IP}:{PORT}/Streaming/Channels/{CHANNEL}")
    print("=" * 60)
