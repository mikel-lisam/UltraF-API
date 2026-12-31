import asyncio

from ultraf.database import Engine


def test_sqlite_crud():
    async def scenario():
        connection = Engine("sqlite:///:memory:").connect()
        await connection.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        await connection.execute("INSERT INTO items(name) VALUES (?)", ("one",))
        row = await connection.fetchone("SELECT name FROM items")
        assert row["name"] == "one"
        await connection.close()
    asyncio.run(scenario())
