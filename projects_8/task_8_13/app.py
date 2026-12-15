import os
import sys
from getpass import getpass
from io import BytesIO

import matplotlib
import pandas as pd
from flask import Flask, jsonify, render_template, send_file
from sqlalchemy import URL, create_engine
from sqlalchemy.exc import OperationalError, SQLAlchemyError

matplotlib.use("Agg")
import matplotlib.pyplot as plt

app = Flask(__name__)


def database_url():
    configured_url = os.getenv("DATABASE_URL")
    if configured_url:
        return configured_url

    port = os.getenv("PGPORT")
    password = os.getenv("PGPASSWORD")
    if __name__ == "__main__" and sys.stdin.isatty():
        if port is None:
            port = input("Порт PostgreSQL [5435]: ").strip()
        if password is None:
            password = getpass("Пароль PostgreSQL: ")

    return URL.create(
        "postgresql+psycopg2",
        username=os.getenv("PGUSER", "postgres"),
        password=password,
        host=os.getenv("PGHOST", "127.0.0.1"),
        port=int(port or "5435"),
        database=os.getenv("PGDATABASE", "student_task"),
    )


ENGINE = create_engine(database_url(), connect_args={"connect_timeout": 5})


def load_prices():
    return pd.read_sql("""
        SELECT pr.price, p.category
        FROM products p
        JOIN prices pr ON p.id = pr.product_id
        WHERE pr.price IS NOT NULL
    """, ENGINE)


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/test")
def test():
    return jsonify({"ok": True})


@app.get("/api/value/<metric>")
def value(metric):
    data = load_prices()
    if data.empty:
        return jsonify(error="В базе нет цен."), 404

    prices = data["price"]
    if metric == "mean":
        return jsonify(label="Средняя цена", value=round(float(prices.mean()), 2))
    if metric == "median":
        return jsonify(label="Медиана", value=round(float(prices.median()), 2))
    if metric == "prices":
        return jsonify(label="Количество цен", value=len(prices))
    return jsonify(error="Неизвестная метрика."), 404


@app.get("/api/chart/<kind>")
def chart(kind):
    if kind not in ("histogram", "bar"):
        return jsonify(error="Неизвестный график."), 404

    data = load_prices()
    if data.empty:
        return jsonify(error="В базе нет цен."), 404

    prices = data["price"]
    mean = round(float(prices.mean()), 2)
    median = round(float(prices.median()), 2)
    fig, ax = plt.subplots(figsize=(7, 4))
    if kind == "histogram":
        ax.hist(prices, bins=10, color="steelblue", edgecolor="white")
        ax.axvline(mean, color="darkred", linestyle="--", label=f"Среднее: {mean:.2f}")
        ax.set_title("Распределение цен")
        ax.set_xlabel("Цена")
        ax.set_ylabel("Количество")
    else:
        means = data.groupby("category")["price"].mean()
        ax.bar(means.index, means.values, color="seagreen")
        ax.axhline(median, color="darkred", linestyle="--", label=f"Общая медиана: {median:.2f}")
        ax.set_title("Средняя цена по категориям")
        ax.set_ylabel("Средняя цена")
        ax.tick_params(axis="x", labelrotation=25)
    ax.legend()
    fig.tight_layout()

    image = BytesIO()
    fig.savefig(image, format="png")
    plt.close(fig)
    image.seek(0)
    return send_file(image, mimetype="image/png")


@app.errorhandler(SQLAlchemyError)
def database_error(error):
    original = getattr(error, "orig", None)
    code = getattr(original, "pgcode", None)
    detail = str(original).lower()
    if code == "28P01" or "password" in detail or "парол" in detail:
        return jsonify(error="PostgreSQL не принял пароль. Перезапустите приложение и введите пароль из настроек базы."), 503
    if code == "3D000" or ("database" in detail and "does not exist" in detail):
        return jsonify(error=f"База {ENGINE.url.database} не найдена. Проверьте подключение из Task 5."), 503
    if code in ("42P01", "42703"):
        return jsonify(error="Проверьте таблицы products и prices и их столбцы в базе student_task из Task 5."), 500
    if isinstance(error, OperationalError):
        return jsonify(error=f"Не удалось подключиться к PostgreSQL на {ENGINE.url.host}:{ENGINE.url.port}. Проверьте контейнер и его порт."), 503
    return jsonify(error="Не удалось выполнить запрос к PostgreSQL."), 500


if __name__ == "__main__":
    app.run()
