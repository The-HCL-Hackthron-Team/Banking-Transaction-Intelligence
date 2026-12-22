USE Banking_Transaction_System;
SELECT transaction_date, COUNT(*) total, SUM(transaction_amount) amount FROM Transactions GROUP BY transaction_date ORDER BY transaction_date;
