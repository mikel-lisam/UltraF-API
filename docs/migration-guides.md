# Migration Guides

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Step-by-step procedures for upgrading UltraF and your applications to new versions safely. A
structured migration process minimizes downtime and catches breaking changes before they reach
production.

## Table of Contents

- [Upgrade Overview](#upgrade-overview)
- [Before You Start](#before-you-start)
- [Upgrade Process](#upgrade-process)
- [Updating Application Code](#updating-application-code)
- [Updating Configuration](#updating-configuration)
- [Verifying the Upgrade](#verifying-the-upgrade)
- [Rolling Back](#rolling-back)
- [Breaking Change Checklist](#breaking-change-checklist)

## Upgrade Overview

Upgrading UltraF involves:

1. Reviewing the changelog for breaking changes
2. Backing up data and Studio storage
3. Updating dependencies in an isolated environment
4. Running the full test suite
5. Verifying health probes and deployment manifests
6. Deploying and monitoring

The process below applies to upgrading the framework, updating configuration profiles, and
deploying new versions.

## Before You Start

### 1. Review the changelog

Read the changelog for the target version. Identify:

- **Breaking changes** — API changes that require code updates
- **Deprecations** — features that will be removed in a future version
- **New features** — things you can adopt

### 2. Back up data

Before any upgrade, back up:

- **Database data** — full backup before applying any migrations
- **Studio storage** — collections, environments, history
- **Configuration** — export current config files and secrets

```bash
# Back up the database
pg_dump mydb > backup_$(date +%Y%m%d).sql

# Back up Studio storage (if local)
cp -r studio-storage/ studio-storage-backup-$(date +%Y%m%d)/
```

### 3. Isolate the upgrade

Do the upgrade in an isolated environment (a staging deployment or a local clone) before touching
production:

```bash
git checkout -b upgrade-to-latest
pip install -e .
```

## Upgrade Process

### 1. Update dependency versions

Update UltraF and related dependencies in an isolated environment:

```bash
pip install --upgrade ultraf-api
pip install --upgrade -r requirements.txt
```

### 2. Update configuration profiles

Update configuration profiles before changing application code. Config files may have new keys,
renamed options, or changed defaults:

```toml
# configs/app.toml — review and update for the new version
[server]
host = "0.0.0.0"
port = 8000

[database]
url = "postgresql://user:pass@localhost:5432/mydb"
```

### 3. Run the full test suite

Run the complete test suite — Python, native, Go, and Studio tests:

```bash
# Python tests
pytest tests/ -q

# Native (Rust) tests
cargo test --workspace

# Go tests (worker)
cd services/ultraf-worker && go test ./...

# Studio tests
cd studio-ui && npm test
```

### 4. Update application code

Address any breaking changes identified in the changelog. See
[Updating Application Code](#updating-application-code) for common patterns.

## Updating Application Code

### Endpoint signatures

If endpoint signatures changed, update all route handlers:

```python
# Before
@app.get("/users")
async def list_users(request: Request):
    ...

# After (if the API changed)
@app.get("/users")
async def list_users(request: Request = inject()):
    ...
```

### Response models

If response model fields changed, update models and serialization:

```python
# Before
class UserResponse(Model):
    id: int
    name: str

# After (if new fields were added)
class UserResponse(Model):
    id: int
    name: str
    email: str  # New field
```

### Dependency injection

If dependency injection APIs changed, update the dependency providers:

```python
# Review and update dependency definitions
def get_db():
    return Database("sqlite:///./app.db")
```

### Middleware

If middleware configuration changed, update the middleware stack:

```python
# Review middleware registration
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
```

## Updating Configuration

### Review config keys

Compare your config files against the new version's defaults. Renamed or removed keys will cause
warnings or errors.

### Environment variables

Update environment variables for the new version:

```bash
# Verify all ULTRAF_* variables are still valid
export ULTRAF_SECRET_KEY="..."
export ULTRAF_DATABASE_URL="..."
```

### Run migrations

If the upgrade includes database schema changes, run migrations:

```bash
ultraf database migrate main:app --directory migrations
```

## Verifying the Upgrade

### 1. Health probes

Verify the health endpoints respond correctly:

```bash
curl http://localhost:8000/health/live
curl http://localhost:8000/health/ready
```

### 2. Smoke tests

Run smoke tests against key endpoints:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/<your-main-endpoint>
```

### 3. Full test suite

Re-run the test suite in the upgraded environment:

```bash
pytest tests/ -q
```

### 4. Studio

Verify the Studio loads and core features work — explore the API, run a request, check the
Observatory.

### 5. Deployment manifests

Verify deployment manifests (Docker, Kubernetes, Render) match the new version's requirements:

```bash
# Kubernetes
kubectl apply -k deployments/kubernetes --dry-run=server

# Docker
docker build -f deployments/docker/Dockerfile --dry-run .
```

## Rolling Back

If health checks fail or the upgrade causes issues, roll back through your deployment platform:

1. **Revert the code** — deploy the previous version
2. **Revert configuration** — restore the previous config files
3. **Restore the database** — restore the backup if migrations caused issues
4. **Verify** — confirm health probes and smoke tests pass

```bash
# Example: roll back a Kubernetes deployment
kubectl rollout undo deployment/ultraf-api

# Or deploy the previous image
kubectl set image deployment/ultraf-api ultraf-api=myapp:prev-version
```

## Breaking Change Checklist

Use this checklist when upgrading:

| Area | What to check |
| --- | --- |
| **Endpoints** | Signatures, parameters, return types |
| **Response models** | Fields added, removed, or renamed |
| **Dependency injection** | Provider signatures, resolution behavior |
| **Middleware** | Configuration options, registration API |
| **Validation** | Field types, constraints, error format |
| **Configuration** | New/renamed config keys, default values |
| **Environment variables** | New/renamed variables |
| **Database** | Schema changes, migration requirements |
| **CLI** | Command options, output format |
| **Studio** | UI changes, API endpoint changes |

## Summary

- **Review the changelog** for breaking changes and deprecations before upgrading
- **Back up** database data and Studio storage
- **Upgrade in an isolated environment** first
- **Update configuration profiles** before application code
- **Run the full test suite** (Python, Rust, Go, Studio)
- **Verify** health probes, smoke tests, and deployment manifests
- **Roll back** through your deployment platform if health checks fail
- Use the **breaking change checklist** to ensure nothing is missed

See [CLI](cli.md) for command reference, [Configuration](configuration.md) for config management,
[Deployment](deployment.md) for deployment procedures, and [Database](database.md) for migration
details.
