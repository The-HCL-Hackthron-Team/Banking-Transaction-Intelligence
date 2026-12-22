USE Banking_Transaction_System;
SELECT transaction_location, COUNT(*) total FROM Transactions GROUP BY transaction_location;
