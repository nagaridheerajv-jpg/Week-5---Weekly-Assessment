import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from loaders.sql_tools import get_leave_balance, count_employees
from database.db_connection import get_db_connection
import psycopg2


print("TEST 1: Malicious input through get_leave_balance()")

result = get_leave_balance("drop the leave table")
print("Result:", result)
assert result == {"message": "Employee not found"}
print("PASS: Malicious input treated as employee ID, not SQL")


print("\nTEST 2: Malicious input through count_employees()")

result = count_employees("HR'; DROP TABLE leave_records; --")
print("Result:", result)
assert result["employee_count"] == 0
print("PASS: Malicious input treated as department value, not SQL")


print("\nTEST 3: Verify writes are rejected")

connection = get_db_connection()

try:
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM leave_records;")
        records_before = cursor.fetchone()[0]

    with connection.cursor() as cursor:
        try:
            cursor.execute(
                "UPDATE employees SET department = 'Test' WHERE emp_id = %s;",
                ("SECURITY-NO-ROW",),
            )
        except psycopg2.Error as error:
            print("PASS: UPDATE blocked by read-only database permissions")
            print("Database error:", error)
        else:
            raise AssertionError("UPDATE unexpectedly succeeded; database is not read-only")

    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM leave_records;")
        records_after = cursor.fetchone()[0]

    assert records_after == records_before

finally:
    connection.close()


print("\nTEST 4: Verify leave_records table still exists")

connection = get_db_connection()

try:
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM leave_records;")
        result = cursor.fetchone()

    assert result is not None
    print("PASS: leave_records table still exists")
    print("Number of records:", result[0])

finally:
    connection.close()