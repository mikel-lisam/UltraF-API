from ultraf import Application
from ultraf.exceptions import HTTPException
from database import engine, setup_database
from models import NoteCreate

app = Application(title="Database example")

@app.on_event("startup")
async def startup():
    await setup_database()

@app.post("/notes", methods=["POST"])
async def create_note(request):
    data = NoteCreate.model_validate(await request.json())
    connection = engine.connect()
    try:
        cursor = await connection.execute("INSERT INTO notes(title, body) VALUES (?, ?)", (data.title, data.body))
        return {"id": cursor.lastrowid, **data.model_dump()}
    finally:
        await connection.close()

@app.get("/notes")
async def list_notes():
    connection = engine.connect()
    try:
        rows = await connection.fetchall("SELECT id, title, body FROM notes ORDER BY id")
        return [dict(row) for row in rows]
    finally:
        await connection.close()

@app.get("/notes/{note_id:int}")
async def get_note(note_id: int):
    connection = engine.connect()
    try:
        row = await connection.fetchone("SELECT id, title, body FROM notes WHERE id = ?", (note_id,))
        if row is None:
            raise HTTPException(404, "Note not found")
        return dict(row)
    finally:
        await connection.close()

if __name__ == "__main__":
    from ultraf.server import run_sync
    run_sync(app)
