/**
 * Dashboard V2 - With Check-In/Check-Out Support
 * Handles session-aware statistics and hourly histogram
 */

// Global variables
let histogramChart = null;
let currentSession = "closed";

// Initialize dashboard
document.addEventListener("DOMContentLoaded", function () {
  console.log("[Dashboard V2] Initializing...");

  // Load initial data
  loadDashboardStats();
  loadActivityLog(); // NEW: Load activity log

  // Auto-refresh every 10 seconds
  setInterval(loadDashboardStats, 10000);
  setInterval(loadActivityLog, 30000); // Refresh activity log every 30s

  // Initialize histogram chart
  initHistogramChart();
});

/**
 * Load dashboard statistics from API
 */
async function loadDashboardStats() {
  try {
    const response = await fetch("/api/v2/dashboard/stats");
    const result = await response.json();

    if (result.success) {
      const data = result.data;
      currentSession = data.session;

      // Update session indicator
      updateSessionIndicator(data.session, data.date);

      // Update stats cards
      updateStatsCards(data);

      // Update recent checkins
      updateRecentCheckins(data.recent_checkins);

      // Update histogram
      updateHistogram(data.hourly_distribution);

      console.log("[Dashboard] Stats updated:", data);
    } else {
      console.error("[Dashboard] Error loading stats:", result.error);
    }
  } catch (error) {
    console.error("[Dashboard] Fetch error:", error);
  }
}

/**
 * Update session indicator
 */
async function updateSessionIndicator(session, date) {
  const indicator = document.getElementById("sessionIndicator");
  const dateEl = document.getElementById("currentDate");

  if (dateEl) {
    dateEl.textContent = new Date(date).toLocaleDateString("id-ID", {
      weekday: "long",
      year: "numeric",
      month: "long",
      day: "numeric",
    });
  }

  if (!indicator) return;

  // Load settings to get actual times
  let checkinStart = "07:00",
    checkinEnd = "12:00";
  let checkoutStart = "16:00",
    checkoutEnd = "19:00";

  try {
    const settingsResponse = await fetch("/api/settings");
    const settingsResult = await settingsResponse.json();

    if (settingsResult.success && settingsResult.data) {
      const settings = settingsResult.data;
      checkinStart = settings.checkin_start || "07:00";
      checkinEnd = settings.checkin_end || "12:00";
      checkoutStart = settings.checkout_start || "16:00";
      checkoutEnd = settings.checkout_end || "19:00";
    }
  } catch (error) {
    console.warn("[Dashboard] Could not load settings, using defaults");
  }

  let badgeClass = "";
  let icon = "";
  let text = "";

  switch (session) {
    case "check_in":
      badgeClass = "bg-success";
      icon = '<i class="fas fa-sign-in-alt me-2"></i>';
      text = `Check-In Session (${checkinStart} - ${checkinEnd})`;
      break;
    case "check_out":
      badgeClass = "bg-primary";
      icon = '<i class="fas fa-sign-out-alt me-2"></i>';
      text = `Check-Out Session (${checkoutStart} - ${checkoutEnd})`;
      break;
    default:
      badgeClass = "bg-secondary";
      icon = '<i class="fas fa-lock me-2"></i>';
      text = "Session Closed";
  }

  indicator.className = `badge ${badgeClass} fs-6 py-2 px-3`;
  indicator.innerHTML = icon + text;
}

/**
 * Update statistics cards
 */
function updateStatsCards(data) {
  // Present On-Time
  const onTimeEl = document.getElementById("presentOnTime");
  if (onTimeEl) {
    onTimeEl.textContent = data.present_on_time;

    // Animate number
    animateNumber(onTimeEl, data.present_on_time);
  }

  // Present Late
  const lateEl = document.getElementById("presentLate");
  if (lateEl) {
    lateEl.textContent = data.present_late;
    animateNumber(lateEl, data.present_late);
  }

  // Absent
  const absentEl = document.getElementById("absent");
  if (absentEl) {
    absentEl.textContent = data.absent;
    animateNumber(absentEl, data.absent);
  }

  // Total Registered
  const totalEl = document.getElementById("totalRegistered");
  if (totalEl) {
    totalEl.textContent = data.total_registered;
    animateNumber(totalEl, data.total_registered);
  }
}

/**
 * Animate number counter
 */
function animateNumber(element, target) {
  const start = parseInt(element.textContent) || 0;
  const duration = 500; // ms
  const increment = (target - start) / (duration / 16);

  let current = start;
  const timer = setInterval(() => {
    current += increment;
    if (
      (increment > 0 && current >= target) ||
      (increment < 0 && current <= target)
    ) {
      element.textContent = target;
      clearInterval(timer);
    } else {
      element.textContent = Math.round(current);
    }
  }, 16);
}

/**
 * Update recent check-ins list
 */
function updateRecentCheckins(checkins) {
  const container = document.getElementById("recentCheckinsContainer");
  if (!container) return;

  if (!checkins || checkins.length === 0) {
    container.innerHTML = `
            <div class="text-center text-muted py-4">
                <i class="fas fa-inbox fa-3x mb-3"></i>
                <p>No recent activity</p>
            </div>
        `;
    return;
  }

  // Limit to 5 most recent check-ins
  const limitedCheckins = checkins.slice(0, 5);

  let html = '<div class="list-group list-group-flush">';

  limitedCheckins.forEach((checkin) => {
    const statusBadge =
      checkin.status === "on_time"
        ? '<span class="badge bg-success">On Time</span>'
        : `<span class="badge bg-warning text-dark">Late ${
            checkin.late_time || ""
          }</span>`;

    const sessionBadge =
      checkin.session === "check_in"
        ? '<span class="badge bg-info me-2">Check-In</span>'
        : '<span class="badge bg-primary me-2">Check-Out</span>';

    const time = new Date(checkin.timestamp).toLocaleTimeString("id-ID", {
      hour: "2-digit",
      minute: "2-digit",
    });

    html += `
            <div class="list-group-item border-0 py-3">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <h6 class="mb-1">${checkin.name}</h6>
                        <small class="text-muted">
                            ${sessionBadge}
                            <i class="fas fa-clock me-1"></i>${time}
                        </small>
                    </div>
                    <div>${statusBadge}</div>
                </div>
            </div>
        `;
  });

  html += "</div>";

  // Add indicator if there are more entries
  if (checkins.length > 5) {
    html += `<div class="text-center mt-2 small text-muted">Showing 5 of ${checkins.length} recent check-ins</div>`;
  }

  container.innerHTML = html;
}

/**
 * Initialize histogram chart
 */
function initHistogramChart() {
  const canvas = document.getElementById("histogramChart");
  if (!canvas) return;

  const ctx = canvas.getContext("2d");

  histogramChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels: [],
      datasets: [
        {
          label: "Attendance Count",
          data: [],
          backgroundColor: "rgba(79, 70, 229, 0.8)",
          borderColor: "rgba(79, 70, 229, 1)",
          borderWidth: 1,
          borderRadius: 8,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: false,
        },
        title: {
          display: true,
          text: "Arrival Time Distribution (Last 7 Days)",
          font: {
            size: 16,
            weight: "bold",
          },
        },
        tooltip: {
          callbacks: {
            label: function (context) {
              return `${context.parsed.y} people`;
            },
          },
        },
      },
      scales: {
        y: {
          beginAtZero: true,
          ticks: {
            stepSize: 1,
          },
          title: {
            display: true,
            text: "Number of People",
          },
        },
        x: {
          title: {
            display: true,
            text: "Time Range",
          },
        },
      },
    },
  });
}

/**
 * Update histogram with new data
 */
function updateHistogram(distribution) {
  if (!histogramChart || !distribution) return;

  const labels = distribution.map((d) => d.time_range);
  const data = distribution.map((d) => d.count);

  histogramChart.data.labels = labels;
  histogramChart.data.datasets[0].data = data;

  // Update title based on session
  let sessionText = "";
  if (currentSession === "check_in") {
    sessionText = "Check-In Session";
    histogramChart.data.datasets[0].backgroundColor = "rgba(16, 185, 129, 0.8)";
    histogramChart.data.datasets[0].borderColor = "rgba(16, 185, 129, 1)";
  } else if (currentSession === "check_out") {
    sessionText = "Check-Out Session";
    histogramChart.data.datasets[0].backgroundColor = "rgba(59, 130, 246, 0.8)";
    histogramChart.data.datasets[0].borderColor = "rgba(59, 130, 246, 1)";
  } else {
    sessionText = "All Sessions";
    histogramChart.data.datasets[0].backgroundColor = "rgba(79, 70, 229, 0.8)";
    histogramChart.data.datasets[0].borderColor = "rgba(79, 70, 229, 1)";
  }

  histogramChart.options.plugins.title.text = `Arrival Time Distribution - ${sessionText} (Last 7 Days)`;
  histogramChart.update("none"); // Update without animation
}

/**
 * Refresh dashboard manually
 */
function refreshDashboard() {
  console.log("[Dashboard] Manual refresh triggered");
  loadDashboardStats();

  // Show refresh feedback
  const btn = document.getElementById("refreshBtn");
  if (btn) {
    const originalHTML = btn.innerHTML;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
    btn.disabled = true;

    setTimeout(() => {
      btn.innerHTML = originalHTML;
      btn.disabled = false;
    }, 1000);
  }
}

// Export functions for global access
window.refreshDashboard = refreshDashboard;
window.loadDashboardStats = loadDashboardStats;

// ============================================================================
// ACTIVITY LOG FUNCTIONS
// ============================================================================

let currentActivityFilter = "all";
let allActivities = []; // Store all activities
let displayedCount = 5; // Initial display count
const INITIAL_DISPLAY = 5; // Show 5 initially
const LOAD_MORE_COUNT = 10; // Load 10 more each time

/**
 * Load activity log
 */
async function loadActivityLog(filter = null) {
  try {
    const filterType = filter || currentActivityFilter;

    // Fetch more records from server (up to 50)
    let url = "/api/activity-log/recent?limit=50";
    if (filterType !== "all") {
      url += `&type=${filterType}`;
    }

    const response = await fetch(url);
    const result = await response.json();

    if (result.success) {
      // Sort by timestamp descending (newest first)
      allActivities = result.data.sort(
        (a, b) => new Date(b.timestamp) - new Date(a.timestamp)
      );

      // Reset display count when filter changes
      displayedCount = INITIAL_DISPLAY;

      displayActivityLog(allActivities.slice(0, displayedCount));
      updateSeeMoreButton();
    } else {
      console.error("[Dashboard] Error loading activity log:", result.error);
    }
  } catch (error) {
    console.error("[Dashboard] Activity log fetch error:", error);
  }
}

/**
 * Load more activities (pagination)
 */
function loadMoreActivities() {
  displayedCount += LOAD_MORE_COUNT;
  displayActivityLog(allActivities.slice(0, displayedCount));
  updateSeeMoreButton();
}

/**
 * Update See More button visibility
 */
function updateSeeMoreButton() {
  const seeMoreContainer = document.getElementById("seeMoreContainer");

  if (seeMoreContainer) {
    if (displayedCount >= allActivities.length) {
      // All items displayed, hide button
      seeMoreContainer.style.display = "none";
    } else {
      // More items available, show button
      seeMoreContainer.style.display = "block";

      // Update button text with remaining count
      const remaining = allActivities.length - displayedCount;
      const btn = seeMoreContainer.querySelector("button");
      if (btn) {
        btn.innerHTML = `<i class="fas fa-chevron-down me-2"></i>See More (${remaining} remaining)`;
      }
    }
  }
}

/**
 * Display activity log entries
 */
function displayActivityLog(activities) {
  const container = document.getElementById("activityLogContainer");

  if (!container) return;

  if (activities.length === 0) {
    container.innerHTML = `
            <div class="text-center text-muted py-4">
                <i class="fas fa-info-circle fa-2x mb-3"></i>
                <p>No activity log entries found</p>
            </div>
        `;
    return;
  }

  const listGroup = document.createElement("div");
  listGroup.className = "list-group";

  activities.forEach((activity) => {
    const item = createActivityLogItem(activity);
    listGroup.appendChild(item);
  });

  container.innerHTML = "";
  container.appendChild(listGroup);
}

/**
 * Create activity log item element
 */
function createActivityLogItem(activity) {
  const item = document.createElement("div");
  item.className = "list-group-item list-group-item-action";

  // Parse timestamp
  const timestamp = new Date(activity.timestamp);
  const timeStr = timestamp.toLocaleString("id-ID", {
    day: "2-digit",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });

  // Get icon and color based on activity type
  let icon = "fa-info-circle";
  let badgeColor = "bg-secondary";

  if (activity.activity_type === "schedule_change") {
    icon = "fa-calendar-alt";
    badgeColor = "bg-warning";
  } else if (activity.activity_type === "settings_update") {
    icon = "fa-cog";
    badgeColor = "bg-info";
  } else if (activity.activity_type === "system_event") {
    icon = "fa-server";
    badgeColor = "bg-success";
  }

  // Create details summary if available
  let detailsHTML = "";
  if (activity.details && Object.keys(activity.details).length > 0) {
    if (activity.details.changes) {
      const changes = activity.details.changes;
      detailsHTML = '<div class="mt-2 small text-muted">';
      for (const [key, value] of Object.entries(changes)) {
        detailsHTML += `<div><strong>${key}:</strong> ${value.old} → ${value.new}</div>`;
      }
      detailsHTML += "</div>";
    } else if (activity.details.old_value !== undefined) {
      detailsHTML = `
                <div class="mt-2 small text-muted">
                    <strong>Old:</strong> ${activity.details.old_value} → <strong>New:</strong> ${activity.details.new_value}
                </div>
            `;
    }
  }

  item.innerHTML = `
        <div class="d-flex justify-content-between align-items-start">
            <div class="flex-grow-1">
                <div class="d-flex align-items-center mb-1">
                    <i class="fas ${icon} me-2 text-primary"></i>
                    <strong>${activity.description}</strong>
                </div>
                <div class="small text-muted">
                    <span class="badge ${badgeColor} me-2">${activity.activity_type.replace(
    "_",
    " "
  )}</span>
                    <i class="fas fa-user me-1"></i>${activity.user}
                    <span class="ms-2"><i class="fas fa-clock me-1"></i>${timeStr}</span>
                </div>
                ${detailsHTML}
            </div>
        </div>
    `;

  return item;
}

/**
 * Filter activity log
 */
function filterActivityLog(filter) {
  currentActivityFilter = filter;

  // Update button states
  const buttons = document.querySelectorAll('[onclick^="filterActivityLog"]');
  buttons.forEach((btn) => {
    btn.classList.remove("active");
    if (
      btn.textContent.toLowerCase().includes(filter) ||
      (filter === "all" && btn.textContent.toLowerCase().includes("all"))
    ) {
      btn.classList.add("active");
    }
  });

  // Reload activity log with filter
  loadActivityLog(filter);
}

// Export activity log functions
window.loadActivityLog = loadActivityLog;
window.filterActivityLog = filterActivityLog;
window.loadMoreActivities = loadMoreActivities;
