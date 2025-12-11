#  API Reference

All endpoints for the internal banking API.

## Authentication

- **POST** `/auth/login`  
  Request body: OAuth2 form-data (username, password)  
  Response: `access_token` and `token_type`

- All subsequent endpoints require `Authorization: Bearer <token>`.

## Accounts

- **POST** `/accounts/` – Create account  

- **GET** `/accounts/balance?account_id=<id>` – Get balance

- **GET** `/accounts/transactions?account_id=<id>` – Get transaction history

- **GET** `/accounts/customer?customer_id=<id>` – Get all accounts for a customer

- **GET** `/accounts/statement?account_id=<id>&from_date=<date>&to_date=<date>` – Filtered statement


## Deposits & Withdrawals

- **POST** `/transactions/deposit`  
  Body: `account_id`, `amount`

- **POST** `/transactions/withdraw`  
  Body: `account_id`, `amount`


## Transfers

- **POST** `/transactions/transfer`  
  Body: `from_account_id`, `to_account_id`, `amount`


## Loans

- **POST** `/loans/` – Create loan request  
- **POST** `/loans/{loan_id}/approve` – Approve loan  
- **POST** `/loans/update` – Repay/update loan