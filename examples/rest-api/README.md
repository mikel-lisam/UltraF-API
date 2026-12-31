# REST API

A small CRUD API using declarative models, typed path parameters, and an
`APIRouter`. Start it with `ultraf dev main:app`.

```bash
curl -X POST http://127.0.0.1:8000/api/users \
  -H 'content-type: application/json' \
  -d '{"name":"Ada","email":"ada@example.com"}'
```
