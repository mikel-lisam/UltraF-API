# Studio

Studio combines a Python backend with a React UI for API exploration, collections, environments, execution, and visual testing.

```python
from ultraf import Application
from ultraf.studio import StudioConfig, create_studio_app

target_app = Application()
studio_app = create_studio_app(
    target_app,
    config=StudioConfig(authentication_required=True),
)
```

Routes are available under `/studio/*`. The UI development server proxies `/studio` to the Python application. Run `python tools/build_studio.py` to stage the production React bundle for an embedded installation.

## Authentication

Protected Studio APIs fail closed when authentication is required. Supply an authenticator to enable bearer-token login:

```python
from ultraf.studio.authentication import StudioAuthenticator

auth = StudioAuthenticator({"admin": "a-strong-password"})
studio_app = create_studio_app(target_app, authenticator=auth)
```

Obtain a token with `POST /studio/auth/token` using `username` and `password`, then send it as `Authorization: Bearer <token>`. Health and static assets remain public. Set `authentication_required=False` only for an explicitly isolated development environment.

Configure `allowed_origins` for cross-origin development and disable browser execution unless it is required. See [Studio security](studio-security.md).
