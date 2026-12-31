from ultraf.models import BaseModel


class Item(BaseModel):
    name: str
    age: int = 18

def run():
    return Item(name="Ada")
