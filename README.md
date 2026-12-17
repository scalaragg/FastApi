# FastAPI 

1. Созданы Pydantic-модели `User` и `Item`.
2. В модели `User` есть список `items`, состоящий из объектов `Item`.
3. Роут `/` передаёт объект `user` в Jinja2-шаблон.
4. Шаблон выводит имя пользователя и перебирает его предметы циклом `{% for %}`.

Существующие CRUD-маршруты для `items` и загрузка PNG/JPG сохранены.

## Установка
pip install -r requirements.txt

## Запуск
uvicorn main:app --reload

- Главная: http://127.0.0.1:8000/
- Docs: http://127.0.0.1:8000/docs

- ## Краткий отчёт

- `main.py`: классы `Item` и `User`.
- `main.py`, функция `read_root`: создаётся объект `User` и передаётся в шаблон через `context={"user": user}`.
- `templates/index.html`: `{{ user.username }}` выводит имя.
- `templates/index.html`: `{% for item in user.items %}` перебирает список и создаёт отдельный `<li>` для каждого предмета.
  
5. **Redis**
   - Подключение через библиотеку `redis`
   - Проверка соединения (ping)
   - На главной странице отображается статус:
     - «Redis подключён»
     - «Redis недоступен»

