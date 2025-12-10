/**
 * Statistics V2
 * Handles attendance statistics and charts
 */

// Global variables
let dailyComparisonChart = null;
let arrivalTimeChart = null;
let punctualityTrendChart = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('[Statistics V2] Initializing...');
    
    // Set default dates (last 30 days)
    setDefaultDates();
    
    // Load statistics
    loadStatistics();
});

/**
 * Set default date range (last 30 days)
 */
function setDefaultDates() {
    const today = new Date();
    const monthAgo = new Date(today);
    monthAgo.setDate(monthAgo.getDate() - 30);
    
    document.getElementById('startDate').valueAsDate = monthAgo;
    document.getElementById('endDate').valueAsDate = today;
}

/**
 * Load all statistics
 */
async function loadStatistics() {
    const startDate = document.getElementById('startDate').value;
    const endDate = document.getElementById('endDate').value;
    const session = document.getElementById('sessionFilter').value;
    
    if (!startDate || !endDate) {
        alert('Please select both start and end dates');
        return;
    }
    
    console.log('[Statistics] Loading data:', { startDate, endDate, session });
    
    // Show loading
    showLoading();
    
    try {
        // Load all statistics in parallel
        await Promise.all([
            loadDailyComparison(startDate, endDate, session),
            loadArrivalTimeHistogram(startDate, endDate, session),
            loadPunctualityTrend(startDate, endDate, session)
        ]);
        
        console.log('[Statistics] All data loaded successfully');
    } catch (error) {
        console.error('[Statistics] Error loading data:', error);
        alert('Failed to load statistics. Please try again.');
    }
}

/**
 * Load daily comparison statistics
 */
async function loadDailyComparison(startDate, endDate, session) {
    try {
        let url = `/api/v2/statistics/daily-comparison?start_date=${startDate}&end_date=${endDate}`;
        
        if (session !== 'all') {
            url += `&session=${session}`;
        }
        
        const response = await fetch(url);
        const result = await response.json();
        
        if (result.success && result.data) {
            displayDailyComparisonChart(result.data);
            updateDailyComparisonStats(result.data);
        } else {
            console.error('[Statistics] Error loading daily comparison:', result.error);
        }
    } catch (error) {
        console.error('[Statistics] Error loading daily comparison:', error);
    }
}

/**
 * Display daily comparison chart
 */
function displayDailyComparisonChart(data) {
    const ctx = document.getElementById('dailyComparisonChart');
    
    // Destroy existing chart
    if (dailyComparisonChart) {
        dailyComparisonChart.destroy();
    }
    
    const dates = data.map(d => d.date);
    const onTime = data.map(d => d.on_time);
    const late = data.map(d => d.late);
    const absent = data.map(d => d.absent);
    
    dailyComparisonChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: dates,
            datasets: [
                {
                    label: 'On-Time',
                    data: onTime,
                    backgroundColor: 'rgba(16, 185, 129, 0.6)',
                    borderColor: 'rgba(16, 185, 129, 1)',
                    borderWidth: 1
                },
                {
                    label: 'Late',
                    data: late,
                    backgroundColor: 'rgba(245, 158, 11, 0.6)',
                    borderColor: 'rgba(245, 158, 11, 1)',
                    borderWidth: 1
                },
                {
                    label: 'Absent',
                    data: absent,
                    backgroundColor: 'rgba(239, 68, 68, 0.6)',
                    borderColor: 'rgba(239, 68, 68, 1)',
                    borderWidth: 1
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    stacked: true,
                    title: {
                        display: true,
                        text: 'Date'
                    }
                },
                y: {
                    stacked: true,
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Number of People'
                    },
                    ticks: {
                        stepSize: 1
                    }
                }
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false
                }
            }
        }
    });
}

/**
 * Update daily comparison stats
 */
function updateDailyComparisonStats(data) {
    if (data.length === 0) {
        document.getElementById('avgOnTime').textContent = '0';
        document.getElementById('avgLate').textContent = '0';
        document.getElementById('avgAbsent').textContent = '0';
        document.getElementById('attendanceRate').textContent = '0%';
        return;
    }
    
    // Calculate averages
    const totalDays = data.length;
    const sumOnTime = data.reduce((sum, d) => sum + d.on_time, 0);
    const sumLate = data.reduce((sum, d) => sum + d.late, 0);
    const sumAbsent = data.reduce((sum, d) => sum + d.absent, 0);
    
    const avgOnTime = Math.round(sumOnTime / totalDays);
    const avgLate = Math.round(sumLate / totalDays);
    const avgAbsent = Math.round(sumAbsent / totalDays);
    
    // Calculate attendance rate
    const totalPresent = sumOnTime + sumLate;
    const totalPossible = totalPresent + sumAbsent;
    const attendanceRate = totalPossible > 0 ? Math.round((totalPresent / totalPossible) * 100) : 0;
    
    document.getElementById('avgOnTime').textContent = avgOnTime;
    document.getElementById('avgLate').textContent = avgLate;
    document.getElementById('avgAbsent').textContent = avgAbsent;
    document.getElementById('attendanceRate').textContent = attendanceRate + '%';
}

/**
 * Load arrival time histogram
 */
/**
 * Load arrival time histogram
 */
async function loadArrivalTimeHistogram(startDate, endDate, session) {
    try {
        // Calculate days between dates
        const start = new Date(startDate);
        const end = new Date(endDate);
        const days = Math.ceil((end - start) / (1000 * 60 * 60 * 24)) + 1;
        
        let targetSession = session === 'all' ? 'check_in' : session;
        let url = `/api/v2/statistics/arrival-time-histogram?days=${days}&session=${targetSession}`;
        
        const response = await fetch(url);
        const result = await response.json();
        
        if (result.success && result.data) {
            displayArrivalTimeChart(result.data);
            updateArrivalTimeStats(result.statistics || {}, result.total_records || 0);
        } else {
            console.error('[Statistics] Error loading arrival time histogram:', result.error);
            // Show empty state
            displayArrivalTimeChart([]);
            updateArrivalTimeStats({}, 0);
        }
    } catch (error) {
        console.error('[Statistics] Error loading arrival time histogram:', error);
        // Show empty state
        displayArrivalTimeChart([]);
        updateArrivalTimeStats({}, 0);
    }
}

/**
 * Display arrival time chart
 */
function displayArrivalTimeChart(data) {
    const ctx = document.getElementById('arrivalTimeChart');
    
    // Destroy existing chart
    if (arrivalTimeChart) {
        arrivalTimeChart.destroy();
    }
    
    if (!data || data.length === 0) {
        // Show empty state
        arrivalTimeChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['No Data'],
                datasets: [{
                    label: 'Number of Arrivals',
                    data: [0],
                    backgroundColor: 'rgba(200, 200, 200, 0.3)',
                    borderColor: 'rgba(200, 200, 200, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 10
                    }
                }
            }
        });
        return;
    }
    
    const labels = data.map(d => d.time_range);
    const counts = data.map(d => d.count);
    
    arrivalTimeChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Number of Arrivals',
                data: counts,
                backgroundColor: 'rgba(79, 70, 229, 0.6)',
                borderColor: 'rgba(79, 70, 229, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Time Range'
                    }
                },
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Number of Arrivals'
                    },
                    ticks: {
                        stepSize: 1
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return 'Arrivals: ' + context.parsed.y;
                        }
                    }
                }
            }
        }
    });
}

/**
 * Update arrival time stats
 */
function updateArrivalTimeStats(statistics, totalRecords) {
    if (!statistics || totalRecords === 0) {
        document.getElementById('peakHour').textContent = '--';
        document.getElementById('avgArrival').textContent = '--';
        document.getElementById('earliestArrival').textContent = '--';
        document.getElementById('latestArrival').textContent = '--';
        return;
    }
    
    document.getElementById('peakHour').textContent = statistics.peak_hour || '--';
    document.getElementById('avgArrival').textContent = statistics.average_arrival || '--';
    document.getElementById('earliestArrival').textContent = statistics.earliest || '--';
    document.getElementById('latestArrival').textContent = statistics.latest || '--';
}

/**
 * Load punctuality trend
 */
async function loadPunctualityTrend(startDate, endDate, session) {
    try {
        // Calculate days between dates
        const start = new Date(startDate);
        const end = new Date(endDate);
        const days = Math.ceil((end - start) / (1000 * 60 * 60 * 24)) + 1;
        
        let targetSession = session === 'all' ? 'check_in' : session;
        let url = `/api/v2/statistics/punctuality-trend?days=${days}&session=${targetSession}`;
        
        const response = await fetch(url);
        const result = await response.json();
        
        if (result.success) {
            displayPunctualityTrendChart(result.daily_trend || []);
            updatePunctualityTrendStats(result.summary || {});
        } else {
            console.error('[Statistics] Error loading punctuality trend:', result.error);
            // Show empty state
            displayPunctualityTrendChart([]);
            updatePunctualityTrendStats({});
        }
    } catch (error) {
        console.error('[Statistics] Error loading punctuality trend:', error);
        // Show empty state
        displayPunctualityTrendChart([]);
        updatePunctualityTrendStats({});
    }
}

/**
 * Display punctuality trend chart
 */
function displayPunctualityTrendChart(data) {
    const ctx = document.getElementById('punctualityTrendChart');
    
    // Destroy existing chart
    if (punctualityTrendChart) {
        punctualityTrendChart.destroy();
    }
    
    if (!data || data.length === 0) {
        // Show empty state
        punctualityTrendChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['No Data'],
                datasets: [{
                    label: 'No Data Available',
                    data: [0],
                    borderColor: 'rgba(200, 200, 200, 1)',
                    backgroundColor: 'rgba(200, 200, 200, 0.1)',
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
        return;
    }
    
    const dates = data.map(d => {
        const date = new Date(d.date);
        return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    });
    const onTimeCounts = data.map(d => d.on_time || 0);
    const lateCounts = data.map(d => d.late || 0);
    
    punctualityTrendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: dates,
            datasets: [
                {
                    label: 'On-Time',
                    data: onTimeCounts,
                    borderColor: 'rgba(16, 185, 129, 1)',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    fill: true,
                    tension: 0.4
                },
                {
                    label: 'Late',
                    data: lateCounts,
                    borderColor: 'rgba(245, 158, 11, 1)',
                    backgroundColor: 'rgba(245, 158, 11, 0.1)',
                    fill: true,
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Date'
                    }
                },
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Count'
                    },
                    ticks: {
                        stepSize: 1
                    }
                }
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    callbacks: {
                        label: function(context) {
                            return context.dataset.label + ': ' + context.parsed.y;
                        }
                    }
                }
            }
        }
    });
}

/**
 * Update punctuality trend stats
 */
function updatePunctualityTrendStats(summary) {
    if (!summary || summary.total === 0) {
        document.getElementById('trendDirection').textContent = '--';
        document.getElementById('onTimeRate').textContent = '0%';
        document.getElementById('lateRate').textContent = '0%';
        document.getElementById('absentRate').textContent = '--';
        return;
    }
    
    // Display percentages
    document.getElementById('onTimeRate').textContent = (summary.on_time_percentage || 0) + '%';
    document.getElementById('lateRate').textContent = (summary.late_percentage || 0) + '%';
    document.getElementById('absentRate').textContent = '--'; // We don't track absent in this system
    
    // Display trend direction
    const trend = summary.trend || 'stable';
    const trendChange = summary.trend_change || 0;
    
    let trendHTML = '';
    if (trend === 'improving') {
        trendHTML = `<i class="fas fa-arrow-up text-success"></i> +${trendChange}%`;
    } else if (trend === 'declining') {
        trendHTML = `<i class="fas fa-arrow-down text-danger"></i> ${trendChange}%`;
    } else if (trend === 'stable') {
        trendHTML = `<i class="fas fa-minus text-warning"></i> Stable`;
    } else {
        trendHTML = '--';
    }
    
    document.getElementById('trendDirection').innerHTML = trendHTML;
}

/**
 * Show loading state
 */
function showLoading() {
    // Could add loading indicators here
    console.log('[Statistics] Loading...');
}
