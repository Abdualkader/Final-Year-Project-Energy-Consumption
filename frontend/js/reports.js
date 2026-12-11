/**
 * EnerVision — Reports Controller (Week 13 & 14 Final Release)
 *
 * Implements interactive energy reporting, comparative summaries,
 * Chart.js visualizations, CSV export, print layouts, and MySQL report persistence.
 */

document.addEventListener('DOMContentLoaded', () => {
  ReportController.init();
});

const ReportController = {
  chart: null,
  activeReportData: null,
  savedReports: [],

  async init() {
    this.bindEvents();
    // Default load: 24-month historical summary
    await this.generateReport();
    await this.loadSavedReports();
  },

  /**
   * Binds UI interactions for report type switching, generation, saving, and export.
   */
  bindEvents() {
    // 1. Report Type Switcher
    const typeSelect = document.getElementById('reportTypeSelect');
    if (typeSelect) {
      typeSelect.addEventListener('change', (e) => {
        this.toggleReportTypeInputs(e.target.value);
      });
    }

    // 2. Generate Report Form
    const form = document.getElementById('reportFilterForm');
    if (form) {
      form.addEventListener('submit', (e) => {
        e.preventDefault();
        this.generateReport();
      });
    }

    // 3. Print / Save as PDF Button
    const printBtn = document.getElementById('btnPrintReport');
    if (printBtn) {
      printBtn.addEventListener('click', () => {
        window.print();
      });
    }

    // 4. Export CSV Button
    const exportCsvBtn = document.getElementById('btnExportReportCsv');
    if (exportCsvBtn) {
      exportCsvBtn.addEventListener('click', () => {
        this.exportReportCsv();
      });
    }

    // 5. Save Report Modal / Form
    const saveReportBtn = document.getElementById('btnSaveReportSubmit');
    if (saveReportBtn) {
      saveReportBtn.addEventListener('click', () => {
        this.saveCurrentReport();
      });
    }

    // 6. Refresh Saved Reports
    const refreshSavedBtn = document.getElementById('btnRefreshSavedReports');
    if (refreshSavedBtn) {
      refreshSavedBtn.addEventListener('click', () => {
        this.loadSavedReports();
      });
    }
  },

  /**
   * Toggles input fields between monthly summary (date ranges) and prediction comparison (year selector).
   */
  toggleReportTypeInputs(type) {
    const dateRangeGroup = document.getElementById('reportDateRangeGroup');
    const predYearGroup = document.getElementById('reportPredYearGroup');
    const tariffGroup = document.getElementById('reportTariffGroup');

    if (type === 'prediction_comparison') {
      if (dateRangeGroup) dateRangeGroup.classList.add('d-none');
      if (predYearGroup) predYearGroup.classList.remove('d-none');
      if (tariffGroup) tariffGroup.classList.add('d-none');
    } else {
      if (dateRangeGroup) dateRangeGroup.classList.remove('d-none');
      if (predYearGroup) predYearGroup.classList.add('d-none');
      if (tariffGroup) tariffGroup.classList.remove('d-none');
    }
  },

  /**
   * Fetches report data from API and renders KPI metrics, charts, and breakdown table.
   */
  async generateReport() {
    const typeSelect = document.getElementById('reportTypeSelect');
    const type = typeSelect ? typeSelect.value : 'monthly_summary';
    const generateBtn = document.getElementById('btnGenerateReport');
    const originalBtnText = generateBtn ? generateBtn.innerHTML : '';

    if (generateBtn) {
      generateBtn.disabled = true;
      generateBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span> Generating...';
    }

    try {
      let params = { type };
      if (type === 'prediction_comparison') {
        const yearInput = document.getElementById('reportPredYear');
        params.year = yearInput ? parseInt(yearInput.value, 10) : 2018;
      } else {
        const startInput = document.getElementById('reportStartDate');
        const endInput = document.getElementById('reportEndDate');
        const tariffInput = document.getElementById('reportTariff');

        params.start_date = startInput && startInput.value ? startInput.value : '2016-01-01';
        params.end_date = endInput && endInput.value ? endInput.value : '2017-12-01';
        params.tariff = tariffInput && tariffInput.value ? parseFloat(tariffInput.value) : 0.12;
      }

      const resp = await ReportApi.generate(params);
      this.activeReportData = resp.data;

      if (type === 'prediction_comparison') {
        this.renderPredictionComparisonView(resp.data);
      } else {
        this.renderMonthlySummaryView(resp.data);
      }

      // Enable export and save buttons
      const exportBtn = document.getElementById('btnExportReportCsv');
      const saveModalBtn = document.getElementById('btnOpenSaveModal');
      const printBtn = document.getElementById('btnPrintReport');
      if (exportBtn) exportBtn.disabled = false;
      if (saveModalBtn) saveModalBtn.disabled = false;
      if (printBtn) printBtn.disabled = false;

    } catch (err) {
      console.error('[ReportController] Generation error:', err);
      EnerVisionApp.showAlert('reportAlertContainer', `Failed to generate report: ${err.message}`, 'danger');
    } finally {
      if (generateBtn) {
        generateBtn.disabled = false;
        generateBtn.innerHTML = originalBtnText;
      }
    }
  },

  /**
   * Renders UI for Monthly Summary report.
   */
  renderMonthlySummaryView(data) {
    // 1. Update Title and Subtitle
    const titleEl = document.getElementById('renderedReportTitle');
    const metaEl = document.getElementById('renderedReportMeta');
    if (titleEl) titleEl.textContent = `Monthly Energy Consumption Summary (${data.start_date} to ${data.end_date})`;
    if (metaEl) {
      metaEl.innerHTML = `
        <span class="badge bg-primary me-2"><i class="bi bi-building me-1"></i> ${data.building_id}</span>
        <span class="badge bg-secondary me-2"><i class="bi bi-clock me-1"></i> ${data.record_count} Observations</span>
        <span class="text-muted small">Generated on ${new Date().toLocaleDateString()}</span>
      `;
    }

    // 2. Render 4 KPI Cards
    const kpiRow = document.getElementById('reportKpiRow');
    if (kpiRow) {
      kpiRow.innerHTML = `
        <div class="col-12 col-sm-6 col-xl-3">
          <div class="ev-card p-3 h-100">
            <div class="text-muted small text-uppercase fw-bold">Total Consumption</div>
            <div class="fs-4 fw-bold text-primary mt-1">${EnerVisionApp.formatKwh(data.total_consumption_kwh)}</div>
            <div class="small text-muted mt-1"><i class="bi bi-lightning-charge"></i> Across ${data.record_count} Months</div>
          </div>
        </div>
        <div class="col-12 col-sm-6 col-xl-3">
          <div class="ev-card p-3 h-100">
            <div class="text-muted small text-uppercase fw-bold">Monthly Average</div>
            <div class="fs-4 fw-bold text-success mt-1">${EnerVisionApp.formatKwh(data.average_monthly_kwh)}</div>
            <div class="small text-muted mt-1"><i class="bi bi-bar-chart"></i> Baseline Mean</div>
          </div>
        </div>
        <div class="col-12 col-sm-6 col-xl-3">
          <div class="ev-card p-3 h-100">
            <div class="text-muted small text-uppercase fw-bold">Peak Recorded Demand</div>
            <div class="fs-4 fw-bold text-danger mt-1">${Number(data.peak_demand_kw).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})} kW</div>
            <div class="small text-muted mt-1"><i class="bi bi-arrow-up-circle"></i> Maximum Chiller Load</div>
          </div>
        </div>
        <div class="col-12 col-sm-6 col-xl-3">
          <div class="ev-card p-3 h-100">
            <div class="text-muted small text-uppercase fw-bold">Estimated Utility Cost</div>
            <div class="fs-4 fw-bold text-dark mt-1">$${Number(data.estimated_cost_usd).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}</div>
            <div class="small text-muted mt-1"><i class="bi bi-cash-coin"></i> Tariff: $${data.tariff_rate}/kWh</div>
          </div>
        </div>
      `;
    }

    // 3. Render Chart
    this.renderSummaryChart(data.records);

    // 4. Render Table
    const thead = document.getElementById('reportTableHead');
    const tbody = document.getElementById('reportTableBody');
    if (thead) {
      thead.innerHTML = `
        <tr>
          <th>Date</th>
          <th>Year-Month</th>
          <th class="text-end">Consumption (kWh)</th>
          <th class="text-end">Mean Load (kW)</th>
          <th class="text-end">Peak Demand (kW)</th>
          <th class="text-end">Est. Cost (USD)</th>
        </tr>
      `;
    }

    if (tbody) {
      if (!data.records || data.records.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="text-center py-4 text-muted">No records found for selected date range.</td></tr>';
        return;
      }

      tbody.innerHTML = data.records.map(r => `
        <tr>
          <td class="fw-semibold">${r.record_date}</td>
          <td>${r.year}-${String(r.month).padStart(2, '0')}</td>
          <td class="text-end fw-bold text-primary">${Number(r.consumption_kwh).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>
          <td class="text-end">${r.mean_hourly_kwh !== null ? Number(r.mean_hourly_kwh).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) : '—'}</td>
          <td class="text-end">${r.peak_demand_kwh !== null ? Number(r.peak_demand_kwh).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) : '—'}</td>
          <td class="text-end text-success fw-semibold">$${Number(r.estimated_cost).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>
        </tr>
      `).join('');
    }
  },

  /**
   * Renders UI for Prediction Comparison report.
   */
  renderPredictionComparisonView(data) {
    const titleEl = document.getElementById('renderedReportTitle');
    const metaEl = document.getElementById('renderedReportMeta');
    if (titleEl) titleEl.textContent = `Forecast vs. Historical Baseline Analysis (${data.prediction_year} vs. ${data.baseline_year})`;
    if (metaEl) {
      metaEl.innerHTML = `
        <span class="badge bg-primary me-2"><i class="bi bi-cpu me-1"></i> ${data.model_name} v${data.model_version}</span>
        <span class="badge bg-secondary me-2"><i class="bi bi-calendar3 me-1"></i> ${data.month_count} Months Horizon</span>
        <span class="text-muted small">Generated on ${new Date().toLocaleDateString()}</span>
      `;
    }

    // 2. Render 4 KPI Cards
    const kpiRow = document.getElementById('reportKpiRow');
    if (kpiRow) {
      const varianceBadgeClass = data.net_difference_pct > 0 ? 'text-danger' : 'text-success';
      const varianceSign = data.net_difference_pct > 0 ? '+' : '';

      kpiRow.innerHTML = `
        <div class="col-12 col-sm-6 col-xl-3">
          <div class="ev-card p-3 h-100">
            <div class="text-muted small text-uppercase fw-bold">Total Predicted (${data.prediction_year})</div>
            <div class="fs-4 fw-bold text-primary mt-1">${EnerVisionApp.formatKwh(data.total_predicted_kwh)}</div>
            <div class="small text-muted mt-1"><i class="bi bi-graph-up-arrow"></i> ML Forecasted Demand</div>
          </div>
        </div>
        <div class="col-12 col-sm-6 col-xl-3">
          <div class="ev-card p-3 h-100">
            <div class="text-muted small text-uppercase fw-bold">Baseline Actual (${data.baseline_year})</div>
            <div class="fs-4 fw-bold text-secondary mt-1">${EnerVisionApp.formatKwh(data.total_baseline_kwh)}</div>
            <div class="small text-muted mt-1"><i class="bi bi-calendar-check"></i> Ground Truth Meter</div>
          </div>
        </div>
        <div class="col-12 col-sm-6 col-xl-3">
          <div class="ev-card p-3 h-100">
            <div class="text-muted small text-uppercase fw-bold">Net Variance (kWh)</div>
            <div class="fs-4 fw-bold ${varianceBadgeClass} mt-1">${varianceSign}${Number(data.net_difference_kwh).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})} kWh</div>
            <div class="small text-muted mt-1"><i class="bi bi-arrow-left-right"></i> Delta (Forecast - Actual)</div>
          </div>
        </div>
        <div class="col-12 col-sm-6 col-xl-3">
          <div class="ev-card p-3 h-100">
            <div class="text-muted small text-uppercase fw-bold">Annual Variance (%)</div>
            <div class="fs-4 fw-bold ${varianceBadgeClass} mt-1">${varianceSign}${data.net_difference_pct}%</div>
            <div class="small text-muted mt-1"><i class="bi bi-percent"></i> Percentage Drift</div>
          </div>
        </div>
      `;
    }

    // 3. Render Comparison Chart
    this.renderComparisonChart(data.comparison, data.prediction_year, data.baseline_year);

    // 4. Render Table
    const thead = document.getElementById('reportTableHead');
    const tbody = document.getElementById('reportTableBody');
    if (thead) {
      thead.innerHTML = `
        <tr>
          <th>Month</th>
          <th>Date</th>
          <th class="text-end">Predicted (${data.prediction_year})</th>
          <th class="text-end">Actual Baseline (${data.baseline_year})</th>
          <th class="text-end">Difference (kWh)</th>
          <th class="text-end">Variance (%)</th>
        </tr>
      `;
    }

    if (tbody) {
      if (!data.comparison || data.comparison.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="text-center py-4 text-muted">No prediction records found for selected year.</td></tr>';
        return;
      }

      tbody.innerHTML = data.comparison.map(c => {
        const diffClass = c.difference_pct > 0 ? 'text-danger' : (c.difference_pct < 0 ? 'text-success' : 'text-muted');
        const sign = c.difference_pct > 0 ? '+' : '';
        const monthNames = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

        return `
          <tr>
            <td class="fw-semibold">${monthNames[c.month]} (${c.month})</td>
            <td>${c.prediction_date}</td>
            <td class="text-end fw-bold text-primary">${Number(c.predicted_consumption_kwh).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>
            <td class="text-end fw-semibold text-secondary">${c.baseline_consumption_kwh !== null ? Number(c.baseline_consumption_kwh).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) : '—'}</td>
            <td class="text-end ${diffClass}">${c.difference_kwh !== null ? sign + Number(c.difference_kwh).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) : '—'}</td>
            <td class="text-end ${diffClass} fw-bold">${c.difference_pct !== null ? sign + c.difference_pct + '%' : '—'}</td>
          </tr>
        `;
      }).join('');
    }
  },

  /**
   * Renders Chart.js line and bar graph for monthly summary.
   */
  renderSummaryChart(records) {
    const canvas = document.getElementById('reportChartCanvas');
    if (!canvas) return;

    if (this.chart) {
      this.chart.destroy();
    }

    const labels = records.map(r => `${r.year}-${String(r.month).padStart(2, '0')}`);
    const consumptions = records.map(r => r.consumption_kwh);
    const demands = records.map(r => r.peak_demand_kwh);

    this.chart = new Chart(canvas, {
      type: 'bar',
      data: {
        labels,
        datasets: [
          {
            label: 'Monthly Consumption (kWh)',
            data: consumptions,
            backgroundColor: 'rgba(30, 58, 138, 0.75)',
            borderColor: 'rgb(30, 58, 138)',
            borderWidth: 1,
            yAxisID: 'y'
          },
          {
            label: 'Peak Demand (kW)',
            data: demands,
            type: 'line',
            borderColor: 'rgb(220, 38, 38)',
            backgroundColor: 'rgba(220, 38, 38, 0.1)',
            borderWidth: 2,
            tension: 0.3,
            fill: false,
            yAxisID: 'y1'
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: 'top' },
          tooltip: {
            callbacks: {
              label: (ctx) => {
                if (ctx.dataset.yAxisID === 'y1') {
                  return `Peak Demand: ${ctx.parsed.y.toLocaleString()} kW`;
                }
                return `Consumption: ${ctx.parsed.y.toLocaleString()} kWh`;
              }
            }
          }
        },
        scales: {
          y: {
            type: 'linear',
            position: 'left',
            title: { display: true, text: 'Energy (kWh)' },
            beginAtZero: true
          },
          y1: {
            type: 'linear',
            position: 'right',
            title: { display: true, text: 'Demand (kW)' },
            grid: { drawOnChartArea: false },
            beginAtZero: true
          }
        }
      }
    });
  },

  /**
   * Renders Chart.js comparison chart (Forecast vs Baseline).
   */
  renderComparisonChart(comparison, predYear, baseYear) {
    const canvas = document.getElementById('reportChartCanvas');
    if (!canvas) return;

    if (this.chart) {
      this.chart.destroy();
    }

    const monthNames = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const labels = comparison.map(c => monthNames[c.month]);
    const predData = comparison.map(c => c.predicted_consumption_kwh);
    const baseData = comparison.map(c => c.baseline_consumption_kwh);

    this.chart = new Chart(canvas, {
      type: 'bar',
      data: {
        labels,
        datasets: [
          {
            label: `Forecast ${predYear} (kWh)`,
            data: predData,
            backgroundColor: 'rgba(217, 119, 6, 0.8)',
            borderColor: 'rgb(217, 119, 6)',
            borderWidth: 1
          },
          {
            label: `Actual Baseline ${baseYear} (kWh)`,
            data: baseData,
            backgroundColor: 'rgba(59, 130, 246, 0.7)',
            borderColor: 'rgb(59, 130, 246)',
            borderWidth: 1
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: 'top' },
          tooltip: {
            callbacks: {
              label: (ctx) => `${ctx.dataset.label}: ${ctx.parsed.y.toLocaleString()} kWh`
            }
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            title: { display: true, text: 'Electricity Consumption (kWh)' }
          }
        }
      }
    });
  },

  /**
   * Generates and downloads a CSV file containing active report rows.
   */
  exportReportCsv() {
    if (!this.activeReportData) return;

    const data = this.activeReportData;
    let csvContent = 'data:text/csv;charset=utf-8,';

    if (data.report_type === 'prediction_comparison') {
      csvContent += 'Month,Prediction_Date,Predicted_kWh,Baseline_Year,Baseline_kWh,Difference_kWh,Variance_Pct\r\n';
      data.comparison.forEach(c => {
        csvContent += `${c.month},${c.prediction_date},${c.predicted_consumption_kwh},${c.baseline_year},${c.baseline_consumption_kwh || ''},${c.difference_kwh || ''},${c.difference_pct || ''}\r\n`;
      });
    } else {
      csvContent += 'Record_Date,Year,Month,Consumption_kWh,Mean_Hourly_kW,Peak_Demand_kW,Estimated_Cost_USD\r\n';
      data.records.forEach(r => {
        csvContent += `${r.record_date},${r.year},${r.month},${r.consumption_kwh},${r.mean_hourly_kwh || ''},${r.peak_demand_kwh || ''},${r.estimated_cost}\r\n`;
      });
    }

    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    const filename = `EnerVision_Report_${data.report_type}_${new Date().toISOString().slice(0, 10)}.csv`;
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  },

  /**
   * Persists active report snapshot into MySQL `reports` table.
   */
  async saveCurrentReport() {
    if (!this.activeReportData) return;

    const titleInput = document.getElementById('saveReportTitle');
    const title = titleInput && titleInput.value.trim() ? titleInput.value.trim() : `Report Snapshot ${new Date().toLocaleDateString()}`;
    const submitBtn = document.getElementById('btnSaveReportSubmit');

    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span> Saving...';
    }

    try {
      const summaryText = JSON.stringify({
        total_kwh: this.activeReportData.total_consumption_kwh || this.activeReportData.total_predicted_kwh,
        record_count: this.activeReportData.record_count || this.activeReportData.month_count,
        summary_kpi: this.activeReportData.estimated_cost_usd || this.activeReportData.net_difference_pct
      });

      await ReportApi.save({
        report_title: title,
        report_type: this.activeReportData.report_type,
        start_date: this.activeReportData.start_date || `${this.activeReportData.prediction_year}-01-01`,
        end_date: this.activeReportData.end_date || `${this.activeReportData.prediction_year}-12-01`,
        summary_text: summaryText
      });

      // Close modal
      const modalEl = document.getElementById('saveReportModal');
      if (modalEl && window.bootstrap && window.bootstrap.Modal) {
        const modal = window.bootstrap.Modal.getInstance(modalEl);
        if (modal) modal.hide();
      }

      EnerVisionApp.showAlert('reportAlertContainer', 'Report saved to database successfully!', 'success');
      await this.loadSavedReports();

    } catch (err) {
      console.error('[ReportController] Save report error:', err);
      EnerVisionApp.showAlert('reportAlertContainer', `Failed to save report: ${err.message}`, 'danger');
    } finally {
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Save Report';
      }
    }
  },

  /**
   * Loads saved reports from MySQL and populates the history table.
   */
  async loadSavedReports() {
    const tbody = document.getElementById('savedReportsTableBody');
    if (!tbody) return;

    try {
      const resp = await ReportApi.getAll();
      this.savedReports = resp.data || [];

      if (this.savedReports.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="text-center py-3 text-muted">No saved reports in database. Click "Save Report" above to store a snapshot.</td></tr>';
        return;
      }

      tbody.innerHTML = this.savedReports.map(r => `
        <tr>
          <td><i class="bi bi-file-earmark-bar-graph text-primary me-2"></i><strong>${r.report_title}</strong></td>
          <td><span class="badge ${r.report_type === 'prediction_comparison' ? 'bg-warning text-dark' : 'bg-primary'}">${r.report_type}</span></td>
          <td class="small text-muted">${r.start_date} to ${r.end_date}</td>
          <td class="small">${r.author_name || 'System Analyst'}</td>
          <td class="small text-muted">${r.created_at}</td>
          <td class="text-end">
            <button class="btn btn-sm btn-outline-danger" onclick="ReportController.deleteSavedReport(${r.id})" title="Delete report">
              <i class="bi bi-trash"></i>
            </button>
          </td>
        </tr>
      `).join('');

    } catch (err) {
      console.warn('[ReportController] Could not load saved reports:', err.message);
      tbody.innerHTML = `<tr><td colspan="6" class="text-center text-muted py-3">Could not load saved reports: ${err.message}</td></tr>`;
    }
  },

  /**
   * Deletes a saved report by ID.
   */
  async deleteSavedReport(id) {
    if (!confirm(`Are you sure you want to delete report #${id}?`)) return;

    try {
      await ReportApi.delete(id);
      EnerVisionApp.showAlert('reportAlertContainer', `Report #${id} deleted successfully.`, 'info');
      await this.loadSavedReports();
    } catch (err) {
      console.error('[ReportController] Delete error:', err);
      EnerVisionApp.showAlert('reportAlertContainer', `Failed to delete report: ${err.message}`, 'danger');
    }
  }
};

window.ReportController = ReportController;

