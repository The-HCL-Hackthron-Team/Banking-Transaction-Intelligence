USE Banking_Transaction_System;
SELECT account_id, transaction_date, SUM(transaction_amount) daily_debit FROM Transactions WHERE transaction_type='Debit' AND transaction_status='Success' GROUP BY account_id, transaction_date HAVING daily_debit > 50000;
