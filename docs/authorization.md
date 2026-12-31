# Authorization

Authorization policies check roles and permissions after authentication.

```python
from ultraf.security import AuthorizationPolicy, User

policy = AuthorizationPolicy(required_roles={"admin"})
allowed = policy.check(User("42", roles={"admin"}))
```

Studio also provides `StudioAuthorizer` and a `PermissionGate` React component.
