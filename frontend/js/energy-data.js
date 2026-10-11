/**
 * EnerVision — Energy Data Page Controller
 * Handles table rendering, multi-parameter filtering (year, month, search),
 * sorting, pagination, record detail inspection modal, and robust error/empty states.
 */

document.addEventListener('DOMContentLoaded', () => {
  EnergyDataController.init();
});

const EnergyDataController = {
  state: {
    records: [],
    filteredRecords: [],
    currentPage: 1,
    pageSize: 10,
    filters: {
      year: '',
      month: '',
      search: '',
      sort: 'asc'
    }
  },

  async init() {
    this.setupEventListeners();
    await this.fetchData();
  },

  setupEventListeners() {
    // Year filter dropdown
    const yearSelect = document.getElementById('filterYear');
    if (yearSelect) {
      yearSelect.addEventListener('change', (e) => {
        this.state.filters.year = e.target.value;
        this.applyFilters();
      });
    }

    // Month filter dropdown
    const monthSelect = document.getElementById('filterMonth');
    if (monthSelect) {
      monthSelect.addEventListener('change', (e) => {
        this.state.filters.month = e.target.value;
        this.applyFilters();
      });
    }

    // Sort order dropdown
    const sortSelect = document.getElementById('filterSort');
    if (sortSelect) {
      sortSelect.addEventListener('change', (e) => {
        this.state.filters.sort = e.target.value;
        this.applyFilters();
      });
    }

    // Search input (instant client filter)
    const searchInput = document.getElementById('filterSearch');
    if (searchInput) {
      searchInput.addEventListener('input', (e) => {
        this.state.filters.search = e.target.value.trim().toLowerCase();
        this.applyFilters();
      });
    }

    // Reset filters button
    const resetBtn = document.getElementById('btnResetFilters');
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        this.resetFilters();
      });
    }
  },

  resetFilters() {
    this.state.filters = { year: '', month: '', search: '', sort: 'asc' };
    const yearSelect = document.getElementById('filterYear');
    const monthSelect = document.getElementById('filterMonth');
    const sortSelect = document.getElementById('filterSort');
    const searchInput = document.getElementById('filterSearch');

    if (yearSelect) yearSelect.value = '';
    if (monthSelect) monthSelect.value = '';
    if (sortSelect) sortSelect.value = 'asc';
    if (searchInput) searchInput.value = '';

    this.applyFilters();
  },

  async fetchData() {
    this.renderLoadingState();
    try {
      const resp = await EnergyApi.getAll({ sort: 'asc' });
      this.state.records = resp.data || [];
      this.applyFilters();
    } catch (err) {
      console.error('[Energy Data Error]', err);
      this.renderErrorState(err.message || 'Failed to retrieve energy records from backend.');
    }
  },

  applyFilters() {
    let result = [...this.state.records];

    // Filter Year
    if (this.state.filters.year) {
      const targetYear = parseInt(this.state.filters.year, 10);
      result = result.filter((r) => r.year === targetYear);
    }

    // Filter Month
    if (this.state.filters.month) {
      const targetMonth = parseInt(this.state.filters.month, 10);
      result = result.filter((r) => r.month === targetMonth);
    }

    // Filter Search Text (Month name, year, or consumption)
    if (this.state.filters.search) {
      const query = this.state.filters.search;
      result = result.filter((r) => {
        const monthName = EnerVisionApp.getMonthName(r.month).toLowerCase();
        const yearStr = String(r.year);
        const kwhStr = String(r.consumption_kwh);
        const dateStr = String(r.record_date);
        return monthName.includes(query) || yearStr.includes(query) || kwhStr.includes(query) || dateStr.includes(query);
      });
    }

    // Sorting
    result.sort((a, b) => {
      const timeA = new Date(a.record_date).getTime();
      const timeB = new Date(b.record_date).getTime();
      return this.state.filters.sort === 'desc' ? timeB - timeA : timeA - timeB;
    });

    this.state.filteredRecords = result;
    this.state.currentPage = 1;
    this.renderTable();
    this.renderPagination();
  },

  renderTable() {
    const tbody = document.getElementById('energyDataTableBody');
    const emptyState = document.getElementById('energyEmptyState');
    const errorContainer = document.getElementById('energyErrorAlert');
    const countBadge = document.getElementById('filteredCountBadge');

    if (errorContainer) errorContainer.innerHTML = '';

    if (!tbody) return;

    if (countBadge) {
      countBadge.textContent = `${this.state.filteredRecords.length} records`;
    }

    if (this.state.filteredRecords.length === 0) {
      tbody.innerHTML = '';
      if (emptyState) emptyState.classList.remove('d-none');
      return;
    }

    if (emptyState) emptyState.classList.add('d-none');

    // Slice for pagination
    const startIndex = (this.state.currentPage - 1) * this.state.pageSize;
    const pageRecords = this.state.filteredRecords.slice(startIndex, startIndex + this.state.pageSize);

    tbody.innerHTML = pageRecords.map((r) => {
      const monthName = EnerVisionApp.getMonthName(r.month);
      return `
        <tr>
          <td><span class="ev-badge ev-badge-secondary">#${r.id}</span></td>
          <td class="fw-semibold">${monthName} ${r.year}</td>
          <td class="text-muted small">${r.record_date}</td>
          <td class="ev-table-num fw-bold text-dark">${EnerVisionApp.formatKwh(r.consumption_kwh)}</td>
          <td class="ev-table-num">${r.mean_hourly_kwh ? EnerVisionApp.formatNumber(r.mean_hourly_kwh) + ' kW' : '—'}</td>
          <td class="ev-table-num">${r.peak_demand_kwh ? EnerVisionApp.formatNumber(r.peak_demand_kwh) + ' kW' : '—'}</td>
          <td class="text-muted">${r.hours_count || 720} hrs</td>
          <td class="text-end">
            <button class="btn btn-sm btn-ev-outline py-1 px-2" title="Inspect Record Details" onclick="EnergyDataController.openDetailModal(${r.id})">
              <i class="bi bi-eye"></i> View
            </button>
          </td>
        </tr>
      `;
    }).join('');
  },

  renderPagination() {
    const container = document.getElementById('energyPagination');
    const summaryText = document.getElementById('paginationSummary');
    if (!container) return;

    const total = this.state.filteredRecords.length;
    const totalPages = Math.ceil(total / this.state.pageSize) || 1;

    if (summaryText) {
      const start = total === 0 ? 0 : (this.state.currentPage - 1) * this.state.pageSize + 1;
      const end = Math.min(this.state.currentPage * this.state.pageSize, total);
      summaryText.textContent = `Showing ${start}–${end} of ${total} records`;
    }

    if (totalPages <= 1) {
      container.innerHTML = '';
      return;
    }

    let paginationHtml = '<ul class="pagination pagination-sm mb-0">';
    
    // Prev
    paginationHtml += `
      <li class="page-item ${this.state.currentPage === 1 ? 'disabled' : ''}">
        <button class="page-link" onclick="EnergyDataController.goToPage(${this.state.currentPage - 1})" aria-label="Previous">
          &laquo;
        </button>
      </li>
    `;

    // Pages
    for (let p = 1; p <= totalPages; p++) {
      paginationHtml += `
        <li class="page-item ${this.state.currentPage === p ? 'active' : ''}">
          <button class="page-link" onclick="EnergyDataController.goToPage(${p})">${p}</button>
        </li>
      `;
    }

    // Next
    paginationHtml += `
      <li class="page-item ${this.state.currentPage === totalPages ? 'disabled' : ''}">
        <button class="page-link" onclick="EnergyDataController.goToPage(${this.state.currentPage + 1})" aria-label="Next">
          &raquo;
        </button>
      </li>
    `;

    paginationHtml += '</ul>';
    container.innerHTML = paginationHtml;
  },

  goToPage(page) {
    const totalPages = Math.ceil(this.state.filteredRecords.length / this.state.pageSize) || 1;
    if (page < 1 || page > totalPages) return;
    this.state.currentPage = page;
    this.renderTable();
    this.renderPagination();
  },

  async openDetailModal(id) {
    try {
      const resp = await EnergyApi.getById(id);
      const data = resp.data;
      if (!data) return;

      document.getElementById('modalRecId').textContent = '#' + data.id;
      document.getElementById('modalRecBuilding').textContent = data.building_id;
      document.getElementById('modalRecMeter').textContent = data.meter_id;
      document.getElementById('modalRecDate').textContent = `${EnerVisionApp.getMonthName(data.month)} ${data.year} (${data.record_date})`;
      document.getElementById('modalRecConsumption').textContent = EnerVisionApp.formatKwh(data.consumption_kwh);
      document.getElementById('modalRecMean').textContent = data.mean_hourly_kwh ? EnerVisionApp.formatNumber(data.mean_hourly_kwh) + ' kW' : '—';
      document.getElementById('modalRecPeak').textContent = data.peak_demand_kwh ? EnerVisionApp.formatNumber(data.peak_demand_kwh) + ' kW' : '—';
      document.getElementById('modalRecMin').textContent = data.min_hourly_kwh ? EnerVisionApp.formatNumber(data.min_hourly_kwh) + ' kW' : '—';
      document.getElementById('modalRecStd').textContent = data.std_hourly_kwh ? EnerVisionApp.formatNumber(data.std_hourly_kwh) + ' kW' : '—';
      document.getElementById('modalRecHours').textContent = (data.hours_count || 720) + ' hours';
      document.getElementById('modalRecIndex').textContent = 'Index ' + (data.time_index || '—');

      const modalEl = document.getElementById('recordDetailModal');
      if (modalEl && window.bootstrap) {
        const modal = new bootstrap.Modal(modalEl);
        modal.show();
      }
    } catch (err) {
      alert('Failed to retrieve record details: ' + err.message);
    }
  },

  renderLoadingState() {
    const tbody = document.getElementById('energyDataTableBody');
    if (!tbody) return;
    let skeletonRows = '';
    for (let i = 0; i < 5; i++) {
      skeletonRows += `
        <tr>
          <td><span class="ev-skeleton" style="width: 35px; height: 18px;"></span></td>
          <td><span class="ev-skeleton" style="width: 110px; height: 18px;"></span></td>
          <td><span class="ev-skeleton" style="width: 85px; height: 18px;"></span></td>
          <td><span class="ev-skeleton" style="width: 120px; height: 18px;"></span></td>
          <td><span class="ev-skeleton" style="width: 75px; height: 18px;"></span></td>
          <td><span class="ev-skeleton" style="width: 75px; height: 18px;"></span></td>
          <td><span class="ev-skeleton" style="width: 60px; height: 18px;"></span></td>
          <td class="text-end"><span class="ev-skeleton" style="width: 60px; height: 24px;"></span></td>
        </tr>
      `;
    }
    tbody.innerHTML = skeletonRows;
  },

  renderErrorState(message) {
    const errorContainer = document.getElementById('energyErrorAlert');
    if (errorContainer) {
      errorContainer.innerHTML = `
        <div class="alert alert-danger d-flex align-items-center justify-content-between" role="alert">
          <div class="d-flex align-items-center">
            <i class="bi bi-exclamation-octagon-fill fs-4 me-3 flex-shrink-0"></i>
            <div>
              <strong>Failed to Load Energy Records</strong>
              <div class="small">${message}</div>
            </div>
          </div>
          <button class="btn btn-sm btn-outline-danger ms-3" onclick="EnergyDataController.fetchData()">
            <i class="bi bi-arrow-clockwise me-1"></i> Retry
          </button>
        </div>
      `;
    }
    const tbody = document.getElementById('energyDataTableBody');
    if (tbody) tbody.innerHTML = '';
  }
};

window.EnergyDataController = EnergyDataController;
