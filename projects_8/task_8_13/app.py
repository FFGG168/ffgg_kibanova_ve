import os
from io import BytesIO

import matplotlib
import pandas as pd
from flask import Flask, jsonify, render_template, send_file
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

matplotlib.use("Agg")
import matplotlib.pyplot as plt

app = Flask(__name__)
ENGINE = create_engine(os.getenv(
    "DATABASE_URL", "postgresql+psycopg2://postgres@localhost:5435/student_task"
))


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
    return jsonify(error="Не удалось получить данные из student_task."), 500


if __name__ == "__main__":
    app.run()
