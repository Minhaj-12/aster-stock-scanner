from flask import Flask, render_template, request, redirect
import pandas as pd
import os
from datetime import datetime

app = Flask(__name__)

FILE_NAME = "inventory.xlsx"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/search")
def search():
    item_number = request.args.get("item")

    if item_number:
        return redirect(f"/item/{item_number}")

    return redirect("/")


@app.route("/scanner")
def scanner():
    return render_template("scanner.html")


@app.route("/item/<path:item_number>")
def item_details(item_number):

    df = pd.read_excel(FILE_NAME)

    df["Item Number"] = df["Item Number"].astype(str)

    item_data = df[df["Item Number"] == item_number]

    if item_data.empty:
        return render_template(
            "not_found.html",
            item_number=item_number
        )

    description = item_data.iloc[0]["Item Description"]

    total_qty = item_data["Stock on hand"].sum()

    updated_time = datetime.fromtimestamp(
        os.path.getmtime(FILE_NAME)
    )

    last_updated = updated_time.strftime(
        "%d-%b-%Y %I:%M %p"
    )

    if total_qty > 50:
        stock_status = "🟢 In Stock"
    elif total_qty >= 10:
        stock_status = "🟡 Low Stock"
    else:
        stock_status = "🔴 Critical Stock"

    lots = []

    for _, row in item_data.iterrows():
        lots.append({
            "lot": row["Lot Number"],
            "qty": row["Stock on hand"],
            "expiry": row["Expiry date"]
        })

    return render_template(
        "result.html",
        item_number=item_number,
        description=description,
        total_qty=total_qty,
        stock_status=stock_status,
        last_updated=last_updated,
        lots=lots
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)