-- This is part 01

CREATE TABLE hr.candidates (
    id       INT PRIMARY KEY,
    fullname VARCHAR(100), 
	position_name VARCHAR(100)
);

CREATE TABLE hr.employees (
    id       INT PRIMARY KEY,
    fullname VARCHAR(100),
	position_name VARCHAR(100)

);

CREATE TABLE hr.positions (
    id       INT PRIMARY KEY,
    position_name VARCHAR(100)
);

INSERT INTO hr.candidates (id, fullname,position_name) VALUES
    (1, 'Ayan Hussain', 'Engineer'), (2, 'Sara Ahmed', 'Engineer'), (3, 'Usman Malik', 'Engineer'), (4, 'Hina Raza', 'Sales');

INSERT INTO hr.employees (id, fullname, position_name) VALUES
    (101, 'Sara Ahmed', 'Engineer'), (102, 'Usman Malik', 'Engineer'), (103, 'Bilal Khan', 'Sales');

INSERT INTO hr.positions (id, position_name) VALUES
    (201, 'Engineer'), (202, 'Accounts'), (203, 'Sales');

SELECT * FROM  hr.candidates;
SELECT * FROM hr.employees;
SELECT * FROM hr.positions;

-- INNER JOIN: only people who are BOTH a candidate and an employee
SELECT c.id AS candidate_id, e.id AS employee_id, c.fullname
FROM hr.candidates c
 JOIN hr.employees e
    ON c.fullname = e.fullname;

-- LEFT JOIN: every candidate; NULL employee_id if never hired
SELECT c.id AS candidate_id, e.id AS employee_id, c.fullname
FROM hr.candidates c
LEFT JOIN hr.employees e
    ON c.fullname = e.fullname;

-- RIGHT JOIN: every employee; NULL candidate_id if never a candidate
SELECT c.id AS candidate_id, e.id AS employee_id, e.fullname
FROM hr.candidates c
RIGHT JOIN hr.employees e
    ON c.fullname = e.fullname;

-- FULL JOIN: everyone from both tables, matched where names line up
SELECT
    c.id       AS candidate_id,
    e.id       AS employee_id,
    e.fullname AS employee_name,
    c.fullname AS candidate_name
FROM hr.candidates c
FULL JOIN hr.employees e
    ON c.fullname = e.fullname;

-- Clean up the scratch tables and schema
DROP TABLE hr.candidates;
DROP TABLE hr.employees;
DROP SCHEMA hr;


-- This is part 02

CREATE TABLE hr.candidates (
    id       INT PRIMARY KEY,
    fullname VARCHAR(100), 
	position_name VARCHAR(100)
);

CREATE TABLE hr.employees (
    id       INT PRIMARY KEY,
    fullname VARCHAR(100),
	position_name VARCHAR(100)

);

CREATE TABLE hr.positions (
    id       INT PRIMARY KEY,
    position_name VARCHAR(100)
);

INSERT INTO hr.candidates (id, fullname,position_name) VALUES
    (1, 'Ayan Hussain', 'Engineer'), (2, 'Sara Ahmed', 'Engineer'), (3, 'Usman Malik', 'Engineer'), (4, 'Hina Raza', 'Sales');

INSERT INTO hr.employees (id, fullname, position_name) VALUES
    (101, 'Sara Ahmed', 'Engineer'), (102, 'Usman Malik', 'Engineer'), (103, 'Bilal Khan', 'Sales');

INSERT INTO hr.positions (id, position_name) VALUES
    (201, 'Engineer'), (202, 'Accounts'), (203, 'Sales');

SELECT * FROM  hr.candidates;
SELECT * FROM hr.employees;
SELECT * FROM hr.positions;

-- INNER JOIN: only people who are BOTH a candidate and an employee
SELECT c.id AS candidate_id, e.id AS employee_id, c.fullname
FROM hr.candidates c
 JOIN hr.employees e
    ON c.fullname = e.fullname;

-- LEFT JOIN: every candidate; NULL employee_id if never hired
SELECT c.id AS candidate_id, e.id AS employee_id, c.fullname
FROM hr.candidates c
LEFT JOIN hr.employees e
    ON c.fullname = e.fullname;

-- RIGHT JOIN: every employee; NULL candidate_id if never a candidate
SELECT c.id AS candidate_id, e.id AS employee_id, e.fullname
FROM hr.candidates c
RIGHT JOIN hr.employees e
    ON c.fullname = e.fullname;

-- FULL JOIN: everyone from both tables, matched where names line up
SELECT
    c.id       AS candidate_id,
    e.id       AS employee_id,
    e.fullname AS employee_name,
    c.fullname AS candidate_name
FROM hr.candidates c
FULL JOIN hr.employees e
    ON c.fullname = e.fullname;

-- Clean up the scratch tables and schema
DROP TABLE hr.candidates;
DROP TABLE hr.employees;
DROP SCHEMA hr;