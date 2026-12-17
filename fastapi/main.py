from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

app = FastAPI()

# Пути к шаблонам и статическим файлам
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = STATIC_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


# Pydantic-модель предмета (Item) из исходного проекта
class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None


# Pydantic-модель пользователя.
# У одного пользователя может быть список предметов Item.
class User(BaseModel):
    username: str
    items: list[Item] = Field(default_factory=list)


# In-memory хранилище для CRUD
items = {}


# === CRUD для items ===

@app.post("/items/")
async def create_item(item: Item):
    item_id = max(items.keys(), default=0) + 1
    items[item_id] = item
    return {"id": item_id, "item": item}


@app.get("/items/")
async def read_items():
    return [
        {"id": item_id, "item": item}
        for item_id, item in items.items()
    ]


@app.get("/items/{item_id}")
async def read_item(item_id: int):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"id": item_id, "item": items[item_id]}


@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")

    items[item_id] = item
    return {"message": "Item updated", "item": item}


@app.delete("/items/{item_id}")
async def delete_item(item_id: int):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")

    deleted_item = items.pop(item_id)
    return {"message": "Item deleted", "item": deleted_item}


# === Вывод пользователя и его предметов на фронтенде ===

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    # Пример данных пользователя. User содержит список объектов Item.
    user = User(
        username="ivan",
        items=[
            Item(
                name="Python",
                description="Язык программирования",
                price=0,
            ),
            Item(
                name="FastAPI",
                description="Фреймворк для создания API",
                price=0,
            ),
            Item(
                name="Pydantic",
                description="Библиотека для проверки данных",
                price=0,
            ),
        ],
    )

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"user": user},
    )


# === Загрузка PNG / JPG (сохранена из исходного проекта) ===

@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    allowed_types = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
    }

    extension = Path(file.filename or "").suffix.lower()
    if extension not in allowed_types or file.content_type != allowed_types[extension]:
        raise HTTPException(
            status_code=400,
            detail="Only PNG and JPG files are allowed",
        )

    content = await file.read()

    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty")

    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Maximum file size is 5 MB")

    # Проверяем сигнатуру файла
    if extension == ".png" and not content.startswith(b"\x89PNG\r\n\x1a\n"):
        raise HTTPException(status_code=400, detail="Invalid PNG file")

    if extension in {".jpg", ".jpeg"} and not content.startswith(b"\xff\xd8\xff"):
        raise HTTPException(status_code=400, detail="Invalid JPG file")

    saved_name = f"{uuid4().hex}{extension}"
    (UPLOAD_DIR / saved_name).write_bytes(content)

    return {"message": "File uploaded successfully", "filename": saved_name}
