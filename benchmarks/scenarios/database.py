import asyncio

from ultraf.database import Engine


async def operation():
    connection = Engine("sqlite:///:memory:").connect()
    try:
        await connection.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, name TEXT)")
        await connection.execute("INSERT INTO items(name) VALUES ('benchmark')")
        return await connection.fetchall("SELECT * FROM items")
    finally:
        await connection.close()

def run():
    return asyncio.run(operation())
