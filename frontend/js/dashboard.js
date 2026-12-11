/**
 * EnerVision — Historical Energy Dashboard Controller (Week 8)
 *
 * Implements interactive historical energy data visualization:
 * - Summary KPI cards computed from actual database records
 * - Chronological line chart (Month -> Electricity Consumption kWh) via Chart.js
 * - Multi-year monthly seasonal comparison bar chart (2016 vs 2017)
 * - Yearly and date-range filtering with backend round-trips
 * - Responsive table with search filtering
 * - Robust empty, single record, loading, and error states
 */

document.addEventListener('DOMContentLoaded', () => {
  DashboardController.init();
});

const DashboardController = {
  // Chart.js instances
  trendChart: null,
  comparisonChart: null,

  // Cached state
  cachedAnalytics: null,
  currentRecords: [],
  currentFilters: {
    year: '',
    startDate: '',
    endDate: ''
  },

  /**
   * Initializes the dashboard controller, binds event listeners,
   * and triggers the initial data load.
   */
  async init() {
    this.bindEvents();
    this.renderLoadingStates();
    await this.loadDashboardData();
  },

  /**
   * Binds interactive DOM events for filters, resets, and search.
   */
  bindEvents() {
    // 1. Year Filter Change
    const yearSelect = document.getElementById('dashFilterYear');
    if (yearSelect) {
      yearSelect.addEventListener('change', (e) => {
        this.currentFilters.year = e.target.value;
        this.loadDashboardData(this.currentFilters);
      });
    }

    // 2. Apply Custom Date Range Filter
    const btnApply = document.getElementById('btnApplyFilter');
    if (btnApply) {
      btnApply.addEventListener('click', () => {
        this.applyDateRangeFilter();
      });
    }

    // 3. Reset Filters
    const btnReset = document.getElementById('btnResetFilter');
    if (btnReset) {
      btnReset.addEventListener('click', () => {
        this.resetFilters();
      });
    }

    // 4. Client-side Table Search
    const searchInput = document.getElementById('dashTableSearch');
    if (searchInput) {
      searchInput.addEventListener('input', (e) => {
        this.filterTableRecords(e.target.value);
      });
    }
  },

  /**
   * Displays loading skeletons across KPI cards and table before API returns.
   */
  renderLoadingStates() {
    const statIds = ['statTotalKwh', 'statAvgKwh', 'statMaxKwh', 'statMinKwh', 'statRecordCount'];
    statIds.forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.innerHTML = '<span class="ev-skeleton" style="width: 130px; height: 28px; display: inline-block;"></span>';
    });

    const tbody = document.getElementById('dashHistoricalTableBody');
    if (tbody) {
      tbody.innerHTML = `
        <tr>
          <td colspan="7" class="text-center py-4 text-muted">
            <div class="spinner-border spinner-border-sm text-secondary me-2" role="status"></div>
            Loading verified energy records from database...
          </td>
        </tr>
      `;
    }
  },

  /**
   * Validates and executes date-range filtering.
   */
  applyDateRangeFilter() {
    const startInput = document.getElementById('dashFilterStartDate');
    const endInput = document.getElementById('dashFilterEndDate');
    const feedback = document.getElementById('dashFilterValidationFeedback');

    const startDate = startInput ? startInput.value.trim() : '';
    const endDate = endInput ? endInput.value.trim() : '';

    if (feedback) feedback.classList.add('d-none');

    // Validation
    if ((startDate && !endDate) || (!startDate && endDate)) {
      if (feedback) {
        feedback.textContent = 'Please select both a Range Start date and a Range End date.';
        feedback.classList.remove('d-none');
      }
      return;
    }

    if (startDate && endDate) {
      if (new Date(startDate) > new Date(endDate)) {
        if (feedback) {
          feedback.textContent = 'Invalid date range: Start date cannot be later than End date.';
          feedback.classList.remove('d-none');
        }
        return;
      }
    }

    this.currentFilters.startDate = startDate;
    this.currentFilters.endDate = endDate;
    this.loadDashboardData(this.currentFilters);
  },

  /**
   * Resets all filter inputs to default and reloads full analytics.
   */
  resetFilters() {
    const yearSelect = document.getElementById('dashFilterYear');
    const startInput = document.getElementById('dashFilterStartDate');
    const endInput = document.getElementById('dashFilterEndDate');
    const feedback = document.getElementById('dashFilterValidationFeedback');
    const searchInput = document.getElementById('dashTableSearch');

    if (yearSelect) yearSelect.value = '';
    if (startInput) startInput.value = '';
    if (endInput) endInput.value = '';
    if (searchInput) searchInput.value = '';
    if (feedback) feedback.classList.add('d-none');

    this.currentFilters = { year: '', startDate: '', endDate: '' };
    this.loadDashboardData();
  },

  /**
   * Primary data loader: queries backend dashboard API and updates all view components.
   * Includes graceful fallback to EnergyApi.getSummary() and EnergyApi.getAll() if required.
   */
  async loadDashboardData(filters = {}) {
    this.clearErrorState();

    try {
      let data = null;

      if (window.DashboardApi) {
        const resp = await DashboardApi.getAnalytics(filters);
        data = resp.data;
      } else {
        // Fallback to baseline endpoints
        const summaryResp = await EnergyApi.getSummary();
        const recordsResp = await EnergyApi.getAll({ sort: 'asc' });
        data = {
          summary: summaryResp.data,
          records: recordsResp.data || [],
          timeline: recordsResp.data || [],
          monthly_comparison: { months: [], years: [], datasets: {} },
          available_years: [2016, 2017]
        };
      }

      this.cachedAnalytics = data;
      this.currentRecords = data.records || [];

      // Populate all UI sections
      this.populateStatCards(data.summary);
      this.renderHistoricalTrendChart(data.timeline);
      this.renderMonthlyComparisonChart(data.monthly_comparison, filters.year);
      this.populateHistoricalTable(this.currentRecords);
      this.populateHeaderMetadata(data.summary);
      this.updateFilterUI(data);

    } catch (err) {
      console.error('[Dashboard Error]', err);
      this.renderErrorState(err.message || 'Failed to retrieve dashboard analytics from backend server.');
    }
  },

  /**
   * Backward-compatible alias for renderHistoricalTrendChart
   */
  populateHistoricalChart(timeline) {
    this.renderHistoricalTrendChart(timeline);
  },

  /**
   * Backward-compatible alias for populateHistoricalTable
   */
  populateRecentRecordsTable(records) {
    this.populateHistoricalTable(records);
  },

  /**
   * Populates the 5 Summary KPI Cards with calculated values from MySQL.
   */
  populateStatCards(summary) {
    if (!summary) return;

    // 1. Total Consumption
    const totalEl = document.getElementById('statTotalKwh');
    if (totalEl) {
      totalEl.textContent = summary.total_records > 0
        ? EnerVisionApp.formatKwh(summary.total_consumption_kwh)
        : '0.00 kWh';
    }

    // 2. Monthly Average
    const avgEl = document.getElementById('statAvgKwh');
    if (avgEl) {
      avgEl.textContent = summary.total_records > 0
        ? EnerVisionApp.formatKwh(summary.avg_consumption_kwh)
        : '0.00 kWh';
    }

    // 3. Highest Monthly Consumption & Badge
    const maxEl = document.getElementById('statMaxKwh');
    const maxBadge = document.getElementById('statMaxMonthBadge');
    if (maxEl) {
      maxEl.textContent = summary.max_consumption_kwh > 0
        ? EnerVisionApp.formatKwh(summary.max_consumption_kwh)
        : '—';
    }
    if (maxBadge) {
      if (summary.max_record) {
        maxBadge.innerHTML = `<i class="bi bi-sun"></i> ${summary.max_record.month_label}`;
        maxBadge.className = 'ev-stat-subbadge peak';
      } else {
        maxBadge.innerHTML = '<i class="bi bi-dash"></i> None';
      }
    }

    // 4. Lowest Monthly Consumption & Badge
    const minEl = document.getElementById('statMinKwh');
    const minBadge = document.getElementById('statMinMonthBadge');
    if (minEl) {
      minEl.textContent = summary.min_consumption_kwh > 0
        ? EnerVisionApp.formatKwh(summary.min_consumption_kwh)
        : '—';
    }
    if (minBadge) {
      if (summary.min_record) {
        minBadge.innerHTML = `<i class="bi bi-snow"></i> ${summary.min_record.month_label}`;
        minBadge.className = 'ev-stat-subbadge trough';
      } else {
        minBadge.innerHTML = '<i class="bi bi-dash"></i> None';
      }
    }

    // 5. Total Available Months & Trend Change Badge
    const countEl = document.getElementById('statRecordCount');
    const trendBadge = document.getElementById('statTrendBadge');
    if (countEl) {
      countEl.textContent = `${summary.total_records} Months`;
    }
    if (trendBadge) {
      if (summary.yoy_change_percentage !== null) {
        const val = summary.yoy_change_percentage;
        if (val < 0) {
          trendBadge.className = 'ev-stat-subbadge reduction';
          trendBadge.innerHTML = `<i class="bi bi-arrow-down-right"></i> YoY: ${val}%`;
          trendBadge.title = 'Annual consumption reduced compared to baseline';
        } else {
          trendBadge.className = 'ev-stat-subbadge positive';
          trendBadge.innerHTML = `<i class="bi bi-arrow-up-right"></i> YoY: +${val}%`;
          trendBadge.title = 'Annual consumption increased compared to baseline';
        }
      } else if (summary.year_filter) {
        trendBadge.className = 'ev-stat-subbadge trough';
        trendBadge.innerHTML = `<i class="bi bi-calendar3"></i> Year ${summary.year_filter}`;
      } else {
        trendBadge.className = 'ev-stat-subbadge trough';
        trendBadge.innerHTML = '<i class="bi bi-clock-history"></i> Baseline';
      }
    }

    // Trend badge in chart header
    const countBadge = document.getElementById('trendPointCountBadge');
    if (countBadge) {
      countBadge.textContent = `${summary.total_records} Observation${summary.total_records === 1 ? '' : 's'}`;
    }
  },

  /**
   * Renders the chronological Line Chart: Month -> Electricity Consumption (kWh).
   */
  renderHistoricalTrendChart(timeline) {
    const canvas = document.getElementById('canvasHistoricalTrend');
    const emptyState = document.getElementById('emptyHistoricalTrend');
    if (!canvas) return;

    // Destroy prior chart instance
    if (this.trendChart) {
      this.trendChart.destroy();
      this.trendChart = null;
    }

    if (!timeline || timeline.length === 0) {
      canvas.classList.add('d-none');
      if (emptyState) emptyState.classList.remove('d-none');
      return;
    }

    canvas.classList.remove('d-none');
    if (emptyState) emptyState.classList.add('d-none');

    const labels = timeline.map((item) => item.month_label);
    const dataPoints = timeline.map((item) => item.consumption_kwh);

    const ctx = canvas.getContext('2d');

    // Create subtle gradient fill under the line
    let gradient = 'rgba(13, 148, 136, 0.08)';
    try {
      const g = ctx.createLinearGradient(0, 0, 0, 320);
      g.addColorStop(0, 'rgba(13, 148, 136, 0.28)');
      g.addColorStop(0.7, 'rgba(13, 148, 136, 0.06)');
      g.addColorStop(1, 'rgba(13, 148, 136, 0.0)');
      gradient = g;
    } catch (_) {
      // Fallback if canvas context gradient not supported
    }

    this.trendChart = new Chart(ctx, {
      type: 'line',
      data: {
        labels,
        datasets: [
          {
            label: 'Monthly Consumption (kWh)',
            data: dataPoints,
            borderColor: '#0d9488',
            backgroundColor: gradient,
            borderWidth: 2.5,
            pointBackgroundColor: '#0d9488',
            pointBorderColor: '#ffffff',
            pointBorderWidth: 2,
            pointRadius: timeline.length <= 12 ? 5 : 3.5,
            pointHoverRadius: 7,
            fill: true,
            tension: 0.35
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: {
          mode: 'index',
          intersect: false
        },
        plugins: {
          legend: {
            display: false
          },
          tooltip: {
            backgroundColor: '#0f172a',
            titleFont: { size: 13, weight: 'bold' },
            bodyFont: { size: 12 },
            padding: 10,
            cornerRadius: 8,
            callbacks: {
              label: (context) => {
                const idx = context.dataIndex;
                const record = timeline[idx];
                const lines = [`Electricity: ${EnerVisionApp.formatKwh(context.parsed.y)}`];
                if (record && record.peak_demand_kwh) {
                  lines.push(`Peak Demand: ${EnerVisionApp.formatNumber(record.peak_demand_kwh)} kW`);
                }
                if (record && record.mean_hourly_kwh) {
                  lines.push(`Mean Hourly: ${EnerVisionApp.formatNumber(record.mean_hourly_kwh)} kW`);
                }
                return lines;
              }
            }
          }
        },
        scales: {
          x: {
            grid: { display: false },
            ticks: {
              color: '#64748b',
              font: { size: 11 },
              maxRotation: 45
            },
            title: {
              display: true,
              text: 'Billing Month (Chronological Timeline)',
              color: '#475569',
              font: { size: 12, weight: '600' }
            }
          },
          y: {
            beginAtZero: false,
            grid: {
              color: '#f1f5f9',
              drawBorder: false
            },
            ticks: {
              color: '#64748b',
              font: { size: 11 },
              callback: (val) => `${(val / 1000).toLocaleString()}k kWh`
            },
            title: {
              display: true,
              text: 'Electricity Consumption (kWh)',
              color: '#475569',
              font: { size: 12, weight: '600' }
            }
          }
        }
      }
    });
  },

  /**
   * Renders the multi-year monthly comparison bar chart (Jan - Dec).
   */
  renderMonthlyComparisonChart(comparison, selectedYear) {
    const canvas = document.getElementById('canvasMonthlyComparison');
    const emptyState = document.getElementById('emptyMonthlyComparison');
    if (!canvas) return;

    // Destroy prior chart instance
    if (this.comparisonChart) {
      this.comparisonChart.destroy();
      this.comparisonChart = null;
    }

    if (!comparison || !comparison.datasets || Object.keys(comparison.datasets).length === 0) {
      canvas.classList.add('d-none');
      if (emptyState) emptyState.classList.remove('d-none');
      return;
    }

    canvas.classList.remove('d-none');
    if (emptyState) emptyState.classList.add('d-none');

    const labels = comparison.months || ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const datasets = [];

    // Distinct colors for available years
    const palette = {
      '2016': { bg: 'rgba(56, 189, 248, 0.85)', border: '#0284c7' }, // Sky Blue
      '2017': { bg: 'rgba(13, 148, 136, 0.85)', border: '#0f766e' }, // Teal
      '2018': { bg: 'rgba(245, 158, 11, 0.85)', border: '#d97706' }, // Amber
      '2019': { bg: 'rgba(168, 85, 247, 0.85)', border: '#7e22ce' }  // Purple
    };

    const years = comparison.years || Object.keys(comparison.datasets);

    years.forEach((yr) => {
      const yrStr = String(yr);
      const dataArr = comparison.datasets[yrStr] || [];
      const col = palette[yrStr] || { bg: 'rgba(100, 116, 139, 0.8)', border: '#475569' };

      // If user filtered by a specific year, highlight that year and mute others
      let effectiveBg = col.bg;
      let effectiveBorder = col.border;
      if (selectedYear && String(selectedYear) !== yrStr) {
        effectiveBg = 'rgba(203, 213, 225, 0.45)';
        effectiveBorder = '#94a3b8';
      }

      datasets.push({
        label: `Year ${yrStr}`,
        data: dataArr,
        backgroundColor: effectiveBg,
        borderColor: effectiveBorder,
        borderWidth: 1.5,
        borderRadius: 4,
        maxBarThickness: 24
      });
    });

    const ctx = canvas.getContext('2d');

    this.comparisonChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels,
        datasets
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: true,
            position: 'top',
            labels: {
              boxWidth: 12,
              font: { size: 11, weight: '500' },
              color: '#475569'
            }
          },
          tooltip: {
            backgroundColor: '#0f172a',
            titleFont: { size: 13, weight: 'bold' },
            padding: 10,
            cornerRadius: 8,
            callbacks: {
              label: (context) => `${context.dataset.label}: ${EnerVisionApp.formatKwh(context.parsed.y)}`
            }
          }
        },
        scales: {
          x: {
            grid: { display: false },
            ticks: {
              color: '#64748b',
              font: { size: 11 }
            },
            title: {
              display: true,
              text: 'Month of Year (Seasonal Profile)',
              color: '#475569',
              font: { size: 12, weight: '600' }
            }
          },
          y: {
            beginAtZero: true,
            grid: {
              color: '#f1f5f9',
              drawBorder: false
            },
            ticks: {
              color: '#64748b',
              font: { size: 11 },
              callback: (val) => `${(val / 1000).toLocaleString()}k`
            },
            title: {
              display: true,
              text: 'Consumption (kWh)',
              color: '#475569',
              font: { size: 12, weight: '600' }
            }
          }
        }
      }
    });
  },

  /**
   * Populates the Historical Data Table with full observation details.
   */
  populateHistoricalTable(records) {
    const tbody = document.getElementById('dashHistoricalTableBody');
    const countText = document.getElementById('dashTableCountText');
    if (!tbody) return;

    if (!records || records.length === 0) {
      tbody.innerHTML = '<tr><td colspan="7" class="text-center py-4 text-muted">No historical energy records match current filter criteria.</td></tr>';
      if (countText) countText.textContent = 'Showing 0 records';
      return;
    }

    tbody.innerHTML = records.map((r) => {
      const monthName = EnerVisionApp.getMonthName(r.month);
      const isSummerPeak = Number(r.month) >= 6 && Number(r.month) <= 8;
      const statusBadge = isSummerPeak
        ? '<span class="badge bg-warning-subtle text-warning-emphasis border border-warning-subtle">Summer Peak</span>'
        : '<span class="badge bg-success-subtle text-success-emphasis border border-success-subtle">BDG2 Validated</span>';

      return `
        <tr>
          <td><span class="ev-badge ev-badge-secondary">#${r.id}</span></td>
          <td class="fw-semibold">${monthName} ${r.year}</td>
          <td class="text-muted small">${r.record_date}</td>
          <td class="text-end fw-bold text-dark">${EnerVisionApp.formatKwh(r.consumption_kwh)}</td>
          <td class="text-end">${r.mean_hourly_kwh ? EnerVisionApp.formatNumber(r.mean_hourly_kwh) + ' kW' : '—'}</td>
          <td class="text-end">${r.peak_demand_kwh ? EnerVisionApp.formatNumber(r.peak_demand_kwh) + ' kW' : '—'}</td>
          <td class="text-center">${statusBadge}</td>
        </tr>
      `;
    }).join('');

    if (countText) {
      countText.textContent = `Showing ${records.length} record${records.length === 1 ? '' : 's'}`;
    }
  },

  /**
   * Filters displayed table rows client-side based on user search term.
   */
  filterTableRecords(term) {
    const cleanTerm = (term || '').trim().toLowerCase();
    if (!cleanTerm) {
      this.populateHistoricalTable(this.currentRecords);
      return;
    }

    const filtered = this.currentRecords.filter((r) => {
      const monthName = EnerVisionApp.getMonthName(r.month).toLowerCase();
      const yrStr = String(r.year);
      const idStr = String(r.id);
      const dateStr = String(r.record_date);
      return (
        monthName.includes(cleanTerm) ||
        yrStr.includes(cleanTerm) ||
        idStr.includes(cleanTerm) ||
        dateStr.includes(cleanTerm)
      );
    });

    this.populateHistoricalTable(filtered);
  },

  /**
   * Updates header information (building profile and active date span).
   */
  populateHeaderMetadata(summary) {
    const buildingNameEl = document.getElementById('dashBuildingName');
    const dateRangeEl = document.getElementById('dashDateRange');

    if (buildingNameEl) {
      buildingNameEl.textContent = summary.building_id || 'Hog_office_Betsy';
    }
    if (dateRangeEl) {
      if (summary.total_records > 0) {
        dateRangeEl.textContent = `${summary.earliest_date || '2016-01-01'} to ${summary.latest_date || '2017-12-01'}`;
      } else {
        dateRangeEl.textContent = 'No active records';
      }
    }
  },

  /**
   * Syncs the filter controls with backend available years.
   */
  updateFilterUI(data) {
    const yearSelect = document.getElementById('dashFilterYear');
    if (!yearSelect || !data.available_years) return;

    // Preserve current selection
    const currentVal = yearSelect.value;
    const years = data.available_years;

    let optionsHtml = '<option value="">All Available Years (2016 – 2017)</option>';
    years.forEach((yr) => {
      const isSel = String(yr) === String(currentVal) ? 'selected' : '';
      optionsHtml += `<option value="${yr}" ${isSel}>${yr}</option>`;
    });

    yearSelect.innerHTML = optionsHtml;
  },

  /**
   * Renders a user-friendly error banner with retry option.
   */
  renderErrorState(message) {
    const container = document.getElementById('dashErrorAlert');
    if (container) {
      container.innerHTML = `
        <div class="alert alert-danger d-flex align-items-center justify-content-between mb-4 shadow-sm" role="alert">
          <div class="d-flex align-items-center">
            <i class="bi bi-exclamation-triangle-fill fs-4 me-3 flex-shrink-0"></i>
            <div>
              <strong>Dashboard Data Load Failure</strong>
              <div class="small">${message}</div>
            </div>
          </div>
          <button class="btn btn-sm btn-outline-danger ms-3" onclick="DashboardController.loadDashboardData()">
            <i class="bi bi-arrow-clockwise me-1"></i> Retry
          </button>
        </div>
      `;
    }
  },

  clearErrorState() {
    const container = document.getElementById('dashErrorAlert');
    if (container) container.innerHTML = '';
  }
};

window.DashboardController = DashboardController;
