/**
 * EnerVision — Energy Data Page Controller (Week 7)
 *
 * Full Energy Data Management Module:
 * - Table rendering, multi-parameter filtering (year, month, search), sorting, pagination
 * - Single-record detail inspection modal
 * - Manual record creation (Add Modal) with client/server validation & duplicate prevention
 * - Record modification (Edit Modal) with prepared statement updates
 * - Safe record deletion with explicit confirmation dialog
 * - Secure CSV file upload & validation pipeline (All-or-Nothing vs Skip Invalid)
 * - Granular CSV import summary with row-by-row error reporting
 * - Sample CSV template generator & download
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
    },
    selectedCsvFile: null
  },

  async init() {
    this.setupFilterListeners();
    this.setupCrudFormListeners();
    this.setupCsvImportListeners();
    await this.fetchData();
  },

  /* =====================================================================
   * 1. Filters & Search Controls
   * ===================================================================== */
  setupFilterListeners() {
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

    // Filter Search Text (Month name, year, consumption, or date)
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
            <div class="ev-action-btn-group">
              <button class="btn btn-sm btn-ev-outline py-1 px-2" title="Inspect Record Details" onclick="EnergyDataController.openDetailModal(${r.id})">
                <i class="bi bi-eye"></i> View
              </button>
              <button class="btn btn-sm btn-ev-outline text-primary py-1 px-2" title="Edit Record" onclick="EnergyDataController.openEditModal(${r.id})">
                <i class="bi bi-pencil"></i> Edit
              </button>
              <button class="btn btn-sm btn-outline-danger py-1 px-2" title="Delete Record" onclick="EnergyDataController.openDeleteModal(${r.id})">
                <i class="bi bi-trash3"></i>
              </button>
            </div>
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
    
    // Previous
    paginationHtml += `
      <li class="page-item ${this.state.currentPage === 1 ? 'disabled' : ''}">
        <button class="page-link" onclick="EnergyDataController.goToPage(${this.state.currentPage - 1})" aria-label="Previous">
          &laquo;
        </button>
      </li>
    `;

    // Numeric Pages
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

  /* =====================================================================
   * 2. View Single Record Modal
   * ===================================================================== */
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
        const modal = bootstrap.Modal.getInstance(modalEl) || new bootstrap.Modal(modalEl);
        modal.show();
      }
    } catch (err) {
      alert('Failed to retrieve record details: ' + err.message);
    }
  },

  /* =====================================================================
   * 3. Add Record Workflow
   * ===================================================================== */
  setupCrudFormListeners() {
    // 3.1 Add Form Date Auto-Sync
    const addYearInput = document.getElementById('addYear');
    const addMonthSelect = document.getElementById('addMonth');
    const addDateInput = document.getElementById('addRecordDate');

    const syncAddDate = () => {
      const y = addYearInput ? addYearInput.value : '2018';
      const m = addMonthSelect ? String(addMonthSelect.value).padStart(2, '0') : '01';
      if (addDateInput) {
        addDateInput.value = `${y}-${m}-01`;
      }
    };
    if (addYearInput) addYearInput.addEventListener('input', syncAddDate);
    if (addMonthSelect) addMonthSelect.addEventListener('change', syncAddDate);

    // 3.2 Add Form Submission
    const formAdd = document.getElementById('formAddRecord');
    if (formAdd) {
      formAdd.addEventListener('submit', async (e) => {
        e.preventDefault();
        await this.submitAddRecord();
      });
    }

    // 3.3 Edit Form Date Auto-Sync
    const editYearInput = document.getElementById('editYear');
    const editMonthSelect = document.getElementById('editMonth');
    const editDateInput = document.getElementById('editRecordDate');

    const syncEditDate = () => {
      const y = editYearInput ? editYearInput.value : '';
      const m = editMonthSelect ? String(editMonthSelect.value).padStart(2, '0') : '';
      if (editDateInput && y && m) {
        editDateInput.value = `${y}-${m}-01`;
      }
    };
    if (editYearInput) editYearInput.addEventListener('input', syncEditDate);
    if (editMonthSelect) editMonthSelect.addEventListener('change', syncEditDate);

    // 3.4 Edit Form Submission
    const formEdit = document.getElementById('formEditRecord');
    if (formEdit) {
      formEdit.addEventListener('submit', async (e) => {
        e.preventDefault();
        await this.submitEditRecord();
      });
    }

    // 3.5 Delete Form Confirmation
    const btnConfirmDelete = document.getElementById('btnConfirmDeleteRecord');
    if (btnConfirmDelete) {
      btnConfirmDelete.addEventListener('click', async () => {
        await this.submitDeleteRecord();
      });
    }
  },

  async submitAddRecord() {
    const alertBox = document.getElementById('addRecordAlert');
    const btnSubmit = document.getElementById('btnSubmitAddRecord');
    if (alertBox) alertBox.innerHTML = '';

    const year = parseInt(document.getElementById('addYear')?.value, 10);
    const month = parseInt(document.getElementById('addMonth')?.value, 10);
    const consumption = parseFloat(document.getElementById('addConsumption')?.value);
    const meanHourly = document.getElementById('addMeanHourly')?.value;
    const peakDemand = document.getElementById('addPeakDemand')?.value;
    const minHourly = document.getElementById('addMinHourly')?.value;
    const stdHourly = document.getElementById('addStdHourly')?.value;
    const hoursCount = document.getElementById('addHoursCount')?.value;

    // Client-side Validation
    if (isNaN(year) || year < 2000 || year > 2100) {
      this.showModalAlert(alertBox, 'Please enter a valid calendar year between 2000 and 2100.', 'danger');
      return;
    }
    if (isNaN(month) || month < 1 || month > 12) {
      this.showModalAlert(alertBox, 'Please select a valid calendar month (1–12).', 'danger');
      return;
    }
    if (isNaN(consumption) || consumption < 0) {
      this.showModalAlert(alertBox, 'Monthly consumption must be a positive numeric value.', 'danger');
      return;
    }

    const payload = {
      building_id: 'Hog_office_Betsy',
      meter_id: 'electricity',
      year,
      month,
      consumption_kwh: consumption,
      record_date: `${year}-${String(month).padStart(2, '0')}-01`
    };

    if (meanHourly !== '' && !isNaN(parseFloat(meanHourly))) payload.mean_hourly_kwh = parseFloat(meanHourly);
    if (peakDemand !== '' && !isNaN(parseFloat(peakDemand))) payload.peak_demand_kwh = parseFloat(peakDemand);
    if (minHourly !== '' && !isNaN(parseFloat(minHourly))) payload.min_hourly_kwh = parseFloat(minHourly);
    if (stdHourly !== '' && !isNaN(parseFloat(stdHourly))) payload.std_hourly_kwh = parseFloat(stdHourly);
    if (hoursCount !== '' && !isNaN(parseInt(hoursCount, 10))) payload.hours_count = parseInt(hoursCount, 10);

    try {
      if (btnSubmit) {
        btnSubmit.disabled = true;
        btnSubmit.innerHTML = '<span class="spinner-border spinner-border-sm me-1" role="status"></span> Saving...';
      }

      const resp = await EnergyApi.create(payload);

      // Hide modal
      const modalEl = document.getElementById('addRecordModal');
      if (modalEl && window.bootstrap) {
        const modal = bootstrap.Modal.getInstance(modalEl);
        if (modal) modal.hide();
      }

      // Reset form
      document.getElementById('formAddRecord')?.reset();
      document.getElementById('addYear').value = '2018';
      document.getElementById('addRecordDate').value = '2018-01-01';

      // Refresh data
      await this.fetchData();
      this.showGlobalToast(`Record for ${EnerVisionApp.getMonthName(month)} ${year} added successfully!`, 'success');

    } catch (err) {
      console.error('[Add Record Error]', err);
      this.showModalAlert(alertBox, err.message || 'Failed to create record.', 'danger');
    } finally {
      if (btnSubmit) {
        btnSubmit.disabled = false;
        btnSubmit.innerHTML = '<i class="bi bi-check-circle me-1"></i> Save Energy Record';
      }
    }
  },

  /* =====================================================================
   * 4. Edit Record Workflow
   * ===================================================================== */
  async openEditModal(id) {
    const alertBox = document.getElementById('editRecordAlert');
    if (alertBox) alertBox.innerHTML = '';

    try {
      const resp = await EnergyApi.getById(id);
      const r = resp.data;
      if (!r) return;

      document.getElementById('editRecordId').value = r.id;
      document.getElementById('editRecordBadge').textContent = '#' + r.id;
      document.getElementById('editBuildingId').value = r.building_id;
      document.getElementById('editMeterId').value = r.meter_id;
      document.getElementById('editYear').value = r.year;
      document.getElementById('editMonth').value = r.month;
      document.getElementById('editRecordDate').value = r.record_date;
      document.getElementById('editConsumption').value = r.consumption_kwh;
      document.getElementById('editMeanHourly').value = r.mean_hourly_kwh ?? '';
      document.getElementById('editPeakDemand').value = r.peak_demand_kwh ?? '';
      document.getElementById('editMinHourly').value = r.min_hourly_kwh ?? '';
      document.getElementById('editStdHourly').value = r.std_hourly_kwh ?? '';
      document.getElementById('editHoursCount').value = r.hours_count ?? '';
      document.getElementById('editTimeIndex').value = r.time_index ?? '';

      const modalEl = document.getElementById('editRecordModal');
      if (modalEl && window.bootstrap) {
        const modal = bootstrap.Modal.getInstance(modalEl) || new bootstrap.Modal(modalEl);
        modal.show();
      }
    } catch (err) {
      alert('Failed to load record for editing: ' + err.message);
    }
  },

  async submitEditRecord() {
    const alertBox = document.getElementById('editRecordAlert');
    const btnSubmit = document.getElementById('btnSubmitEditRecord');
    if (alertBox) alertBox.innerHTML = '';

    const id = parseInt(document.getElementById('editRecordId')?.value, 10);
    const year = parseInt(document.getElementById('editYear')?.value, 10);
    const month = parseInt(document.getElementById('editMonth')?.value, 10);
    const consumption = parseFloat(document.getElementById('editConsumption')?.value);
    const meanHourly = document.getElementById('editMeanHourly')?.value;
    const peakDemand = document.getElementById('editPeakDemand')?.value;
    const minHourly = document.getElementById('editMinHourly')?.value;
    const stdHourly = document.getElementById('editStdHourly')?.value;
    const hoursCount = document.getElementById('editHoursCount')?.value;
    const timeIndex = document.getElementById('editTimeIndex')?.value;

    if (isNaN(id) || id <= 0) {
      this.showModalAlert(alertBox, 'Invalid Record ID.', 'danger');
      return;
    }
    if (isNaN(year) || year < 2000 || year > 2100) {
      this.showModalAlert(alertBox, 'Please enter a valid year between 2000 and 2100.', 'danger');
      return;
    }
    if (isNaN(month) || month < 1 || month > 12) {
      this.showModalAlert(alertBox, 'Please select a valid month (1–12).', 'danger');
      return;
    }
    if (isNaN(consumption) || consumption < 0) {
      this.showModalAlert(alertBox, 'Consumption must be a positive numeric value.', 'danger');
      return;
    }

    const payload = {
      id,
      year,
      month,
      consumption_kwh: consumption,
      record_date: `${year}-${String(month).padStart(2, '0')}-01`,
      mean_hourly_kwh: meanHourly !== '' ? parseFloat(meanHourly) : null,
      peak_demand_kwh: peakDemand !== '' ? parseFloat(peakDemand) : null,
      min_hourly_kwh: minHourly !== '' ? parseFloat(minHourly) : null,
      std_hourly_kwh: stdHourly !== '' ? parseFloat(stdHourly) : null,
      hours_count: hoursCount !== '' ? parseInt(hoursCount, 10) : null,
      time_index: timeIndex !== '' ? parseInt(timeIndex, 10) : null
    };

    try {
      if (btnSubmit) {
        btnSubmit.disabled = true;
        btnSubmit.innerHTML = '<span class="spinner-border spinner-border-sm me-1" role="status"></span> Updating...';
      }

      await EnergyApi.update(payload);

      // Hide modal
      const modalEl = document.getElementById('editRecordModal');
      if (modalEl && window.bootstrap) {
        const modal = bootstrap.Modal.getInstance(modalEl);
        if (modal) modal.hide();
      }

      await this.fetchData();
      this.showGlobalToast(`Record #${id} (${EnerVisionApp.getMonthName(month)} ${year}) updated successfully!`, 'success');

    } catch (err) {
      console.error('[Edit Record Error]', err);
      this.showModalAlert(alertBox, err.message || 'Failed to update record.', 'danger');
    } finally {
      if (btnSubmit) {
        btnSubmit.disabled = false;
        btnSubmit.innerHTML = '<i class="bi bi-save me-1"></i> Update Record';
      }
    }
  },

  /* =====================================================================
   * 5. Delete Record Workflow
   * ===================================================================== */
  openDeleteModal(id) {
    const alertBox = document.getElementById('deleteRecordAlert');
    if (alertBox) alertBox.innerHTML = '';

    const rec = this.state.records.find((r) => r.id === id);
    document.getElementById('deleteRecordId').value = id;

    const detailsEl = document.getElementById('deleteRecordDetails');
    if (detailsEl) {
      if (rec) {
        detailsEl.innerHTML = `
          <span>#${rec.id} &bull; ${EnerVisionApp.getMonthName(rec.month)} ${rec.year}</span>
          <span class="badge bg-light text-dark border ms-2">${EnerVisionApp.formatKwh(rec.consumption_kwh)}</span>
        `;
      } else {
        detailsEl.textContent = `Record ID #${id}`;
      }
    }

    const modalEl = document.getElementById('deleteConfirmModal');
    if (modalEl && window.bootstrap) {
      const modal = bootstrap.Modal.getInstance(modalEl) || new bootstrap.Modal(modalEl);
      modal.show();
    }
  },

  async submitDeleteRecord() {
    const alertBox = document.getElementById('deleteRecordAlert');
    const btnConfirm = document.getElementById('btnConfirmDeleteRecord');
    const id = parseInt(document.getElementById('deleteRecordId')?.value, 10);

    if (isNaN(id) || id <= 0) {
      this.showModalAlert(alertBox, 'Invalid Record ID for deletion.', 'danger');
      return;
    }

    try {
      if (btnConfirm) {
        btnConfirm.disabled = true;
        btnConfirm.innerHTML = '<span class="spinner-border spinner-border-sm me-1" role="status"></span> Deleting...';
      }

      await EnergyApi.delete(id);

      // Hide modal
      const modalEl = document.getElementById('deleteConfirmModal');
      if (modalEl && window.bootstrap) {
        const modal = bootstrap.Modal.getInstance(modalEl);
        if (modal) modal.hide();
      }

      await this.fetchData();
      this.showGlobalToast(`Record #${id} has been permanently deleted.`, 'success');

    } catch (err) {
      console.error('[Delete Record Error]', err);
      this.showModalAlert(alertBox, err.message || 'Failed to delete record.', 'danger');
    } finally {
      if (btnConfirm) {
        btnConfirm.disabled = false;
        btnConfirm.innerHTML = '<i class="bi bi-trash3 me-1"></i> Delete Record';
      }
    }
  },

  /* =====================================================================
   * 6. CSV Import & Validation Workflow
   * ===================================================================== */
  setupCsvImportListeners() {
    const dropzone = document.getElementById('csvDropzone');
    const fileInput = document.getElementById('csvFileInput');
    const btnRemoveFile = document.getElementById('btnRemoveSelectedFile');
    const formImport = document.getElementById('formImportCsv');
    const btnDownloadTemplate = document.getElementById('btnDownloadCsvTemplate');

    if (dropzone && fileInput) {
      // Trigger file dialog on click
      dropzone.addEventListener('click', (e) => {
        if (e.target.id === 'btnRemoveSelectedFile' || e.target.closest('#btnRemoveSelectedFile')) return;
        fileInput.click();
      });

      // Drag and drop events
      ['dragenter', 'dragover'].forEach((eventName) => {
        dropzone.addEventListener(eventName, (e) => {
          e.preventDefault();
          e.stopPropagation();
          dropzone.classList.add('dragover');
        });
      });

      ['dragleave', 'drop'].forEach((eventName) => {
        dropzone.addEventListener(eventName, (e) => {
          e.preventDefault();
          e.stopPropagation();
          dropzone.classList.remove('dragover');
        });
      });

      dropzone.addEventListener('drop', (e) => {
        const files = e.dataTransfer.files;
        if (files && files.length > 0) {
          this.handleCsvFileSelection(files[0]);
        }
      });

      fileInput.addEventListener('change', (e) => {
        const files = e.target.files;
        if (files && files.length > 0) {
          this.handleCsvFileSelection(files[0]);
        }
      });
    }

    if (btnRemoveFile) {
      btnRemoveFile.addEventListener('click', (e) => {
        e.stopPropagation();
        this.clearCsvFileSelection();
      });
    }

    if (btnDownloadTemplate) {
      btnDownloadTemplate.addEventListener('click', () => {
        this.downloadCsvTemplate();
      });
    }

    if (formImport) {
      formImport.addEventListener('submit', async (e) => {
        e.preventDefault();
        await this.submitCsvImport();
      });
    }
  },

  handleCsvFileSelection(file) {
    const alertBox = document.getElementById('csvImportAlert');
    if (alertBox) alertBox.innerHTML = '';

    if (!file.name.toLowerCase().endsWith('.csv')) {
      this.showModalAlert(alertBox, 'Only .csv files are supported. Please select a valid CSV file.', 'danger');
      this.clearCsvFileSelection();
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      this.showModalAlert(alertBox, 'File size exceeds the 5 MB limit.', 'danger');
      this.clearCsvFileSelection();
      return;
    }

    this.state.selectedCsvFile = file;

    const fileInfo = document.getElementById('csvFileSelectedInfo');
    const nameEl = document.getElementById('csvSelectedName');
    const sizeEl = document.getElementById('csvSelectedSize');

    if (nameEl) nameEl.textContent = file.name;
    if (sizeEl) sizeEl.textContent = `(${(file.size / 1024).toFixed(1)} KB)`;
    if (fileInfo) fileInfo.classList.remove('d-none');
  },

  clearCsvFileSelection() {
    this.state.selectedCsvFile = null;
    const fileInput = document.getElementById('csvFileInput');
    if (fileInput) fileInput.value = '';
    const fileInfo = document.getElementById('csvFileSelectedInfo');
    if (fileInfo) fileInfo.classList.add('d-none');
  },

  downloadCsvTemplate() {
    const sampleCsv = [
      'year,month,consumption_kwh,mean_hourly_kwh,peak_demand_kwh,hours_count',
      '2018,1,235000.500,315.861,540.250,744',
      '2018,2,228400.120,339.881,670.100,672',
      '2018,3,275000.000,369.624,750.500,744'
    ].join('\r\n');

    const blob = new Blob([sampleCsv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'enervision_energy_template.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  },

  async submitCsvImport() {
    const alertBox = document.getElementById('csvImportAlert');
    const btnSubmit = document.getElementById('btnSubmitImportCsv');
    const summaryCard = document.getElementById('csvImportSummaryCard');
    const errorContainer = document.getElementById('csvErrorContainer');
    const errorTableBody = document.getElementById('csvErrorsTableBody');

    if (alertBox) alertBox.innerHTML = '';
    if (summaryCard) summaryCard.classList.add('d-none');
    if (errorContainer) errorContainer.classList.add('d-none');
    if (errorTableBody) errorTableBody.innerHTML = '';

    if (!this.state.selectedCsvFile) {
      this.showModalAlert(alertBox, 'Please drag & drop or select a CSV file first.', 'danger');
      return;
    }

    const mode = document.querySelector('input[name="csvImportMode"]:checked')?.value || 'all_or_nothing';

    try {
      if (btnSubmit) {
        btnSubmit.disabled = true;
        btnSubmit.innerHTML = '<span class="spinner-border spinner-border-sm me-1" role="status"></span> Validating & Importing...';
      }

      const resp = await EnergyApi.importCsv(this.state.selectedCsvFile, mode);
      const summary = resp.data || {};

      this.renderCsvImportSummary(summary, alertBox);

      // Refresh table if records were imported
      if (summary.imported_rows > 0) {
        await this.fetchData();
        this.showGlobalToast(`CSV Import Complete: ${summary.imported_rows} record(s) imported.`, 'success');
      }

    } catch (err) {
      console.error('[CSV Import Error]', err);
      // If error payload has audit summary
      if (err.errors && typeof err.errors === 'object' && err.errors.total_rows_read !== undefined) {
        this.renderCsvImportSummary(err.errors, alertBox);
      } else {
        this.showModalAlert(alertBox, err.message || 'CSV Import failed.', 'danger');
      }
    } finally {
      if (btnSubmit) {
        btnSubmit.disabled = false;
        btnSubmit.innerHTML = '<i class="bi bi-upload me-1"></i> Upload & Process CSV';
      }
    }
  },

  renderCsvImportSummary(summary, alertBox) {
    const summaryCard = document.getElementById('csvImportSummaryCard');
    const badge = document.getElementById('csvSummaryStatusBadge');
    const countTotal = document.getElementById('csvCountTotal');
    const countValid = document.getElementById('csvCountValid');
    const countImported = document.getElementById('csvCountImported');
    const countDuplicates = document.getElementById('csvCountDuplicates');
    const countInvalid = document.getElementById('csvCountInvalid');
    const errorContainer = document.getElementById('csvErrorContainer');
    const errorTableBody = document.getElementById('csvErrorsTableBody');

    if (summaryCard) summaryCard.classList.remove('d-none');

    const total = summary.total_rows_read ?? 0;
    const valid = summary.valid_rows ?? 0;
    const imported = summary.imported_rows ?? 0;
    const duplicates = summary.duplicate_rows ?? 0;
    const invalid = summary.invalid_rows ?? 0;
    const status = summary.status ?? (summary.success ? 'completed' : 'rejected');

    if (countTotal) countTotal.textContent = total;
    if (countValid) countValid.textContent = valid;
    if (countImported) countImported.textContent = imported;
    if (countDuplicates) countDuplicates.textContent = duplicates;
    if (countInvalid) countInvalid.textContent = invalid;

    if (badge) {
      if (status === 'completed') {
        badge.className = 'ev-badge ev-badge-success';
        badge.textContent = 'Completed (100%)';
      } else if (status === 'partial') {
        badge.className = 'ev-badge ev-badge-warning';
        badge.textContent = 'Partial Import';
      } else {
        badge.className = 'ev-badge ev-badge-danger';
        badge.textContent = 'Import Rejected';
      }
    }

    // Top status message
    if (alertBox) {
      const alertType = status === 'completed' ? 'success' : (status === 'partial' ? 'warning' : 'danger');
      this.showModalAlert(alertBox, summary.message || 'Import processed.', alertType);
    }

    // Render row validation error list if present
    if (summary.errors && summary.errors.length > 0 && errorContainer && errorTableBody) {
      errorContainer.classList.remove('d-none');
      errorTableBody.innerHTML = summary.errors.map((err) => {
        return `
          <tr>
            <td class="fw-bold">Line ${err.row || '—'}</td>
            <td><code>${err.field || 'general'}</code></td>
            <td class="text-danger">${err.message || 'Validation error'}</td>
          </tr>
        `;
      }).join('');
    }
  },

  /* =====================================================================
   * Helpers
   * ===================================================================== */
  showModalAlert(container, message, type = 'info') {
    if (!container) return;
    const icon = type === 'success' ? 'check-circle' : (type === 'warning' ? 'exclamation-triangle' : 'exclamation-octagon');
    container.innerHTML = `
      <div class="alert alert-${type} alert-dismissible fade show small d-flex align-items-center mb-3" role="alert">
        <i class="bi bi-${icon}-fill me-2 fs-5 flex-shrink-0"></i>
        <div>${message}</div>
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
      </div>
    `;
  },

  showGlobalToast(message, type = 'success') {
    const errorContainer = document.getElementById('energyErrorAlert');
    if (!errorContainer) return;
    const icon = type === 'success' ? 'check-circle' : 'info-circle';
    errorContainer.innerHTML = `
      <div class="alert alert-${type} alert-dismissible fade show d-flex align-items-center mb-3" role="alert">
        <i class="bi bi-${icon}-fill me-2 fs-5 flex-shrink-0"></i>
        <div><strong>Notice:</strong> ${message}</div>
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
      </div>
    `;
    setTimeout(() => {
      errorContainer.innerHTML = '';
    }, 6000);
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
          <td class="text-end"><span class="ev-skeleton" style="width: 90px; height: 24px;"></span></td>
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
