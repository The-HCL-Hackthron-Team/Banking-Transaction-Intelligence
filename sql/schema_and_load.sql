-- Run from the project root: mysql --local-infile=1 -u root -p < sql/schema_and_load.sql
-- Drops and recreates the four tables, so it is safe to rerun.
CREATE DATABASE IF NOT EXISTS Banking_Transaction_System;
USE Banking_Transaction_System;
DROP TABLE IF EXISTS Transactions, Accounts, Customers, Branches;
CREATE TABLE Customers (customer_id VARCHAR(10) PRIMARY KEY, customer_name VARCHAR(100), email VARCHAR(100),
 phone_number VARCHAR(20), city VARCHAR(50), state VARCHAR(50), registration_date DATE);
CREATE TABLE Branches (branch_id VARCHAR(10) PRIMARY KEY, branch_name VARCHAR(100) NOT NULL UNIQUE,
 city VARCHAR(50), state VARCHAR(50), branch_manager VARCHAR(100));
CREATE TABLE Accounts (account_id VARCHAR(10) PRIMARY KEY, customer_id VARCHAR(10) NOT NULL,
 account_type VARCHAR(20), branch_name VARCHAR(100), account_open_date DATE,
 account_status ENUM('Active','Inactive','Blocked') NOT NULL, available_balance DECIMAL(14,2),
 FOREIGN KEY (customer_id) REFERENCES Customers(customer_id),
 FOREIGN KEY (branch_name) REFERENCES Branches(branch_name));
CREATE TABLE Transactions (transaction_id VARCHAR(20) PRIMARY KEY, account_id VARCHAR(10) NOT NULL,
 transaction_date DATE, transaction_time TIME, transaction_type ENUM('Credit','Debit') NOT NULL,
 transaction_amount DECIMAL(14,2) NOT NULL CHECK (transaction_amount > 0),
 transaction_mode ENUM('UPI','ATM','NEFT','IMPS','Card') NOT NULL, merchant_name VARCHAR(100),
 transaction_location VARCHAR(100), transaction_status ENUM('Success','Failed','Pending') NOT NULL,
 transaction_timestamp DATETIME NOT NULL,
 FOREIGN KEY (account_id) REFERENCES Accounts(account_id),
 INDEX idx_account_time (account_id, transaction_timestamp), INDEX idx_status (transaction_status));
LOAD DATA LOCAL INFILE 'data/customers.csv' INTO TABLE Customers FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '
' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'data/branches.csv' INTO TABLE Branches FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '
' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'data/accounts.csv' INTO TABLE Accounts FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '
' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'output/cleaned_transactions.csv' INTO TABLE Transactions FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES
(transaction_id,account_id,transaction_date,transaction_time,transaction_type,transaction_amount,transaction_mode,merchant_name,transaction_location,transaction_status,transaction_timestamp,@record_class,@issue_reason);
SELECT (SELECT COUNT(*) FROM Customers) customers, (SELECT COUNT(*) FROM Accounts) accounts,
 (SELECT COUNT(*) FROM Branches) branches, (SELECT COUNT(*) FROM Transactions) transactions;
