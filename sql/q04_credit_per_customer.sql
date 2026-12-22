USE Banking_Transaction_System;
SELECT a.customer_id, SUM(t.transaction_amount) total_credit FROM Accounts a JOIN Transactions t USING(account_id) WHERE t.transaction_type='Credit' AND t.transaction_status='Success' GROUP BY a.customer_id;
