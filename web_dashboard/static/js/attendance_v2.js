/**
 * Attendance Records V2 - With Tab System and Late Time
 * Handles check-in/check-out records with filters
 */

// Global variables
let checkInDataTable = null;
let checkOutDataTable = null;
let allDataTable = null;
let currentFilters = {
    startDate: null,
    endDate: null,
    person: null
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('[Attendance V2] Initializing...');
    
    // Set default dates (last 7 days)
    setDefaultDates();
    
    // Load people for filter
    loadPeopleFilter();
    
    // Load initial data
    loadAttendanceData();
    
    // Setup tab change listeners
    setupTabListeners();
});

/**
 * Set default date range (last 7 days)
 */
function setDefaultDates() {
    const today = new Date();
    const weekAgo = new Date(today);
    weekAgo.setDate(weekAgo.getDate() - 7);
    
    document.getElementById('startDate').valueAsDate = weekAgo;
    document.getElementById('endDate').valueAsDate = today;
    
    currentFilters.startDate = weekAgo.toISOString().split('T')[0];
    currentFilters.endDate = today.toISOString().split('T')[0];
}

/**
 * Load people list for filter dropdown
 */
async function loadPeopleFilter() {
    try {
        const response = await fetch('/api/v2/people/list');
        const result = await response.json();
        
        if (result.success && result.data) {
            const select = document.getElementById('personFilter');
            
            // Clear existing options (except "All People")
            select.innerHTML = '<option value="">All People</option>';
            
            // Add people options
            result.data.forEach(person => {
                const option = document.createElement('option');
                option.value = person.folder_name;
                option.textContent = person.display_name;
                select.appendChild(option);
            });
            
            console.log(`[Attendance] Loaded ${result.data.length} people for filter`);
        }
    } catch (error) {
        console.error('[Attendance] Error loading people filter:', error);
    }
}

/**
 * Setup tab change listeners
 */
function setupTabListeners() {
    const tabs = document.querySelectorAll('button[data-bs-toggle="tab"]');
    
    tabs.forEach(tab => {
        tab.addEventListener('shown.bs.tab', function(event) {
            const targetId = event.target.getAttribute('data-bs-target');
            console.log('[Attendance] Tab changed to:', targetId);
            
            // Redraw DataTable if initialized
            if (targetId === '#check-in-pane' && checkInDataTable) {
                checkInDataTable.columns.adjust().draw();
            } else if (targetId === '#check-out-pane' && checkOutDataTable) {
                checkOutDataTable.columns.adjust().draw();
            } else if (targetId === '#all-pane' && allDataTable) {
                allDataTable.columns.adjust().draw();
            }
        });
    });
}

/**
 * Load attendance data for all tabs
 */
async function loadAttendanceData() {
    const startDate = currentFilters.startDate;
    const endDate = currentFilters.endDate;
    const person = currentFilters.person;
    
    console.log('[Attendance] Loading data with filters:', currentFilters);
    
    // Show loading state
    showLoadingState();
    
    try {
        // Construct URL with filters
        let url = `/api/v2/attendance/range?start_date=${startDate}&end_date=${endDate}`;
        
        if (person) {
            url += `&person=${encodeURIComponent(person)}`;
        }
        
        // Fetch all records
        const allResponse = await fetch(url + '&session=all');
        const allResult = await allResponse.json();
        
        if (allResult.success) {
            const allRecords = allResult.data;
            
            // Split by session
            const checkInRecords = allRecords.filter(r => r.session === 'check_in');
            const checkOutRecords = allRecords.filter(r => r.session === 'check_out');
            
            // Update counts
            updateRecordCounts(checkInRecords.length, checkOutRecords.length, allRecords.length);
            
            // Populate tables
            populateCheckInTable(checkInRecords);
            populateCheckOutTable(checkOutRecords);
            populateAllTable(allRecords);
            
            console.log(`[Attendance] Loaded ${allRecords.length} records`);
        } else {
            console.error('[Attendance] Error:', allResult.error);
            showErrorState(allResult.error);
        }
    } catch (error) {
        console.error('[Attendance] Fetch error:', error);
        showErrorState('Failed to load attendance data');
    }
}

/**
 * Update record counts in badges
 */
function updateRecordCounts(checkIn, checkOut, all) {
    document.getElementById('checkInCount').textContent = checkIn;
    document.getElementById('checkOutCount').textContent = checkOut;
    document.getElementById('allCount').textContent = all;
    
    // Update record count text
    const countText = `Total: ${all} records (${checkIn} check-in, ${checkOut} check-out)`;
    document.getElementById('recordCount').textContent = countText;
}

/**
 * Populate check-in table
 */
function populateCheckInTable(records) {
    const tbody = document.getElementById('checkInTableBody');
    
    if (records.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="5" class="empty-state">
                    <i class="fas fa-inbox"></i>
                    <p>No check-in records found</p>
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = '';
    
    records.forEach(record => {
        const row = createTableRow(record, false);
        tbody.appendChild(row);
    });
    
    // Initialize DataTable if not already
    if (checkInDataTable) {
        checkInDataTable.destroy();
    }
    
    checkInDataTable = $('#checkInTable').DataTable({
        order: [[2, 'desc']], // Sort by timestamp descending
        pageLength: 25,
        language: {
            search: 'Search records:',
            lengthMenu: 'Show _MENU_ records per page',
            info: 'Showing _START_ to _END_ of _TOTAL_ records'
        }
    });
}

/**
 * Populate check-out table
 */
function populateCheckOutTable(records) {
    const tbody = document.getElementById('checkOutTableBody');
    
    if (records.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="5" class="empty-state">
                    <i class="fas fa-inbox"></i>
                    <p>No check-out records found</p>
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = '';
    
    records.forEach(record => {
        const row = createTableRow(record, false);
        tbody.appendChild(row);
    });
    
    // Initialize DataTable
    if (checkOutDataTable) {
        checkOutDataTable.destroy();
    }
    
    checkOutDataTable = $('#checkOutTable').DataTable({
        order: [[2, 'desc']],
        pageLength: 25,
        language: {
            search: 'Search records:',
            lengthMenu: 'Show _MENU_ records per page',
            info: 'Showing _START_ to _END_ of _TOTAL_ records'
        }
    });
}

/**
 * Populate all records table
 */
function populateAllTable(records) {
    const tbody = document.getElementById('allTableBody');
    
    if (records.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="6" class="empty-state">
                    <i class="fas fa-inbox"></i>
                    <p>No records found</p>
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = '';
    
    records.forEach(record => {
        const row = createTableRow(record, true);
        tbody.appendChild(row);
    });
    
    // Initialize DataTable
    if (allDataTable) {
        allDataTable.destroy();
    }
    
    allDataTable = $('#allTable').DataTable({
        order: [[3, 'desc']], // Sort by timestamp descending
        pageLength: 25,
        language: {
            search: 'Search records:',
            lengthMenu: 'Show _MENU_ records per page',
            info: 'Showing _START_ to _END_ of _TOTAL_ records'
        }
    });
}

/**
 * Create table row from record
 */
function createTableRow(record, includeSession) {
    const row = document.createElement('tr');
    
    // Photo column
    const photoCell = document.createElement('td');
    if (record.image_path) {
        const img = document.createElement('img');
        img.src = `/static/../logs/${record.image_path}`;
        img.alt = record.name;
        img.className = 'photo-thumb';
        img.onclick = () => showPhotoModal(img.src);
        photoCell.appendChild(img);
    } else {
        photoCell.innerHTML = '<i class="fas fa-user-circle fa-2x text-muted"></i>';
    }
    row.appendChild(photoCell);
    
    // Name column
    const nameCell = document.createElement('td');
    nameCell.innerHTML = `<strong>${record.name}</strong>`;
    row.appendChild(nameCell);
    
    // Session column (only for "All" table)
    if (includeSession) {
        const sessionCell = document.createElement('td');
        const sessionBadge = record.session === 'check_in'
            ? '<span class="badge badge-check-in">Check-In</span>'
            : '<span class="badge badge-check-out">Check-Out</span>';
        sessionCell.innerHTML = sessionBadge;
        row.appendChild(sessionCell);
    }
    
    // Timestamp column
    const timestampCell = document.createElement('td');
    const timestamp = new Date(record.timestamp);
    timestampCell.innerHTML = `
        <div>${timestamp.toLocaleDateString('id-ID', { 
            weekday: 'short', 
            year: 'numeric', 
            month: 'short', 
            day: 'numeric' 
        })}</div>
        <small class="text-muted">${timestamp.toLocaleTimeString('id-ID')}</small>
    `;
    row.appendChild(timestampCell);
    
    // Status column
    const statusCell = document.createElement('td');
    const statusBadge = record.status === 'on_time'
        ? '<span class="badge badge-on-time"><i class="fas fa-check me-1"></i>On Time</span>'
        : '<span class="badge badge-late"><i class="fas fa-clock me-1"></i>Late</span>';
    statusCell.innerHTML = statusBadge;
    row.appendChild(statusCell);
    
    // Late Time column
    const lateTimeCell = document.createElement('td');
    if (record.late_time) {
        lateTimeCell.innerHTML = `<span class="late-time-badge">${record.late_time}</span>`;
    } else {
        lateTimeCell.innerHTML = '<span class="text-muted">-</span>';
    }
    row.appendChild(lateTimeCell);
    
    return row;
}

/**
 * Show photo in modal
 */
function showPhotoModal(imageSrc) {
    const modal = new bootstrap.Modal(document.getElementById('photoModal'));
    document.getElementById('modalPhoto').src = imageSrc;
    modal.show();
}

/**
 * Show loading state
 */
function showLoadingState() {
    const loadingHTML = `
        <tr>
            <td colspan="5" class="text-center py-4">
                <i class="fas fa-spinner fa-spin fa-2x text-muted"></i>
                <p class="mt-2 text-muted">Loading records...</p>
            </td>
        </tr>
    `;
    
    document.getElementById('checkInTableBody').innerHTML = loadingHTML;
    document.getElementById('checkOutTableBody').innerHTML = loadingHTML;
    document.getElementById('allTableBody').innerHTML = loadingHTML.replace('5', '6');
}

/**
 * Show error state
 */
function showErrorState(errorMessage) {
    const errorHTML = `
        <tr>
            <td colspan="5" class="text-center py-4">
                <i class="fas fa-exclamation-triangle fa-2x text-danger"></i>
                <p class="mt-2 text-danger">${errorMessage}</p>
            </td>
        </tr>
    `;
    
    document.getElementById('checkInTableBody').innerHTML = errorHTML;
    document.getElementById('checkOutTableBody').innerHTML = errorHTML;
    document.getElementById('allTableBody').innerHTML = errorHTML.replace('5', '6');
}

/**
 * Apply filters
 */
function applyFilters() {
    const startDate = document.getElementById('startDate').value;
    const endDate = document.getElementById('endDate').value;
    const person = document.getElementById('personFilter').value;
    
    if (!startDate || !endDate) {
        alert('Please select both start and end dates');
        return;
    }
    
    // Update filters
    currentFilters.startDate = startDate;
    currentFilters.endDate = endDate;
    currentFilters.person = person;
    
    // Reload data
    loadAttendanceData();
}

/**
 * Refresh data with current filters
 */
function refreshData() {
    console.log('[Attendance] Manual refresh triggered');
    loadAttendanceData();
    
    // Show feedback
    const btn = event.target.closest('button');
    if (btn) {
        const originalHTML = btn.innerHTML;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i> Refreshing...';
        btn.disabled = true;
        
        setTimeout(() => {
            btn.innerHTML = originalHTML;
            btn.disabled = false;
        }, 1000);
    }
}

/**
 * Export to Excel
 */
async function exportExcel() {
    try {
        const startDate = currentFilters.startDate;
        const endDate = currentFilters.endDate;
        
        window.location.href = `/api/export/excel?start_date=${startDate}&end_date=${endDate}`;
    } catch (error) {
        console.error('[Attendance] Export error:', error);
        alert('Failed to export data');
    }
}

// Export functions for global access
window.applyFilters = applyFilters;
window.refreshData = refreshData;
window.exportExcel = exportExcel;
window.showPhotoModal = showPhotoModal;
