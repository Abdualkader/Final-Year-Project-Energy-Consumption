/**
 * EnerVision — Reusable API Communication Client
 * Handles HTTP requests, JSON envelope parsing, loading states,
 * and unified error dispatching for the PHP backend.
 */

class ApiError extends Error {
  constructor(message, status = 500, errors = {}) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.errors = errors;
  }
}

class ApiClient {
  constructor() {
    this.baseUrl = this._detectBaseUrl();
    this.activeRequests = 0;
    this.loadingListeners = [];
  }

  /**
   * Automatically determines the API root URL based on current window location
   */
  _detectBaseUrl() {
    const pathname = window.location.pathname;
    if (pathname.includes('/enervision/')) {
      const idx = pathname.indexOf('/enervision/');
      return pathname.substring(0, idx) + '/enervision/backend/api';
    }
    const frontendIdx = pathname.indexOf('/frontend/');
    if (frontendIdx !== -1) {
      return pathname.substring(0, frontendIdx) + '/backend/api';
    }
    // Relative fallback for direct file opening or non-standard paths
    return '../../backend/api';
  }

  /**
   * Set custom base URL if required
   */
  setBaseUrl(url) {
    this.baseUrl = url.replace(/\/$/, '');
  }

  /**
   * Register listener for global loading state changes
   * @param {function(boolean, number): void} callback
   */
  onLoading(callback) {
    if (typeof callback === 'function') {
      this.loadingListeners.push(callback);
    }
  }

  _notifyLoading() {
    const isLoading = this.activeRequests > 0;
    this.loadingListeners.forEach((cb) => cb(isLoading, this.activeRequests));
  }

  /**
   * Core request dispatcher with JSON parsing and standardized error handling
   */
  async request(endpoint, options = {}) {
    const method = (options.method || 'GET').toUpperCase();
    let url = `${this.baseUrl}/${endpoint.replace(/^\//, '')}`;

    // Handle query parameters
    if (options.params && Object.keys(options.params).length > 0) {
      const cleanParams = new URLSearchParams();
      Object.entries(options.params).forEach(([key, val]) => {
        if (val !== null && val !== undefined && val !== '') {
          cleanParams.append(key, val);
        }
      });
      const queryString = cleanParams.toString();
      if (queryString) {
        url += (url.includes('?') ? '&' : '?') + queryString;
      }
    }

    const headers = {
      'Accept': 'application/json',
      ...(options.headers || {})
    };

    const fetchConfig = {
      method,
      headers,
      credentials: 'same-origin'
    };

    if (options.data && (method === 'POST' || method === 'PUT' || method === 'DELETE')) {
      if (typeof FormData !== 'undefined' && options.data instanceof FormData) {
        // Let browser set multipart/form-data header and boundary automatically
        fetchConfig.body = options.data;
      } else {
        headers['Content-Type'] = 'application/json; charset=UTF-8';
        fetchConfig.body = JSON.stringify(options.data);
      }
    }

    this.activeRequests++;
    this._notifyLoading();

    try {
      const response = await fetch(url, fetchConfig);
      let payload = null;

      const contentType = response.headers.get('content-type') || '';
      if (contentType.includes('application/json')) {
        payload = await response.json();
      } else {
        const text = await response.text();
        throw new ApiError('Unexpected non-JSON response from server.', response.status, { raw: text });
      }

      if (!response.ok || payload.success === false) {
        const message = payload.message || `Request failed with HTTP status ${response.status}`;
        throw new ApiError(message, response.status, payload.errors || {});
      }

      return payload;
    } catch (err) {
      if (err instanceof ApiError) {
        throw err;
      }
      // Network connectivity or browser fetch failure
      throw new ApiError(
        'Unable to connect to the backend server. Please verify MySQL and Apache are running.',
        0,
        { original: err.message }
      );
    } finally {
      this.activeRequests = Math.max(0, this.activeRequests - 1);
      this._notifyLoading();
    }
  }

  get(endpoint, params = {}) {
    return this.request(endpoint, { method: 'GET', params });
  }

  post(endpoint, data = {}) {
    return this.request(endpoint, { method: 'POST', data });
  }

  put(endpoint, data = {}) {
    return this.request(endpoint, { method: 'PUT', data });
  }

  delete(endpoint, data = {}) {
    return this.request(endpoint, { method: 'DELETE', data });
  }
}

// Global API instance
const api = new ApiClient();

/**
 * Energy Data Resource Endpoints
 */
const EnergyApi = {
  /**
   * Retrieves summary statistical figures (total kWh, average, min, max, dates)
   */
  async getSummary(year = null, buildingId = null) {
    const params = { summary: 1 };
    if (year) params.year = year;
    if (buildingId) params.building_id = buildingId;
    return api.get('energy/index.php', params);
  },

  /**
   * Retrieves all energy records or filtered query
   */
  async getAll(filters = {}) {
    return api.get('energy/index.php', {
      year: filters.year || null,
      month: filters.month || null,
      start_date: filters.startDate || null,
      end_date: filters.endDate || null,
      start_year: filters.startYear || null,
      end_year: filters.endYear || null,
      sort: filters.sort || 'asc',
      building_id: filters.buildingId || null
    });
  },

  /**
   * Retrieves a single energy observation record by primary key
   */
  async getById(id) {
    return api.get('energy/get.php', { id });
  },

  /**
   * Creates a new monthly energy consumption record
   */
  async create(recordData) {
    return api.post('energy/create.php', recordData);
  },

  /**
   * Updates an existing energy consumption record
   */
  async update(recordData) {
    return api.post('energy/update.php', recordData);
  },

  /**
   * Deletes an energy consumption record by ID
   */
  async delete(id) {
    return api.post('energy/delete.php', { id });
  },

  /**
   * Imports energy records from a CSV file
   * @param {File} file The selected CSV file
   * @param {string} mode 'all_or_nothing' | 'skip_invalid'
   */
  async importCsv(file, mode = 'all_or_nothing') {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('mode', mode);
    return api.post('energy/import.php', formData);
  }
};

/**
 * Users Resource Endpoints
 */
const UserApi = {
  async getAll() {
    return api.get('users/get.php');
  },
  async getById(id) {
    return api.get('users/get.php', { id });
  },
  async getByEmail(email) {
    return api.get('users/get.php', { email });
  },
  async create(userData) {
    return api.post('users/create.php', userData);
  }
};

/**
 * Dashboard Resource Endpoints (Week 8)
 */
const DashboardApi = {
  async getAnalytics(filters = {}) {
    return api.get('dashboard/index.php', {
      year: filters.year || null,
      start_date: filters.startDate || null,
      end_date: filters.endDate || null,
      building_id: filters.buildingId || null,
      meter_id: filters.meterId || null
    });
  }
};

/**
 * Authentication Resource Endpoints
 */
const AuthApi = {
  async login(email, password) {
    return api.post('auth/login.php', { email, password });
  },
  async logout() {
    return api.post('auth/logout.php');
  },
  async me() {
    return api.get('auth/me.php');
  }
};

/**
 * Predictions Resource Endpoints (Machine Learning Inference & History)
 */
const PredictionApi = {
  async getAll(params = {}) {
    return api.get('predictions/index.php', params);
  },
  async getHistory(params = {}) {
    return api.get('predictions/index.php', { history: 1, ...params });
  },
  async getById(id) {
    return api.get('predictions/index.php', { id });
  },
  async getByYear(year) {
    return api.get('predictions/index.php', { year });
  },
  async generate({ year, month, periods = 1, buildingId = null, meterId = null, notes = null }) {
    return api.post('predictions/index.php', {
      action: 'generate',
      year,
      month,
      periods,
      building_id: buildingId,
      meter_id: meterId,
      notes
    });
  },
  async save(predictionData) {
    return api.post('predictions/index.php', predictionData);
  }
};

/**
 * Reports Resource Endpoints
 */
const ReportApi = {
  async getAll(params = {}) {
    return api.get('reports/index.php', params);
  },
  async getById(id) {
    return api.get('reports/index.php', { id });
  },
  async generate(params = {}) {
    return api.get('reports/index.php', { generate: 1, ...params });
  },
  async save(data) {
    return api.post('reports/index.php', { action: 'save', ...data });
  },
  async delete(id) {
    return api.delete(`reports/index.php?id=${id}`);
  }
};

// Export to window for global browser usage
window.ApiClient = ApiClient;
window.ApiError = ApiError;
window.api = api;
window.AuthApi = AuthApi;
window.EnergyApi = EnergyApi;
window.DashboardApi = DashboardApi;
window.UserApi = UserApi;
window.PredictionApi = PredictionApi;
window.ReportApi = ReportApi;
