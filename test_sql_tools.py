
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from loaders.sql_tools import get_leave_balance, count_employees

# Test 1: Get leave balance
print("\n===== TEST 1: LEAVE BALANCE =====")

result = get_leave_balance("EMP-1001")
print(result)

# Test 2: Count employees in IT department
print("\n===== TEST 2: EMPLOYEE COUNT =====")

result = count_employees("IT")
print(result)

# Test 3: Invalid employee ID
print("\n===== TEST 3: INVALID EMPLOYEE =====")

result = get_leave_balance("EMP-9999")
print(result)

# Test 4: Invalid department
print("\n===== TEST 4: INVALID DEPARTMENT =====")

result = count_employees("Marketing")
print(result)


from database.db_connection import get_db_connection

connection = get_db_connection()

try:
    with connection.cursor() as cursor:
        cursor.execute(
            "UPDATE employees SET department = 'Test' WHERE emp_id = 'EMP-1001'"
        )

except Exception as error:
    print("Read-only security working!")
    print("Database rejected the UPDATE query.")

finally:
    connection.close()