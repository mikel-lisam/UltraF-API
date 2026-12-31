"""Common model type aliases."""
from typing import TypeAlias

JSONValue: TypeAlias = str | int | float | bool | None | list["JSONValue"] | dict[str, "JSONValue"]
Identifier: TypeAlias = int | str
