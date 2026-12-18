
-- Create employees table
CREATE TABLE employees (
    emp_id VARCHAR(20) PRIMARY KEY,
    emp_name VARCHAR(100),
    department VARCHAR(50)
);

-- Create leave_records table
CREATE TABLE leave_records (
    leave_id SERIAL PRIMARY KEY,
    emp_id VARCHAR(20) REFERENCES employees(emp_id),
    total_leaves INTEGER,
    used_leaves INTEGER
);

-- Insert sample employees
INSERT INTO employees VALUES
('EMP-1001', 'Ravi', 'HR'),
('EMP-1002', 'Kiran', 'IT'),
('EMP-1003', 'Suresh', 'IT'),
('EMP-1004', 'Priya', 'Finance'),
('EMP-1005', 'Anjali', 'HR');

-- Insert sample leave records
INSERT INTO leave_records
(emp_id, total_leaves, used_leaves)
VALUES
('EMP-1001', 20, 5),
('EMP-1002', 18, 8),
('EMP-1003', 20, 10),
('EMP-1004', 15, 4),
('EMP-1005', 20, 7);