USE Banking_Transaction_System;
SELECT a.account_id FROM Accounts a LEFT JOIN Transactions t USING(account_id) WHERE t.transaction_id IS NULL;
