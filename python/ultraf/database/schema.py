"""Schema creation helpers."""
class Schema:
    def __init__(self, connection) -> None:
        self.connection = connection

    async def create_table(self, name: str, columns: dict[str, str], if_not_exists: bool = True) -> None:
        definitions = ", ".join(f"{column} {kind}" for column, kind in columns.items())
        prefix = "CREATE TABLE IF NOT EXISTS" if if_not_exists else "CREATE TABLE"
        await self.connection.execute(f"{prefix} {name} ({definitions})")

    async def drop_table(self, name: str) -> None:
        await self.connection.execute(f"DROP TABLE IF EXISTS {name}")
