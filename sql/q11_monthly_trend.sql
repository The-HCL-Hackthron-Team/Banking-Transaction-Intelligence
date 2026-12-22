USE Banking_Transaction_System;
SELECT DATE_FORMAT(transaction_date,'%Y-%m') month, COUNT(*) total, SUM(transaction_amount) amount FROM Transactions GROUP BY month;
