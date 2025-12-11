# 📈 Scaling & Performance

## Suggestions

- Use PostgreSQL/MySQL for concurrent access.
- Optimize database queries:
  - Add indexes for `account_id`, `customer_id`
- Consider caching balances with Redis.
- Deploy with Uvicorn + Gunicorn for multiple workers.
- Use containerization (Docker) for consistent deployments.
- Implement rate-limiting and throttling for API endpoints.
