import json
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="FastAPIPractice",
    description="First FastAPI application",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ---------- Загрузка данных ----------
with open("src/fastapiprac/data.json", "r", encoding="utf-8") as f:
    data = json.load(f)


# ---------- Модель ----------
class Book(BaseModel):
    id: int
    title: str
    author: str
    year: int
    genre: str
    price: float
    in_stock: bool


# ---------- Вспомогательная функция сохранения ----------
def save_data():
    with open("src/fastapiprac/data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ---------- 1. GET все книги ----------
@app.get("/books", response_model=list[Book])
async def get_books():
    return data["books"]


# ---------- 2. GET книга по id ----------
@app.get("/books/{book_id}", response_model=Book)
async def get_book(book_id: int):
    for book in data["books"]:
        if book["id"] == book_id:
            return book
    raise HTTPException(status_code=404, detail="Книга не найдена")


# ---------- 3. POST добавить книгу ----------
@app.post("/books", response_model=Book, status_code=201)
async def add_book(book: Book):
    # Проверка на дубликат id
    for existing in data["books"]:
        if existing["id"] == book.id:
            raise HTTPException(status_code=400, detail="Книга с таким id уже существует")
    data["books"].append(book.model_dump())
    save_data()
    return book


# ---------- 4. DELETE удалить книгу по id ----------
@app.delete("/books/{book_id}")
async def delete_book(book_id: int):
    for i, book in enumerate(data["books"]):
        if book["id"] == book_id:
            data["books"].pop(i)
            save_data()
            return {"message": f"Книга с id={book_id} удалена"}
    raise HTTPException(status_code=404, detail="Книга не найдена")


# ---------- 5. PUT обновить книгу по id ----------
@app.put("/books/{book_id}", response_model=Book)
async def update_book(book_id: int, updated: Book):
    for i, book in enumerate(data["books"]):
        if book["id"] == book_id:
            data["books"][i] = updated.model_dump()
            save_data()
            return updated
    raise HTTPException(status_code=404, detail="Книга не найдена")


# ---------- Запуск ----------
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)