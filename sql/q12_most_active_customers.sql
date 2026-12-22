USE Banking_Transaction_System;
SELECT a.customer_id, COUNT(*) total FROM Accounts a JOIN Transactions t USING(account_id) GROUP BY a.customer_id ORDER BY total DESC;
