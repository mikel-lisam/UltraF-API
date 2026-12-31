"""Small SQL query builder."""
class Query:
    def __init__(self, table: str) -> None:
        self.table = table
        self._select = "*"
        self._where: list[str] = []
        self._params: list[object] = []
        self._order = ""
        self._limit: int | None = None

    def select(self, *columns: str):
        self._select = ", ".join(columns) or "*"
        return self

    def where(self, condition: str, *params):
        self._where.append(condition)
        self._params.extend(params)
        return self

    def order_by(self, column: str, descending: bool = False):
        self._order = f" ORDER BY {column}" + (" DESC" if descending else "")
        return self

    def limit(self, count: int):
        self._limit = count
        return self

    def sql(self) -> str:
        query = f"SELECT {self._select} FROM {self.table}"
        if self._where:
            query += " WHERE " + " AND ".join(self._where)
        query += self._order
        if self._limit is not None:
            query += f" LIMIT {int(self._limit)}"
        return query

    @property
    def params(self):
        return tuple(self._params)

    async def all(self, connection):
        return await connection.fetchall(self.sql(), self.params)

    async def first(self, connection):
        rows = await connection.fetchall(self.sql(), self.params)
        return rows[0] if rows else None
