USE Banking_Transaction_System;
SELECT account_id, COUNT(*) total FROM Transactions GROUP BY account_id ORDER BY total DESC, account_id LIMIT 10;
