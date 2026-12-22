USE Banking_Transaction_System;
SELECT transaction_mode, COUNT(*) total, SUM(transaction_amount) amount FROM Transactions GROUP BY transaction_mode;
