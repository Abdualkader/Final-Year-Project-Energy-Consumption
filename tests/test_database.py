"""
test_database.py — Pytest Database Validation Suite for EnerVision (Week 4)

Verifies:
1. MySQL server connectivity, database creation, and character set.
2. Existence and structural integrity of core tables: users, energy_data, predictions, reports.
3. Accurate seeding of authentic BDG2 monthly dataset (24 months, 11,475,365.26 kWh).
4. Referential integrity and foreign key constraints.
5. Uniqueness constraints on (building_id, meter_id, year, month).
6. Security enforcement on password storage (BCrypt hash format).
"""

import pytest
import pymysql
from pymysql.constants import ER

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "enervision",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor
}


@pytest.fixture(scope="module")
def db_conn():
    """Establish database connection fixture."""
    connection = pymysql.connect(**DB_CONFIG)
    yield connection
    connection.close()


def test_database_connection(db_conn):
    """Test 1: Verify database connection and character set."""
    assert db_conn.open
    with db_conn.cursor() as cursor:
        cursor.execute("SELECT DATABASE() AS current_db, @@character_set_database AS charset;")
        row = cursor.fetchone()
        assert row["current_db"] == "enervision"
        assert row["charset"] in ["utf8mb4", "utf8"]


def test_required_tables_exist(db_conn):
    """Test 2: Verify that all 4 required tables exist."""
    with db_conn.cursor() as cursor:
        cursor.execute("SHOW TABLES;")
        tables = [list(row.values())[0] for row in cursor.fetchall()]
        required = ["energy_data", "predictions", "reports", "users"]
        for t in required:
            assert t in tables, f"Missing required table: {t}"


def test_users_table_structure_and_security(db_conn):
    """Test 3: Verify users table records, roles, and hashed passwords."""
    with db_conn.cursor() as cursor:
        cursor.execute("SELECT id, name, email, password, role FROM users ORDER BY id ASC;")
        users = cursor.fetchall()
        assert len(users) == 2, f"Expected 2 seeded users, found {len(users)}"
        
        emails = [u["email"] for u in users]
        assert "admin@enervision.local" in emails
        assert "analyst@enervision.local" in emails
        
        # Verify passwords are never plaintext (BCrypt starts with $2y$ or $2a$ or $2b$)
        for u in users:
            assert u["password"].startswith("$2y$") or u["password"].startswith("$2b$"), (
                f"Password for {u['email']} is not a valid BCrypt hash!"
            )
            assert len(u["password"]) == 60


def test_energy_data_dataset_import_integrity(db_conn):
    """Test 4: Verify authentic Week 3 monthly energy consumption records in MySQL."""
    with db_conn.cursor() as cursor:
        cursor.execute("""
            SELECT 
                COUNT(*) AS total_rows,
                COUNT(DISTINCT building_id) AS building_count,
                MAX(building_id) AS building_id,
                MAX(meter_id) AS meter_id,
                MIN(record_date) AS min_date,
                MAX(record_date) AS max_date,
                ROUND(SUM(consumption_kwh), 2) AS total_consumption,
                ROUND(AVG(consumption_kwh), 2) AS avg_consumption,
                ROUND(MIN(consumption_kwh), 2) AS min_consumption,
                ROUND(MAX(consumption_kwh), 2) AS max_consumption
            FROM energy_data;
        """)
        stats = cursor.fetchone()
        
        # 24 monthly records (2016-01 to 2017-12)
        assert stats["total_rows"] == 24
        assert stats["building_count"] == 1
        assert stats["building_id"] == "Hog_office_Betsy"
        assert stats["meter_id"] == "electricity"
        assert str(stats["min_date"]) == "2016-01-01"
        assert str(stats["max_date"]) == "2017-12-01"
        
        # Exact values from Week 3 monthly aggregation
        assert float(stats["total_consumption"]) == 11475365.26
        assert float(stats["avg_consumption"]) == 478140.22
        assert float(stats["min_consumption"]) == 202201.65
        assert float(stats["max_consumption"]) == 1002230.32


def test_energy_data_monthly_coverage(db_conn):
    """Test 5: Verify all 12 calendar months exist for both 2016 and 2017."""
    with db_conn.cursor() as cursor:
        cursor.execute("""
            SELECT year, COUNT(DISTINCT month) AS month_count, GROUP_CONCAT(month ORDER BY month ASC) AS months
            FROM energy_data
            GROUP BY year
            ORDER BY year ASC;
        """)
        rows = cursor.fetchall()
        assert len(rows) == 2
        for r in rows:
            assert r["month_count"] == 12
            assert r["months"] == "1,2,3,4,5,6,7,8,9,10,11,12"


def test_energy_data_unique_constraint(db_conn):
    """Test 6: Verify duplicate (building_id, meter_id, year, month) is rejected."""
    with db_conn.cursor() as cursor:
        with pytest.raises(pymysql.err.IntegrityError):
            cursor.execute("""
                INSERT INTO energy_data (building_id, meter_id, record_date, month, year, consumption_kwh)
                VALUES ('Hog_office_Betsy', 'electricity', '2016-01-01', 1, 2016, 999999.00);
            """)
    db_conn.rollback()


def test_reports_foreign_key_integrity(db_conn):
    """Test 7: Verify foreign key enforcement on reports.created_by."""
    with db_conn.cursor() as cursor:
        # Valid report exists
        cursor.execute("SELECT id, report_title, report_type, created_by FROM reports;")
        reports = cursor.fetchall()
        assert len(reports) >= 1
        
        # Attempt orphan insert with invalid user id
        with pytest.raises(pymysql.err.IntegrityError):
            cursor.execute("""
                INSERT INTO reports (building_id, report_title, report_type, start_date, end_date, summary_text, created_by)
                VALUES ('Hog_office_Betsy', 'Invalid FK Report', 'baseline', '2016-01-01', '2017-12-01', 'Test', 99999);
            """)
    db_conn.rollback()


def test_predictions_table_read_write(db_conn):
    """Test 8: Verify predictions table can insert, select, and delete future forecast schema."""
    with db_conn.cursor() as cursor:
        # Use year 2099 for isolated temporary schema verification to avoid colliding with active 2018 predictions
        cursor.execute("DELETE FROM predictions WHERE prediction_year = 2099;")
        cursor.execute("""
            INSERT INTO predictions 
                (building_id, meter_id, prediction_date, prediction_month, prediction_year, predicted_consumption_kwh, model_name, model_version, notes)
            VALUES 
                ('Hog_office_Betsy', 'electricity', '2099-01-01', 1, 2099, 482500.50, 'RandomForestRegressor', 'v1.0.0-draft', 'Pytest test forecast');
        """)
        pred_id = db_conn.insert_id()
        db_conn.commit()
        
        cursor.execute("SELECT building_id, predicted_consumption_kwh, model_name FROM predictions WHERE id = %s;", (pred_id,))
        row = cursor.fetchone()
        assert row is not None
        assert row["building_id"] == "Hog_office_Betsy"
        assert float(row["predicted_consumption_kwh"]) == 482500.50
        assert row["model_name"] == "RandomForestRegressor"
        
        # Cleanup
        cursor.execute("DELETE FROM predictions WHERE id = %s;", (pred_id,))
        db_conn.commit()
