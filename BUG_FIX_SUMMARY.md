# Bug Fix Summary

## Issue
When changing the camera to index 1 (or any other index) in the interactive client (`example_client.py`), the continuous monitoring feature (option 8) still used camera 0 instead of the selected camera.

## Root Cause
In `example_client.py` at line 720, when launching the continuous monitoring script (`cctv_monitor.py`) via subprocess, the current camera index was not passed as a command-line argument:

```python
# OLD CODE (Bug):
subprocess.run(["python", "cctv_monitor.py"])
```

The `cctv_monitor.py` script accepts a `--camera` argument to specify which camera to use (defaults to 0 if not provided), but this argument was not being passed from the interactive client.

## Solution
Modified `example_client.py` to pass the current `CAMERA_INDEX` value to the monitoring script:

```python
# NEW CODE (Fixed):
subprocess.run(["python", "cctv_monitor.py", "--camera", str(CAMERA_INDEX)])
```

## Technical Details

### Code Flow:
1. User selects camera via option 11 in the interactive menu
2. `CAMERA_INDEX` global variable is updated
3. User selects option 8 (Continuous Monitoring)
4. Script now passes `--camera <index>` argument to `cctv_monitor.py`
5. `cctv_monitor.py` receives the camera index via `argparse`
6. Monitoring uses the correct camera

### Files Modified:
- `example_client.py` (line ~720)

### Files Verified:
- `cctv_monitor.py` - Confirmed it correctly uses the `--camera` argument

## Testing Instructions

1. Run the interactive client:
   ```bash
   python example_client.py
   ```

2. Select option 11 to change camera (e.g., to camera 1)

3. Verify camera changed message appears

4. Select option 8 to start continuous monitoring

5. Verify the monitoring script opens camera 1 (not camera 0)

6. Check the log filename includes the correct camera index:
   - Example: `logs/monitor_cam1_20240115_143022.json` (instead of `cam0`)

## Impact
- **Before**: Continuous monitoring always used camera 0 regardless of user selection
- **After**: Continuous monitoring respects the camera selection made in the interactive client

## Additional Notes
- The fix maintains backward compatibility
- No changes were needed to `cctv_monitor.py` as it already supported the `--camera` argument
- The fix also applies when running from command line with `--camera` argument to `example_client.py`
