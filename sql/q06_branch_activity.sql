USE Banking_Transaction_System;
SELECT a.branch_name, COUNT(t.transaction_id) total, COALESCE(SUM(t.transaction_amount),0) amount FROM Accounts a LEFT JOIN Transactions t USING(account_id) GROUP BY a.branch_name;
