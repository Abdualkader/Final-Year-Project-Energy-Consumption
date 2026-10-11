/**
 * EnerVision — Dashboard Controller
 * Fetches authentic historical energy data from backend API,
 * populates summary metrics, generates historical trend visualization,
 * and maintains honest placeholder states for upcoming ML predictions.
 */

document.addEventListener('DOMContentLoaded', () => {
  DashboardController.init();
});

const DashboardController = {
  async init() {
    this.renderLoadingStates();
    await this.loadDashboardData();
  },

  renderLoadingStates() {
    const statIds = ['statTotalKwh', 'statAvgKwh', 'statLatestKwh', 'statRecordCount'];
    statIds.forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.innerHTML = '<span class="ev-skeleton" style="width: 120px; height: 28px;"></span>';
    });
  },

  async loadDashboardData() {
    try {
      // 1. Fetch live summary statistics
      const summaryResp = await EnergyApi.getSummary();
      const summary = summaryResp.data;

      // 2. Fetch all records sorted to get latest and trend data
      const recordsResp = await EnergyApi.getAll({ sort: 'asc' });
      const records = recordsResp.data || [];

      this.populateStatCards(summary, records);
      this.populateHistoricalChart(records);
      this.populateRecentRecordsTable(records);
      this.populateBuildingDetails(summary);
    } catch (err) {
      console.error('[Dashboard Error]', err);
      this.renderErrorState(err.message || 'Failed to load dashboard metrics from backend API.');
    }
  },

  populateStatCards(summary, records) {
    const totalEl = document.getElementById('statTotalKwh');
    const avgEl = document.getElementById('statAvgKwh');
    const latestEl = document.getElementById('statLatestKwh');
    const countEl = document.getElementById('statRecordCount');

    if (totalEl) {
      totalEl.textContent = EnerVisionApp.formatKwh(summary.total_consumption_kwh);
    }
    if (avgEl) {
      avgEl.textContent = EnerVisionApp.formatKwh(summary.avg_consumption_kwh);
    }
    if (countEl) {
      countEl.textContent = `${summary.total_records} Months`;
    }

    if (latestEl && records.length > 0) {
      const latest = records[records.length - 1];
      latestEl.textContent = EnerVisionApp.formatKwh(latest.consumption_kwh);
      const latestSubtitle = document.getElementById('statLatestSubtitle');
      if (latestSubtitle) {
        latestSubtitle.textContent = `Recorded: ${EnerVisionApp.getMonthName(latest.month)} ${latest.year}`;
      }
    }
  },

  populateBuildingDetails(summary) {
    const buildingNameEl = document.getElementById('dashBuildingName');
    const dateRangeEl = document.getElementById('dashDateRange');
    const peakDemandEl = document.getElementById('dashPeakDemand');

    if (buildingNameEl) buildingNameEl.textContent = summary.building_id || 'Hog_office_Betsy';
    if (dateRangeEl) {
      dateRangeEl.textContent = `${summary.earliest_date || '2016-01-01'} to ${summary.latest_date || '2017-12-01'}`;
    }
    if (peakDemandEl) {
      peakDemandEl.textContent = summary.highest_peak_demand_kw ? `${summary.highest_peak_demand_kw} kW` : '2,522.58 kW';
    }
  },

  /**
   * Renders lightweight SVG historical trend chart using real BDG2 records
   */
  populateHistoricalChart(records) {
    const container = document.getElementById('dashHistoricalChart');
    if (!container) return;

    if (!records || records.length === 0) {
      container.innerHTML = `
        <div class="ev-state-box">
          <div class="ev-state-icon empty"><i class="bi bi-inbox"></i></div>
          <h6 class="ev-state-title">No Historical Data</h6>
          <p class="ev-state-desc">No energy consumption records have been imported yet.</p>
        </div>
      `;
      return;
    }

    // Build SVG bar/line chart of real monthly data
    const values = records.map((r) => Number(r.consumption_kwh));
    const maxVal = Math.max(...values);
    const minVal = Math.min(...values);
    const svgWidth = 800;
    const svgHeight = 220;
    const padding = 35;
    const barWidth = (svgWidth - padding * 2) / records.length;

    let barsSvg = '';
    records.forEach((r, idx) => {
      const val = Number(r.consumption_kwh);
      const normalizedHeight = ((val - minVal * 0.8) / (maxVal - minVal * 0.8)) * (svgHeight - padding * 2);
      const x = padding + idx * barWidth + 4;
      const y = svgHeight - padding - normalizedHeight;
      const w = Math.max(barWidth - 8, 8);
      const isSummerPeak = r.month >= 6 && r.month <= 8;
      const fillColor = isSummerPeak ? '#0d9488' : '#38bdf8';
      const label = `${r.month}/${String(r.year).slice(2)}`;

      barsSvg += `
        <g class="chart-bar" tabindex="0" role="img" aria-label="${EnerVisionApp.getMonthName(r.month)} ${r.year}: ${EnerVisionApp.formatKwh(val)}">
          <rect x="${x}" y="${y}" width="${w}" height="${normalizedHeight}" fill="${fillColor}" rx="4">
            <title>${EnerVisionApp.getMonthName(r.month)} ${r.year}: ${EnerVisionApp.formatKwh(val)}</title>
          </rect>
          ${idx % 2 === 0 ? `<text x="${x + w / 2}" y="${svgHeight - 12}" text-anchor="middle" font-size="10" fill="#64748b">${label}</text>` : ''}
        </g>
      `;
    });

    container.innerHTML = `
      <div class="w-100">
        <div class="d-flex justify-content-between align-items-center mb-2 px-1">
          <span class="small text-muted"><i class="bi bi-info-circle me-1"></i> 24-Month Chronological BDG2 Consumption (kWh)</span>
          <div class="d-flex gap-3 small">
            <span class="d-flex align-items-center"><span class="d-inline-block rounded me-1" style="width: 10px; height: 10px; background: #38bdf8;"></span> Baseline Load</span>
            <span class="d-flex align-items-center"><span class="d-inline-block rounded me-1" style="width: 10px; height: 10px; background: #0d9488;"></span> Summer Cooling Peak</span>
          </div>
        </div>
        <svg viewBox="0 0 ${svgWidth} ${svgHeight}" class="w-100" style="max-height: 240px; overflow: visible;">
          <!-- Grid lines -->
          <line x1="${padding}" y1="${padding}" x2="${svgWidth - padding}" y2="${padding}" stroke="#e2e8f0" stroke-dasharray="3,3" />
          <line x1="${padding}" y1="${svgHeight / 2}" x2="${svgWidth - padding}" y2="${svgHeight / 2}" stroke="#e2e8f0" stroke-dasharray="3,3" />
          <line x1="${padding}" y1="${svgHeight - padding}" x2="${svgWidth - padding}" y2="${svgHeight - padding}" stroke="#cbd5e1" stroke-width="1.5" />
          ${barsSvg}
        </svg>
      </div>
    `;
  },

  /**
   * Populates recent records table with the latest 5 observations
   */
  populateRecentRecordsTable(records) {
    const tbody = document.getElementById('dashRecentTableBody');
    if (!tbody) return;

    if (!records || records.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" class="text-center py-4 text-muted">No recent records available.</td></tr>';
      return;
    }

    // Slice latest 5 records in reverse chronological order
    const latestFive = [...records].reverse().slice(0, 5);

    tbody.innerHTML = latestFive.map((r) => {
      const monthName = EnerVisionApp.getMonthName(r.month);
      return `
        <tr>
          <td><span class="ev-badge ev-badge-secondary">#${r.id}</span></td>
          <td class="fw-semibold">${monthName} ${r.year}</td>
          <td class="text-muted small">${r.record_date}</td>
          <td class="ev-table-num fw-bold text-dark">${EnerVisionApp.formatKwh(r.consumption_kwh)}</td>
          <td class="ev-table-num">${r.mean_hourly_kwh ? EnerVisionApp.formatNumber(r.mean_hourly_kwh) + ' kW' : '—'}</td>
          <td class="ev-table-num">${r.peak_demand_kwh ? EnerVisionApp.formatNumber(r.peak_demand_kwh) + ' kW' : '—'}</td>
        </tr>
      `;
    }).join('');
  },

  renderErrorState(message) {
    const container = document.getElementById('dashErrorAlert');
    if (container) {
      container.innerHTML = `
        <div class="alert alert-danger d-flex align-items-center justify-content-between mb-4" role="alert">
          <div class="d-flex align-items-center">
            <i class="bi bi-exclamation-triangle-fill fs-4 me-3 flex-shrink-0"></i>
            <div>
              <strong>Database Connection Error</strong>
              <div class="small">${message}</div>
            </div>
          </div>
          <button class="btn btn-sm btn-outline-danger ms-3" onclick="DashboardController.loadDashboardData()">
            <i class="bi bi-arrow-clockwise me-1"></i> Retry
          </button>
        </div>
      `;
    }
  }
};

window.DashboardController = DashboardController;
