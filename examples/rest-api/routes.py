from ultraf.routing import APIRouter
from ultraf.exceptions import HTTPException
from models import User, UserCreate

router = APIRouter(prefix="/api")
users: dict[int, User] = {}
next_id = 1

@router.post("/users", methods=["POST"])
async def create_user(request):
    global next_id
    data = await request.json()
    user = User(id=next_id, **data)
    next_id += 1
    users[user.id] = user
    return user.model_dump()

@router.get("/users")
def list_users():
    return [user.model_dump() for user in users.values()]

@router.get("/users/{user_id:int}")
def get_user(user_id: int):
    if user_id not in users:
        raise HTTPException(404, "User not found")
    return users[user_id].model_dump()

@router.delete("/users/{user_id:int}", methods=["DELETE"])
def delete_user(user_id: int):
    if user_id not in users:
        raise HTTPException(404, "User not found")
    del users[user_id]
    return {"deleted": user_id}
