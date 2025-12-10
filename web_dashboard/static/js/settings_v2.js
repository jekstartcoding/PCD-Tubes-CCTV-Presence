/**
 * Settings V2
 * Handles system settings with separate check-in/check-out schedules
 */

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('[Settings V2] Initializing...');
    
    // Load current settings
    loadSettings();
    
    // Setup form submission
    document.getElementById('settingsForm').addEventListener('submit', saveSettings);
});

/**
 * Load current settings from server
 */
async function loadSettings() {
    try {
        const response = await fetch('/api/settings');
        const result = await response.json();
        
        if (result.success && result.data) {
            const settings = result.data;
            
            // Check-in schedule
            document.getElementById('checkinStart').value = settings.checkin_start || '07:00';
            document.getElementById('checkinLateAfter').value = settings.checkin_late_after || '09:00';
            document.getElementById('checkinEnd').value = settings.checkin_end || '12:00';
            
            // Check-out schedule
            document.getElementById('checkoutStart').value = settings.checkout_start || '16:00';
            document.getElementById('checkoutEnd').value = settings.checkout_end || '19:00';
            
            // Recognition settings
            if (settings.tolerance) {
                document.getElementById('tolerance').value = settings.tolerance;
                document.getElementById('toleranceValue').textContent = settings.tolerance;
            }
            
            if (settings.min_confidence) {
                document.getElementById('minConfidence').value = settings.min_confidence;
                document.getElementById('confidenceValue').textContent = settings.min_confidence;
            }
            
            if (settings.attendance_cooldown) {
                document.getElementById('cooldown').value = settings.attendance_cooldown;
            }
            
            // Liveness detection settings
            document.getElementById('enableLiveness').checked = settings.enable_liveness !== false;
            document.getElementById('requiredBlinks').value = settings.required_blinks || 1;
            document.getElementById('blinkTimeout').value = settings.blink_timeout || 8.0;
            
            if (settings.ear_threshold) {
                document.getElementById('earThreshold').value = settings.ear_threshold;
                document.getElementById('earValue').textContent = settings.ear_threshold;
            }
            
            // Update display
            updateConfigurationDisplay();
            
            console.log('[Settings] Loaded successfully');
        } else {
            console.error('[Settings] Error loading:', result.error);
            alert('Failed to load settings: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('[Settings] Error loading settings:', error);
        alert('Failed to load settings. Please check your connection.');
    }
}

/**
 * Save settings to server
 */
async function saveSettings(event) {
    event.preventDefault();
    
    // Gather all settings
    const settings = {
        // Check-in schedule
        checkin_start: document.getElementById('checkinStart').value,
        checkin_late_after: document.getElementById('checkinLateAfter').value,
        checkin_end: document.getElementById('checkinEnd').value,
        
        // Check-out schedule
        checkout_start: document.getElementById('checkoutStart').value,
        checkout_end: document.getElementById('checkoutEnd').value,
        
        // Recognition settings
        tolerance: parseFloat(document.getElementById('tolerance').value),
        min_confidence: parseFloat(document.getElementById('minConfidence').value),
        attendance_cooldown: parseInt(document.getElementById('cooldown').value),
        
        // Liveness detection
        enable_liveness: document.getElementById('enableLiveness').checked,
        required_blinks: parseInt(document.getElementById('requiredBlinks').value),
        blink_timeout: parseFloat(document.getElementById('blinkTimeout').value),
        ear_threshold: parseFloat(document.getElementById('earThreshold').value)
    };
    
    // Validate
    if (!validateSettings(settings)) {
        return;
    }
    
    try {
        const response = await fetch('/api/settings', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(settings)
        });
        
        const result = await response.json();
        
        if (result.success) {
            alert('✓ Settings saved successfully!');
            updateConfigurationDisplay();
            console.log('[Settings] Saved successfully');
        } else {
            alert('✗ Failed to save settings: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('[Settings] Error saving settings:', error);
        alert('✗ Failed to save settings. Please try again.');
    }
}

/**
 * Validate settings before saving
 */
function validateSettings(settings) {
    // Validate check-in times
    const checkinStart = timeToMinutes(settings.checkin_start);
    const checkinLate = timeToMinutes(settings.checkin_late_after);
    const checkinEnd = timeToMinutes(settings.checkin_end);
    
    if (checkinStart >= checkinLate) {
        alert('Check-in start time must be before late threshold');
        return false;
    }
    
    if (checkinLate >= checkinEnd) {
        alert('Late threshold must be before check-in end time');
        return false;
    }
    
    // Validate check-out times
    const checkoutStart = timeToMinutes(settings.checkout_start);
    const checkoutEnd = timeToMinutes(settings.checkout_end);
    
    if (checkoutStart >= checkoutEnd) {
        alert('Check-out start time must be before end time');
        return false;
    }
    
    // Ensure no overlap between check-in and check-out
    if (checkinEnd > checkoutStart) {
        if (!confirm('Warning: Check-in and check-out sessions overlap. Continue anyway?')) {
            return false;
        }
    }
    
    // Validate recognition settings
    if (settings.tolerance < 0.3 || settings.tolerance > 0.7) {
        alert('Tolerance must be between 0.3 and 0.7');
        return false;
    }
    
    if (settings.min_confidence < 0.5 || settings.min_confidence > 0.9) {
        alert('Minimum confidence must be between 0.5 and 0.9');
        return false;
    }
    
    if (settings.attendance_cooldown < 60) {
        alert('Cooldown period must be at least 60 seconds');
        return false;
    }
    
    // Validate liveness settings
    if (settings.enable_liveness) {
        if (settings.required_blinks < 1 || settings.required_blinks > 5) {
            alert('Required blinks must be between 1 and 5');
            return false;
        }
        
        if (settings.blink_timeout < 3 || settings.blink_timeout > 30) {
            alert('Blink timeout must be between 3 and 30 seconds');
            return false;
        }
        
        if (settings.ear_threshold < 0.2 || settings.ear_threshold > 0.4) {
            alert('EAR threshold must be between 0.2 and 0.4');
            return false;
        }
    }
    
    return true;
}

/**
 * Convert time string to minutes
 */
function timeToMinutes(timeStr) {
    const [hours, minutes] = timeStr.split(':').map(Number);
    return hours * 60 + minutes;
}

/**
 * Update configuration display
 */
function updateConfigurationDisplay() {
    const checkinStart = document.getElementById('checkinStart').value;
    const checkinLate = document.getElementById('checkinLateAfter').value;
    const checkinEnd = document.getElementById('checkinEnd').value;
    const checkoutStart = document.getElementById('checkoutStart').value;
    const checkoutEnd = document.getElementById('checkoutEnd').value;
    
    document.getElementById('displayCheckinHours').textContent = `${checkinStart} - ${checkinEnd}`;
    document.getElementById('displayCheckinLate').textContent = checkinLate;
    document.getElementById('displayCheckoutHours').textContent = `${checkoutStart} - ${checkoutEnd}`;
}
