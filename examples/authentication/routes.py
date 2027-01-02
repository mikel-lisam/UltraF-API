from security import check_password, current_user, issue_token
from ultraf.exceptions import HTTPException
from ultraf.routing import APIRouter

router = APIRouter(prefix="/auth")

@router.post("/login", methods=["POST"])
async def login(request):
    data = await request.json()
    username = data.get("username", "")
    if not check_password(username, data.get("password", "")):
        raise HTTPException(401, "Invalid credentials")
    return {"access_token": issue_token(username), "token_type": "bearer"}

@router.get("/me")
def me(request):
    token = request.headers.get("authorization", "").removeprefix("Bearer ")
    username = current_user(token)
    if not username:
        raise HTTPException(401, "Invalid token")
    return {"username": username}
