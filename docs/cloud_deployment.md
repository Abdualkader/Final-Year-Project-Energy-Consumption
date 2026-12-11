# EnerVision — Free Cloud Deployment Guide (Docker + Managed MySQL)

> **Supported Platforms:** Hugging Face Spaces (Docker SDK), Render (Free Web Service)  
> **Supported Free MySQL Databases:** Filess.io, TiDB Cloud Serverless, Aiven for MySQL  
> **Container Architecture:** Single Monolith (`php:8.2-apache` + Python 3 `.venv` + `requirements.txt`)

---

## 1. Deployment Files Included

| File | Purpose |
| :--- | :--- |
| `Dockerfile` | Builds a single container with PHP 8.2 + Apache, `pdo_mysql`/`mysqli`/`opcache`, and an isolated Python `/opt/venv` containing `requirements.txt`. |
| `docker/entrypoint.sh` | Configures dynamic listening port (`PORT`, default `7860`), loads SSL CA PEM if provided, auto-initializes & seeds MySQL via `database/init_database.php`, and starts Apache. |
| `docker/apache-security.conf` | Blocks direct HTTP access to `.env`, `.sql`, `.py`, `.joblib`, `ml/`, `database/`, and `backend/config/`. |
| `render.yaml` | One-click Render Blueprint configuration (`plan: free`, `runtime: docker`). |
| `.dockerignore` | Excludes `data/raw/` (~168 MB), `docs/`, `tests/`, and `.venv/` so container builds are fast and lightweight. |

---

## 2. Step 1 — Create a Free Cloud MySQL Database

Choose **one** of these free managed MySQL providers:

### Option A: Filess.io (No Credit Card Required)
1. Sign up at [https://filess.io](https://filess.io) and create a **MySQL 8.0** (or MariaDB) free database.
2. Copy the connection details:
   - `DB_HOST` (e.g., `xxxxx.h.filess.io`)
   - `DB_PORT` (e.g., `3307`)
   - `DB_NAME` (your assigned database name)
   - `DB_USER`
   - `DB_PASS`
   - `DB_SSL=false` (or `true` if TLS is enabled on your instance)

### Option B: TiDB Cloud Serverless (MySQL-Compatible, Generous Free Tier)
1. Sign up at [https://tidbcloud.com](https://tidbcloud.com) and create a **Serverless** cluster.
2. Open **Connect** → copy Host, Port (`4000`), User, Password, and Database (`test` or create `enervision`).
3. Set SSL environment variables:
   - `DB_SSL=true`
   - `DB_SSL_CA=/etc/ssl/certs/ca-certificates.crt`
   - `DB_SSL_VERIFY=true`

### Option C: Aiven for MySQL (Free Plan)
1. Create a Free MySQL service at [https://aiven.io](https://aiven.io).
2. Copy Host, Port, Database (`defaultdb`), User (`avnadmin`), and Password.
3. Set:
   - `DB_SSL=true`
   - Either paste the CA certificate contents into `DB_SSL_CA_PEM`, **or** set `DB_SSL_VERIFY=false`.

---

## 3. Step 2 — Deploy Application Container

### Option A: Hugging Face Spaces (Recommended — Always 16 GB RAM Free, No Credit Card)
1. Create a free account at [https://huggingface.co/spaces](https://huggingface.co/spaces) and click **Create new Space**.
2. Choose:
   - **Space SDK:** `Docker` → `Blank`
   - **Hardware:** `CPU basic (Free)`
3. Upload the project files (via `git push` or web upload). Make sure **NOT** to upload `data/raw/electricity.csv` (>100 MB).
4. If Hugging Face asks for a Space YAML header in `README.md`, set `app_port: 7860` in Space Settings (our container listens on `7860` by default).
5. Open **Settings → Variables and secrets** and add:
   - **Secrets:**
     - `DB_HOST` = `<your-db-host>`
     - `DB_PORT` = `<your-db-port>`
     - `DB_NAME` = `<your-db-name>`
     - `DB_USER` = `<your-db-user>`
     - `DB_PASS` = `<your-db-password>`
     - *(Optional if using Aiven custom CA)* `DB_SSL_CA_PEM` = `<contents of ca.pem>`
   - **Variables:**
     - `APP_ENV` = `production`
     - `DB_SSL` = `true` (or `false` for non-SSL Filess.io)
     - `DB_SSL_VERIFY` = `false` (or `true` for TiDB Cloud)
     - `COOKIE_SAMESITE` = `None` (required so login works inside the Hugging Face Space iframe)
6. Wait 2–4 minutes for the Docker build. On boot, `entrypoint.sh` automatically creates the tables and seeds the 24 months of BDG2 data + default accounts!

---

### Option B: Render (Free Docker Web Service)
1. Push your repository to **GitHub** (ensure `data/raw/electricity.csv` is ignored via `.gitignore`).
2. Log in to [https://render.com](https://render.com) → **New +** → **Blueprint** (or **Web Service** → select your repo).
3. Render automatically detects `render.yaml` and `Dockerfile`.
4. Fill in the prompted `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASS` (and adjust `DB_PORT`, `DB_SSL`, `DB_SSL_VERIFY` as needed).
5. Click **Deploy**. Render binds `$PORT` automatically and initializes the database on first startup.

> **Note on Render Free Tier:** Free instances spin down after 15 minutes of inactivity and take ~30–60 seconds to wake up on the next request.

---

## 4. Verification & Default Credentials

Once deployed, open `<your-space-or-render-url>/frontend/index.html` (or `/frontend/pages/login.html`):

* **Administrator:** `admin@enervision.local` / `AdminPassword123!`
* **Energy Analyst:** `analyst@enervision.local` / `UserPassword123!`

Test end-to-end ML inference by navigating to **Prediction** and running a 6-month forecast for `Hog_office_Betsy`.
