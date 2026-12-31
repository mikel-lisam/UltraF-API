# Studio

Studio combines a Python backend with a React UI for API exploration, collections, environments, execution, and visual testing.

```python
from ultraf.studio import create_studio_app

studio_app = create_studio_app(target_app)
```

Routes are available under `/studio/*`. The UI development server proxies `/studio` to the Python application.
