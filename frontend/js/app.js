/**
 * EnerVision — Common UI Interactions and Helper Utilities
 * Provides sidebar drawer control, number/date formatting,
 * system connection check, and notification helpers.
 */

document.addEventListener('DOMContentLoaded', () => {
  EnerVisionApp.init();
});

const EnerVisionApp = {
  init() {
    this.setupSidebar();
    this.setupBackdrop();
    this.setupConnectionIndicator();
    this.setupSettingsModal();
    this.setupUserSession();
  },

  /**
   * Initializes mobile sidebar toggle and keyboard interactions
   */
  setupSidebar() {
    const toggleBtn = document.getElementById('evSidebarToggle');
    const sidebar = document.getElementById('evSidebar');
    const backdrop = document.getElementById('evSidebarBackdrop');

    if (toggleBtn && sidebar) {
      toggleBtn.addEventListener('click', () => {
        sidebar.classList.toggle('show');
        if (backdrop) backdrop.classList.toggle('show');
        const isExpanded = sidebar.classList.contains('show');
        toggleBtn.setAttribute('aria-expanded', isExpanded ? 'true' : 'false');
      });
    }

    // Close on Escape key press
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && sidebar && sidebar.classList.contains('show')) {
        sidebar.classList.remove('show');
        if (backdrop) backdrop.classList.remove('show');
        if (toggleBtn) toggleBtn.setAttribute('aria-expanded', 'false');
      }
    });
  },

  /**
   * Closes mobile sidebar when clicking on the dimmed backdrop
   */
  setupBackdrop() {
    const backdrop = document.getElementById('evSidebarBackdrop');
    const sidebar = document.getElementById('evSidebar');
    const toggleBtn = document.getElementById('evSidebarToggle');

    if (backdrop && sidebar) {
      backdrop.addEventListener('click', () => {
        sidebar.classList.remove('show');
        backdrop.classList.remove('show');
        if (toggleBtn) toggleBtn.setAttribute('aria-expanded', 'false');
      });
    }
  },

  /**
   * Periodically checks backend API status to display live connection pill
   */
  async setupConnectionIndicator() {
    const indicator = document.getElementById('evConnectionStatus');
    if (!indicator) return;

    try {
      // Light summary check
      await EnergyApi.getSummary();
      indicator.innerHTML = '<span class="ev-badge ev-badge-success"><i class="bi bi-check-circle-fill"></i> Backend Online</span>';
      indicator.title = 'PHP API and MySQL database are connected and operational';
    } catch (err) {
      indicator.innerHTML = '<span class="ev-badge ev-badge-warning"><i class="bi bi-exclamation-triangle-fill"></i> Backend Offline</span>';
      indicator.title = 'Cannot reach backend API. Ensure XAMPP Apache and MySQL are running.';
    }
  },

  /**
   * Initializes system preferences modal and unit switching
   */
  setupSettingsModal() {
    const saveBtn = document.getElementById('btnSaveSettings');
    if (!saveBtn) return;

    const unitSelect = document.getElementById('settingEnergyUnit');
    if (unitSelect) {
      const savedUnit = localStorage.getItem('enervision_energy_unit') || 'kwh';
      unitSelect.value = savedUnit;
    }

    saveBtn.addEventListener('click', () => {
      if (unitSelect) {
        localStorage.setItem('enervision_energy_unit', unitSelect.value);
      }
      const feedback = document.getElementById('settingsSaveFeedback');
      if (feedback) {
        feedback.classList.remove('d-none');
        setTimeout(() => feedback.classList.add('d-none'), 3000);
      }
      setTimeout(() => {
        const modalEl = document.getElementById('settingsModal');
        if (modalEl && window.bootstrap) {
          const modalInstance = bootstrap.Modal.getInstance(modalEl);
          if (modalInstance) modalInstance.hide();
        }
      }, 800);
    });
  },

  /**
   * Synchronizes authenticated user state across the UI and binds logout buttons
   */
  async setupUserSession() {
    try {
      if (window.AuthApi) {
        const resp = await AuthApi.me();
        if (resp && resp.data && resp.data.authenticated && resp.data.user) {
          const user = resp.data.user;
          this.applyUserToUI(user);
        } else {
          // Check sessionStorage fallback
          const stored = sessionStorage.getItem('enervision_active_user');
          if (stored) {
            try {
              this.applyUserToUI(JSON.parse(stored));
            } catch (e) { /* ignore parse error */ }
          }
        }
      }
    } catch (e) {
      // Offline or network error; keep default static display
    }

    // Bind logout handlers
    const logoutBtns = [
      document.getElementById('sidebarLogoutLink'),
      document.getElementById('menuLogoutBtn')
    ].filter(Boolean);

    logoutBtns.forEach(btn => {
      btn.addEventListener('click', async (e) => {
        e.preventDefault();
        try {
          if (window.AuthApi) {
            await AuthApi.logout();
          }
        } catch (err) { /* ignore */ }
        sessionStorage.removeItem('enervision_active_user');
        window.location.href = 'login.html';
      });
    });
  },

  /**
   * Applies user profile attributes to DOM headers and sidebar
   */
  applyUserToUI(user) {
    if (!user) return;
    const nameEls = [
      document.getElementById('sidebarUserName'),
      document.getElementById('dropdownUserName')
    ].filter(Boolean);
    nameEls.forEach(el => el.textContent = user.name || 'User');

    const emailEls = [
      document.getElementById('sidebarUserEmail'),
      document.getElementById('dropdownUserEmail')
    ].filter(Boolean);
    emailEls.forEach(el => el.textContent = user.email || '');

    const roleEl = document.getElementById('dropdownUserRole');
    if (roleEl && user.role) {
      roleEl.textContent = `Role: ${user.role.charAt(0).toUpperCase() + user.role.slice(1)}`;
    }

    const headerLabel = document.getElementById('headerUserLabel');
    if (headerLabel && user.name) {
      const firstName = user.name.split(' ')[0];
      headerLabel.textContent = firstName;
    }

    const avatarEl = document.getElementById('sidebarUserAvatar');
    if (avatarEl && user.name) {
      const parts = user.name.trim().split(/\s+/);
      const initials = parts.length >= 2 ? (parts[0][0] + parts[1][0]).toUpperCase() : parts[0].substring(0, 2).toUpperCase();
      avatarEl.textContent = initials;
    }
  },

  /**
   * Number formatters
   */
  formatKwh(val) {
    if (val === null || val === undefined || isNaN(val)) return '—';
    const num = Number(val);
    return num.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' kWh';
  },

  formatNumber(val, decimals = 2) {
    if (val === null || val === undefined || isNaN(val)) return '—';
    const num = Number(val);
    return num.toLocaleString('en-US', { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
  },

  getMonthName(monthNum) {
    const months = [
      'January', 'February', 'March', 'April', 'May', 'June',
      'July', 'August', 'September', 'October', 'November', 'December'
    ];
    const idx = parseInt(monthNum, 10) - 1;
    return months[idx] || `Month ${monthNum}`;
  },

  /**
   * Render alert banner inside container
   */
  showAlert(containerId, message, type = 'danger', dismissible = true) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} ${dismissible ? 'alert-dismissible fade show' : ''} d-flex align-items-center mb-3`;
    alertDiv.setAttribute('role', 'alert');

    let iconClass = 'bi-info-circle-fill';
    if (type === 'danger') iconClass = 'bi-exclamation-triangle-fill';
    if (type === 'success') iconClass = 'bi-check-circle-fill';
    if (type === 'warning') iconClass = 'bi-exclamation-circle-fill';

    alertDiv.innerHTML = `
      <i class="bi ${iconClass} me-2 fs-5 flex-shrink-0"></i>
      <div class="flex-grow-1">${message}</div>
      ${dismissible ? '<button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>' : ''}
    `;

    container.innerHTML = '';
    container.appendChild(alertDiv);
  }
};

window.EnerVisionApp = EnerVisionApp;
