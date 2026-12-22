USE Banking_Transaction_System;
WITH m AS (SELECT account_id, DATE_FORMAT(transaction_date,'%Y-%m') month, COUNT(*) n FROM Transactions GROUP BY account_id, month) SELECT c.account_id, c.month, p.n previous_count, c.n current_count FROM m c JOIN m p ON p.account_id=c.account_id AND p.month=DATE_FORMAT(DATE_SUB(CONCAT(c.month,'-01'), INTERVAL 1 MONTH),'%Y-%m') WHERE c.n > p.n;
