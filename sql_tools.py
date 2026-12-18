
from database.db_connection import get_db_connection

# Tool 1: Get employee leave balance
def get_leave_balance(emp_id):

    if not isinstance(emp_id, str) or not emp_id.strip():
        raise ValueError("Invalid employee ID")

    query = """
        SELECT
            e.emp_id,
            e.emp_name,
            l.total_leaves,
            l.used_leaves,
            (l.total_leaves - l.used_leaves) AS remaining_leaves
        FROM employees e
        JOIN leave_records l
        ON e.emp_id = l.emp_id
        WHERE e.emp_id = %s;
    """

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            # Parameterized query
            cursor.execute(query, (emp_id.strip(),))

            result = cursor.fetchone()

            if result is None:
                return {"message": "Employee not found"}

            return {
                "emp_id": result[0],
                "emp_name": result[1],
                "total_leaves": result[2],
                "used_leaves": result[3],
                "remaining_leaves": result[4]
            }

    finally:
        connection.close()

# Tool 2: Count employees by department
def count_employees(department):

    if not isinstance(department, str) or not department.strip():
        raise ValueError("Invalid department name")

    query = """
        SELECT COUNT(*)
        FROM employees
        WHERE LOWER(department) = LOWER(%s);
    """

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            # Parameterized query
            cursor.execute(query, (department.strip(),))

            result = cursor.fetchone()

            return {
                "department": department.strip(),
                "employee_count": result[0]
            }

    finally:
        connection.close()