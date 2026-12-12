"""Builds the binary examples for Swagger uploads (run from backend/: python examples/build_examples.py).

- examples/tz/03-sverka-nakladnyh.docx  — ТЗ в Word для POST /tasks/upload
- examples/projects/shop-bot.zip        — демо-проект с типичными ошибками для POST /code-reviews/upload

The demo project lives only inside the ZIP on purpose: its outdated dependency pins would
otherwise trigger GitHub Dependabot alerts in the team repository.
"""

import io
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
FIXED_DATE = (2026, 12, 12, 0, 0, 0)  # reproducible archives


def _write_zip(path: Path, files: dict[str, str]) -> None:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in files.items():
            info = zipfile.ZipInfo(name, FIXED_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, text)
    path.write_bytes(buf.getvalue())


def build_docx(source: Path, target: Path) -> None:
    paragraphs = "".join(
        f'<w:p><w:r><w:t xml:space="preserve">{escape(line)}</w:t></w:r></w:p>'
        for line in source.read_text(encoding="utf-8").splitlines()
    )
    _write_zip(target, {
        "[Content_Types].xml": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/word/document.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
            "</Types>"
        ),
        "_rels/.rels": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
            'Target="word/document.xml"/></Relationships>'
        ),
        "word/document.xml": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            f"<w:body>{paragraphs}</w:body></w:document>"
        ),
    })


SHOP_BOT = {
    "shop-bot/README.md": """# Shop Bot

Телеграм-бот небольшого магазина: каталог, заказы, скидки, админка на FastAPI.

## Запуск

pip install -r requirements.txt
python -m app.main
""",
    "shop-bot/requirements.txt": "fastapi==0.65.0\nuvicorn==0.13.4\nrequests==2.19.1\nPyYAML==5.3\n",
    "shop-bot/config.yml": "shop_name: Ромашка\nadmin_chat: 12345\n",
    "shop-bot/app/__init__.py": "",
    "shop-bot/app/main.py": '''import sqlite3

from fastapi import FastAPI

from app.orders import calc_discount

app = FastAPI()
DB_PASSWORD = "Romashka2024secret!"


def db():
    return sqlite3.connect("shop.db")


@app.get("/orders")
def find_orders(customer: str):
    conn = db()
    rows = conn.execute(f"SELECT * FROM orders WHERE customer = '{customer}'").fetchall()
    return {"orders": rows}


@app.post("/admin/discount")
def set_discount(customer: str, percent: int):
    try:
        conn = db()
        conn.execute(f"UPDATE customers SET discount = {percent} WHERE name = '{customer}'")
        conn.commit()
    except:
        pass
    return {"ok": True}


@app.get("/price")
def price(total: float, customer_type: str, promo: str = "", items: int = 1, weekday: int = 0):
    return {"price": calc_discount(total, customer_type, promo, items, weekday)}
''',
    "shop-bot/app/orders.py": '''def calc_discount(total, customer_type, promo, items, weekday):
    discount = 0
    if customer_type == "vip":
        if total > 10000:
            discount = 20
        elif total > 5000:
            discount = 15
        else:
            discount = 10
    elif customer_type == "regular":
        if total > 10000:
            discount = 10
        elif total > 5000:
            discount = 7
        else:
            discount = 3
    elif customer_type == "new":
        if promo == "WELCOME":
            discount = 12
        elif promo == "FRIEND":
            discount = 8
        else:
            discount = 0
    if items > 10:
        discount += 5
    elif items > 5:
        discount += 2
    if weekday == 5 or weekday == 6:
        if customer_type == "vip":
            discount += 3
        else:
            discount += 1
    if promo == "BLACKFRIDAY":
        discount = discount * 2
    if discount > 50:
        discount = 50
    return total - total * discount / 100


def calc_delivery(total, city):
    if city == "Москва":
        if total > 3000:
            return 0
        return 300
    if city == "Санкт-Петербург":
        if total > 3000:
            return 0
        return 300
    return 500
''',
    "shop-bot/app/bot.py": '''import time

import requests
import yaml

TOKEN_URL = "https://api.telegram.org/bot{token}/getUpdates"


def load_config():
    with open("config.yml") as f:
        return yaml.load(f)


def poll(token):
    offset = 0
    while True:
        r = requests.get(TOKEN_URL.format(token=token), params={"offset": offset})
        for upd in r.json()["result"]:
            offset = upd["update_id"] + 1
            text = upd["message"]["text"]
            if text == "/start":
                requests.post(f"https://api.telegram.org/bot{token}/sendMessage", data={"chat_id": upd["message"]["chat"]["id"], "text": "Привет!"})
        time.sleep(1)
''',
}


if __name__ == "__main__":
    build_docx(HERE / "_sources" / "03-sverka-nakladnyh.txt", HERE / "tz" / "03-sverka-nakladnyh.docx")
    _write_zip(HERE / "projects" / "shop-bot.zip", SHOP_BOT)
    for p in sorted((HERE / "tz").iterdir()) + sorted((HERE / "projects").iterdir()):
        print(f"{p.relative_to(HERE)}  {p.stat().st_size} B")
