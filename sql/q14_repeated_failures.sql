USE Banking_Transaction_System;
SELECT account_id, COUNT(*) failed FROM Transactions WHERE transaction_status='Failed' GROUP BY account_id HAVING COUNT(*) >= 2;
