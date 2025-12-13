#  API Reference

All endpoints for the internal banking API.

## Authentication

- **POST** `/auth/login` - login

- All subsequent endpoints require authorization.

## Customers

- **GET** `/customers/` – List customers
- **POST** `/customers/r` – Create customer  

## Accounts

- **POST** `/accounts/` – Create account  
- **GET** `/accounts/account_id/statement/` – Account statement
- **GET** `/accounts/customer/customer_id` – Get accounts by customer
- **GET** `/accounts/account_id/balance` – Get balance
- **GET** `/accounts/account_id/transactions` – Get Transfer history

## Transactions

- **POST** `/transactions/from_account_id/transfer/to_account_id` Transfer
- **POST** `/transactions/account_id/deposit` - Deposit
- **POST** `/transactions/account_id/withdraw` - Withdraw

## Loans

- **GET** `/loans/` – List loans
- **POST** `/loans/` – Create loan 
- **POST** `/loans/{loan_id}/approve` – Approve loan  
- **POST** `/loans/{loan_id}/update` – Update loan