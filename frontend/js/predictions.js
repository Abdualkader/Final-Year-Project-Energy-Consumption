/**
 * EnerVision — Machine Learning Prediction Controller (Week 12 Integration)
 *
 * Connects the web frontend to the PHP backend and Python ML prediction module:
 * - Submits prediction generation requests with validated forecast horizons (1..12 months)
 * - Visualizes historical baseline alongside future predicted consumption using Chart.js
 * - Displays active forecast KPI summaries and month-by-month breakdowns
 * - Retrieves and manages persistent prediction history records from MySQL
 * - Provides detail modal inspection with historical actual-vs-predicted comparison
 */

document.addEventListener('DOMContentLoaded', () => {
  PredictionController.init();
});

const PredictionController = {
  chart: null,
  cachedPredictions: [],
  historicalRecords: [],
  activeForecastResult: null,

  async init() {
    this.bindEvents();
    await this.loadHistoricalData();
    await this.loadPredictionHistory();
  },

  /**
   * Binds user interactions for forecast generation, filtering, and detail modal.
   */
  bindEvents() {
    // 1. Forecast Generation Form
    const form = document.getElementById('predictionForm');
    if (form) {
      form.addEventListener('submit', (e) => {
        e.preventDefault();
        this.handleGeneratePrediction();
      });
    }

    // 2. Horizon Select Explanatory Helper
    const horizonSelect = document.getElementById('predHorizon');
    const horizonHelp = document.getElementById('predHorizonHelp');
    if (horizonSelect && horizonHelp) {
      horizonSelect.addEventListener('change', (e) => {
        const val = parseInt(e.target.value, 10);
        if (val === 1) {
          horizonHelp.textContent = 'Single-step forecast for the immediate next calendar month.';
        } else if (val === 3) {
          horizonHelp.textContent = 'Quarterly forecast (3 consecutive months forward).';
        } else if (val === 6) {
          horizonHelp.textContent = 'Semi-annual forecast (6 consecutive months forward).';
        } else if (val === 12) {
          horizonHelp.textContent = 'Full annual cycle forecast (12 sequential months forward).';
        } else {
          horizonHelp.textContent = `Forecasts ${val} consecutive months forward using candidate harmonic model.`;
        }
      });
    }

    // 3. History Search Input
    const searchInput = document.getElementById('historySearchInput');
    if (searchInput) {
      searchInput.addEventListener('input', (e) => {
        this.filterHistoryTable(e.target.value);
      });
    }

    // 4. Refresh History Button
    const refreshBtn = document.getElementById('btnRefreshHistory');
    if (refreshBtn) {
      refreshBtn.addEventListener('click', () => {
        this.loadPredictionHistory();
      });
    }
  },

  /**
   * Fetches historical monthly observations for chart context and comparison.
   */
  async loadHistoricalData() {
    try {
      const resp = await EnergyApi.getAll({ sort: 'asc' });
      this.historicalRecords = resp.data || [];
    } catch (err) {
      console.warn('[PredictionController] Could not load historical records for comparison:', err.message);
      this.historicalRecords = [];
    }
  },

  /**
   * Loads saved prediction records from MySQL database.
   */
  async loadPredictionHistory() {
    const tbody = document.getElementById('predictionHistoryTableBody');
    if (tbody) {
      tbody.innerHTML = `
        <tr>
          <td colspan="7" class="text-center py-4 text-muted">
            <div class="spinner-border spinner-border-sm text-secondary me-2" role="status"></div>
            Loading saved predictions from database...
          </td>
        </tr>
      `;
    }

    try {
      const resp = await PredictionApi.getHistory({ limit: 100 });
      const data = resp.data || {};
      this.cachedPredictions = data.records || [];
      this.renderHistoryTable(this.cachedPredictions);
      this.updateHistoryCount(data.total_records || this.cachedPredictions.length);

      // Render or update chart combining historical and predicted values
      this.renderComparisonChart();
    } catch (err) {
      if (tbody) {
        tbody.innerHTML = `
          <tr>
            <td colspan="7" class="text-center py-4 text-danger">
              <i class="bi bi-exclamation-triangle-fill me-2"></i>
              Failed to load prediction history: ${err.message}
            </td>
          </tr>
        `;
      }
    }
  },

  /**
   * Handles user submission to trigger Python ML inference and save results.
   */
  async handleGeneratePrediction() {
    const form = document.getElementById('predictionForm');
    const submitBtn = document.getElementById('btnGeneratePrediction');
    const alertContainer = 'predictionAlertContainer';

    // Form inputs
    const yearInput = document.getElementById('predStartYear');
    const monthSelect = document.getElementById('predStartMonth');
    const horizonSelect = document.getElementById('predHorizon');
    const notesInput = document.getElementById('predNotes');

    const year = parseInt(yearInput.value, 10);
    const month = parseInt(monthSelect.value, 10);
    const periods = parseInt(horizonSelect.value, 10);
    const notes = notesInput ? notesInput.value.trim() : '';

    // Client-side validation
    if (isNaN(year) || year < 2000 || year > 2100) {
      EnerVisionApp.showAlert(alertContainer, 'Year must be a valid number between 2000 and 2100.', 'warning');
      return;
    }

    if (isNaN(month) || month < 1 || month > 12) {
      EnerVisionApp.showAlert(alertContainer, 'Please select a valid target start month.', 'warning');
      return;
    }

    if (isNaN(periods) || periods < 1 || periods > 12) {
      EnerVisionApp.showAlert(alertContainer, 'Forecast horizon must be between 1 and 12 months.', 'warning');
      return;
    }

    // Set loading state
    const originalBtnHtml = submitBtn.innerHTML;
    submitBtn.disabled = true;
    submitBtn.innerHTML = `
      <span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
      Running Python ML Inference...
    `;

    // Clear alerts
    const alertEl = document.getElementById(alertContainer);
    if (alertEl) alertEl.innerHTML = '';

    try {
      const resp = await PredictionApi.generate({
        year,
        month,
        periods,
        notes: notes || null
      });

      const result = resp.data;
      this.activeForecastResult = result;

      // Show success feedback
      const msg = `
        <strong>Forecast Generated Successfully!</strong>
        Generated ${result.generated_count} monthly estimate(s) using <em>${result.model_name}</em> (v${result.model_version}).
        Results persisted to database.
      `;
      EnerVisionApp.showAlert(alertContainer, msg, 'success');

      // Display active forecast summary cards and breakdown
      this.renderActiveForecastResult(result);

      // Refresh prediction history from MySQL
      await this.loadPredictionHistory();

      // Scroll to active result card
      const resultCard = document.getElementById('activeForecastCard');
      if (resultCard) {
        resultCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }

    } catch (err) {
      console.error('[PredictionController] Forecast failed:', err);
      const errMsg = err.message || 'Machine learning prediction service execution failed.';
      EnerVisionApp.showAlert(alertContainer, `<strong>Prediction Failed:</strong> ${errMsg}`, 'danger');
    } finally {
      submitBtn.disabled = false;
      submitBtn.innerHTML = originalBtnHtml;
    }
  },

  /**
   * Renders the summary cards and breakdown table for the newly generated forecast.
   */
  renderActiveForecastResult(result) {
    const card = document.getElementById('activeForecastCard');
    if (!card) return;

    card.classList.remove('d-none');

    const preds = result.predictions || [];
    if (preds.length === 0) return;

    // Calculate aggregated summary metrics
    const totalKwh = preds.reduce((acc, p) => acc + Number(p.predicted_consumption_kwh || 0), 0);
    const avgKwh = totalKwh / preds.length;

    let maxPred = preds[0];
    let minPred = preds[0];
    preds.forEach((p) => {
      if (Number(p.predicted_consumption_kwh) > Number(maxPred.predicted_consumption_kwh)) maxPred = p;
      if (Number(p.predicted_consumption_kwh) < Number(minPred.predicted_consumption_kwh)) minPred = p;
    });

    // Populate header badge
    const modelBadge = document.getElementById('activeForecastModelBadge');
    if (modelBadge) {
      modelBadge.textContent = `${result.model_name} (v${result.model_version})`;
    }

    const horizonBadge = document.getElementById('activeForecastHorizonBadge');
    if (horizonBadge) {
      horizonBadge.textContent = `${result.forecast_horizon_months} Month(s) Forward`;
    }

    // KPI Values
    const totalEl = document.getElementById('activeForecastTotalKwh');
    if (totalEl) totalEl.textContent = EnerVisionApp.formatKwh(totalKwh);

    const avgEl = document.getElementById('activeForecastAvgKwh');
    if (avgEl) avgEl.textContent = EnerVisionApp.formatKwh(avgKwh);

    const peakEl = document.getElementById('activeForecastPeakMonth');
    if (peakEl) {
      peakEl.innerHTML = `${EnerVisionApp.getMonthName(maxPred.prediction_month)} ${maxPred.prediction_year} <small class="text-muted d-block">${EnerVisionApp.formatKwh(maxPred.predicted_consumption_kwh)}</small>`;
    }

    const troughEl = document.getElementById('activeForecastTroughMonth');
    if (troughEl) {
      troughEl.innerHTML = `${EnerVisionApp.getMonthName(minPred.prediction_month)} ${minPred.prediction_year} <small class="text-muted d-block">${EnerVisionApp.formatKwh(minPred.predicted_consumption_kwh)}</small>`;
    }

    // Breakdown Table Body
    const tbody = document.getElementById('activeForecastTableBody');
    if (tbody) {
      tbody.innerHTML = preds.map((p, idx) => {
        const isSummer = [6, 7, 8, 9].includes(parseInt(p.prediction_month, 10));
        const monthName = EnerVisionApp.getMonthName(p.prediction_month);
        return `
          <tr>
            <td class="fw-semibold text-muted font-monospace small">#${idx + 1}</td>
            <td class="fw-semibold text-dark">${p.prediction_date}</td>
            <td>
              ${monthName} ${p.prediction_year}
              ${isSummer ? '<span class="badge bg-warning text-dark ms-1" style="font-size: 0.7rem;">Summer Cooling</span>' : ''}
            </td>
            <td class="text-end fw-bold text-primary font-monospace">${EnerVisionApp.formatKwh(p.predicted_consumption_kwh)}</td>
            <td><span class="badge bg-success-subtle text-success border border-success-subtle">Physical (Clamped $\ge 0$)</span></td>
            <td class="text-muted small">${p.model_name} (v${p.model_version})</td>
          </tr>
        `;
      }).join('');
    }
  },

  /**
   * Renders the interactive Chart.js line graph combining historical actuals and ML predictions.
   */
  renderComparisonChart() {
    const canvas = document.getElementById('predictionComparisonChart');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Build timeline sequence: historical actuals (2016-2017) followed by predictions (2018+)
    const histPoints = this.historicalRecords.map(r => ({
      date: r.record_date,
      label: `${EnerVisionApp.getMonthName(r.month).substring(0, 3)} ${r.year}`,
      consumption: Number(r.consumption_kwh)
    }));

    // Group cached predictions by date
    const predMap = new Map();
    this.cachedPredictions.forEach(p => {
      predMap.set(p.prediction_date, Number(p.predicted_consumption_kwh));
    });

    // Sort predictions chronologically
    const sortedPredDates = Array.from(predMap.keys()).sort();

    // Combine distinct dates for X axis
    const allDates = [];
    const dateLabels = [];
    const histData = [];
    const predData = [];

    // 1. Add historical points
    histPoints.forEach(pt => {
      allDates.push(pt.date);
      dateLabels.push(pt.label);
      histData.push(pt.consumption);
      // If prediction also exists for this historical date, show it
      predData.push(predMap.has(pt.date) ? predMap.get(pt.date) : null);
    });

    // 2. Add future prediction points (dates beyond historical max date)
    const maxHistDate = histPoints.length > 0 ? histPoints[histPoints.length - 1].date : '';
    sortedPredDates.forEach(d => {
      if (!allDates.includes(d)) {
        allDates.push(d);
        const [y, m] = d.split('-');
        dateLabels.push(`${EnerVisionApp.getMonthName(parseInt(m, 10)).substring(0, 3)} ${y}`);
        histData.push(null); // No historical actual for future date
        predData.push(predMap.get(d));
      }
    });

    // Connect the last historical point to the first future prediction point for smooth visual flow
    if (histPoints.length > 0 && sortedPredDates.some(d => d > maxHistDate)) {
      const bridgeIndex = histPoints.length - 1;
      predData[bridgeIndex] = histPoints[bridgeIndex].consumption;
    }

    if (this.chart) {
      this.chart.destroy();
    }

    this.chart = new Chart(ctx, {
      type: 'line',
      data: {
        labels: dateLabels,
        datasets: [
          {
            label: 'Historical Measured Load (BDG2 Actual)',
            data: histData,
            borderColor: '#2563eb', // EnerVision Primary Blue
            backgroundColor: 'rgba(37, 99, 235, 0.08)',
            borderWidth: 2.5,
            fill: true,
            tension: 0.25,
            pointBackgroundColor: '#2563eb',
            pointRadius: 3,
            pointHoverRadius: 6,
            spanGaps: false
          },
          {
            label: 'Machine Learning Forecast Estimate (Candidate Model v2)',
            data: predData,
            borderColor: '#f59e0b', // Amber / Warning
            backgroundColor: 'rgba(245, 158, 11, 0.08)',
            borderWidth: 2.5,
            borderDash: [6, 4], // Dashed line to clearly distinguish forecast from measured reality
            fill: true,
            tension: 0.25,
            pointBackgroundColor: '#f59e0b',
            pointRadius: 4,
            pointHoverRadius: 7,
            spanGaps: true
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
            position: 'top',
            labels: {
              boxWidth: 16,
              usePointStyle: true,
              pointStyle: 'circle',
              font: {
                family: "'Inter', sans-serif",
                size: 12,
                weight: '500'
              }
            }
          },
          tooltip: {
            callbacks: {
              label: function(context) {
                const label = context.dataset.label || '';
                const val = context.parsed.y;
                if (val === null || val === undefined) return '';
                return `${label}: ${Number(val).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} kWh`;
              }
            }
          }
        },
        scales: {
          x: {
            grid: {
              display: false
            },
            ticks: {
              font: {
                size: 11
              },
              maxRotation: 45
            }
          },
          y: {
            title: {
              display: true,
              text: 'Monthly Electricity Consumption (kWh)',
              font: {
                size: 12,
                weight: '600'
              }
            },
            ticks: {
              callback: function(value) {
                return (Number(value) / 1000).toLocaleString() + 'k kWh';
              }
            },
            grid: {
              color: 'rgba(0, 0, 0, 0.05)'
            }
          }
        }
      }
    });
  },

  /**
   * Renders the persistent prediction history records table.
   */
  renderHistoryTable(records) {
    const tbody = document.getElementById('predictionHistoryTableBody');
    if (!tbody) return;

    if (!records || records.length === 0) {
      tbody.innerHTML = `
        <tr>
          <td colspan="7" class="text-center py-5 text-muted">
            <div class="mb-2"><i class="bi bi-clock-history fs-3 text-secondary"></i></div>
            <div class="fw-semibold">No Prediction Records Found</div>
            <div class="small">Use the form above to generate monthly electricity forecasts for Hog_office_Betsy.</div>
          </td>
        </tr>
      `;
      return;
    }

    tbody.innerHTML = records.map((r) => {
      const monthName = EnerVisionApp.getMonthName(r.prediction_month);
      const isSummer = [6, 7, 8, 9].includes(parseInt(r.prediction_month, 10));
      return `
        <tr>
          <td class="text-muted font-monospace small">#${r.id}</td>
          <td class="fw-semibold text-dark">${r.prediction_date}</td>
          <td>
            ${monthName} ${r.prediction_year}
            ${isSummer ? '<span class="badge bg-warning-subtle text-warning-emphasis border border-warning-subtle ms-1" style="font-size: 0.65rem;">Summer</span>' : ''}
          </td>
          <td class="text-end fw-bold font-monospace text-primary">
            ${EnerVisionApp.formatKwh(r.predicted_consumption_kwh)}
          </td>
          <td>
            <span class="badge bg-light text-dark border">
              ${r.model_name} ${r.model_version ? `<small class="text-muted">(${r.model_version})</small>` : ''}
            </span>
          </td>
          <td class="text-muted small">${r.created_at || '—'}</td>
          <td class="text-end">
            <button class="btn btn-sm btn-ev-outline py-0 px-2 btn-view-pred-detail" data-pred-id="${r.id}" title="Inspect prediction features and comparison">
              <i class="bi bi-search me-1"></i> Details
            </button>
          </td>
        </tr>
      `;
    }).join('');

    // Attach click listeners to Details buttons
    tbody.querySelectorAll('.btn-view-pred-detail').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const id = parseInt(e.currentTarget.getAttribute('data-pred-id'), 10);
        this.showPredictionDetailModal(id);
      });
    });
  },

  /**
   * Filters the prediction history table records by search query.
   */
  filterHistoryTable(query) {
    if (!query || query.trim() === '') {
      this.renderHistoryTable(this.cachedPredictions);
      return;
    }
    const q = query.toLowerCase().trim();
    const filtered = this.cachedPredictions.filter(r => {
      const monthName = EnerVisionApp.getMonthName(r.prediction_month).toLowerCase();
      const dateStr = (r.prediction_date || '').toLowerCase();
      const yearStr = String(r.prediction_year || '');
      const modelStr = (r.model_name || '').toLowerCase();
      return monthName.includes(q) || dateStr.includes(q) || yearStr.includes(q) || modelStr.includes(q);
    });
    this.renderHistoryTable(filtered);
  },

  /**
   * Updates total prediction records count badge.
   */
  updateHistoryCount(count) {
    const badge = document.getElementById('historyTotalBadge');
    if (badge) {
      badge.textContent = `${count} Record(s)`;
    }
  },

  /**
   * Retrieves single prediction record details from API and presents modal with
   * actual-vs-predicted comparison when available.
   */
  async showPredictionDetailModal(id) {
    const modalEl = document.getElementById('predictionDetailModal');
    if (!modalEl || !window.bootstrap) return;

    const modal = new bootstrap.Modal(modalEl);
    modal.show();

    const body = document.getElementById('predictionDetailModalBody');
    if (body) {
      body.innerHTML = `
        <div class="text-center py-4 text-muted">
          <div class="spinner-border spinner-border-sm text-secondary me-2" role="status"></div>
          Retrieving prediction detail record #${id}...
        </div>
      `;
    }

    try {
      const resp = await PredictionApi.getById(id);
      const d = resp.data;

      const isSummer = [6, 7, 8, 9].includes(parseInt(d.prediction_month, 10));
      const monthName = EnerVisionApp.getMonthName(d.prediction_month);

      let comparisonHtml = '';
      if (d.comparison && d.comparison.has_actual) {
        const comp = d.comparison;
        const isUnder = comp.error_kwh < 0;
        comparisonHtml = `
          <div class="card border-info bg-info-subtle mt-3">
            <div class="card-body p-3">
              <h6 class="fw-bold text-info-emphasis mb-2 d-flex align-items-center gap-1">
                <i class="bi bi-bar-chart-steps"></i> Historical Actual vs ML Prediction Comparison
              </h6>
              <div class="row g-2 text-dark small">
                <div class="col-6 col-md-3">
                  <span class="text-muted d-block">Actual Measured Load:</span>
                  <strong class="font-monospace">${EnerVisionApp.formatKwh(comp.actual_consumption_kwh)}</strong>
                </div>
                <div class="col-6 col-md-3">
                  <span class="text-muted d-block">Model Forecast:</span>
                  <strong class="font-monospace text-primary">${EnerVisionApp.formatKwh(d.predicted_consumption_kwh)}</strong>
                </div>
                <div class="col-6 col-md-3">
                  <span class="text-muted d-block">Absolute Variance:</span>
                  <strong class="font-monospace">${EnerVisionApp.formatKwh(comp.absolute_error_kwh)}</strong>
                </div>
                <div class="col-6 col-md-3">
                  <span class="text-muted d-block">Percentage Error:</span>
                  <span class="badge ${comp.percentage_error_pct < 10 ? 'bg-success' : 'bg-warning text-dark'} fs-6">
                    ${comp.percentage_error_pct}% ${isUnder ? '(Under-forecast)' : '(Over-forecast)'}
                  </span>
                </div>
              </div>
            </div>
          </div>
        `;
      } else {
        comparisonHtml = `
          <div class="alert alert-light border small text-muted mt-3 mb-0">
            <i class="bi bi-info-circle me-1"></i>
            This prediction is for a future calendar period. No historical meter observation exists yet for direct comparison.
          </div>
        `;
      }

      if (body) {
        body.innerHTML = `
          <div class="row g-3">
            <div class="col-12 col-md-6">
              <label class="form-label small text-muted mb-0">Target Prediction Period</label>
              <div class="fw-bold fs-5 text-dark">${monthName} ${d.prediction_year}</div>
              <div class="small text-muted font-monospace">${d.prediction_date}</div>
            </div>
            <div class="col-12 col-md-6 text-md-end">
              <label class="form-label small text-muted mb-0">Predicted Electricity Consumption</label>
              <div class="fw-bold fs-4 text-primary font-monospace">${EnerVisionApp.formatKwh(d.predicted_consumption_kwh)}</div>
              <span class="badge bg-secondary-subtle text-secondary-emphasis">${d.meter_id} meter</span>
            </div>
          </div>

          <hr class="my-3">

          <div class="row g-2 small">
            <div class="col-6">
              <span class="text-muted">Target Commercial Building:</span>
              <div class="fw-semibold text-dark">${d.building_id}</div>
            </div>
            <div class="col-6">
              <span class="text-muted">Machine Learning Estimator:</span>
              <div class="fw-semibold text-dark">${d.model_name} <span class="badge bg-light text-muted border">${d.model_version}</span></div>
            </div>
            <div class="col-6">
              <span class="text-muted">Created Timestamp:</span>
              <div class="text-dark font-monospace">${d.created_at || '—'}</div>
            </div>
            <div class="col-6">
              <span class="text-muted">Seasonal Indicator:</span>
              <div>${isSummer ? '<span class="badge bg-warning text-dark">Summer Cooling Surge Active</span>' : '<span class="badge bg-secondary">Baseline Non-Summer Load</span>'}</div>
            </div>
          </div>

          ${d.notes ? `
            <div class="mt-3 p-2 bg-light rounded small">
              <span class="text-muted fw-semibold">Model Provenance & Notes:</span>
              <p class="mb-0 text-muted">${d.notes}</p>
            </div>
          ` : ''}

          ${comparisonHtml}
        `;
      }

    } catch (err) {
      if (body) {
        body.innerHTML = `
          <div class="alert alert-danger mb-0">
            <i class="bi bi-exclamation-triangle-fill me-2"></i>
            Failed to retrieve prediction detail: ${err.message}
          </div>
        `;
      }
    }
  }
};

window.PredictionController = PredictionController;

