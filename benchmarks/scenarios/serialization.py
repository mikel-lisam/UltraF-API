import json


def run():
    return json.dumps({"user": {"name": "Ada", "roles": ["admin"]}})
