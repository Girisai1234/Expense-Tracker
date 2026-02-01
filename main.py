from flask import Flask, render_template, request, redirect, send_file, session
from database import create_table, create_users_table
from expenses import add_expense, delete_expense
from reports import (
    view_all_expenses,
    total_expenses_overall,
    monthly_expenses,
    total_expenses_by_all_categories
)
from auth import register_user, validate_user

import pandas as pd
from io import BytesIO

app = Flask(__name__)
app.secret_key = "super-secret-key"

create_table()
create_users_table()

# -------------------- AUTH ROUTES --------------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if "user" in session:
        return redirect("/")

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        success, error = register_user(username, password)

        if success:
            return redirect("/login")
        else:
            return render_template("register.html", error=error)

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user" in session:
        return redirect("/")

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        remember = request.form.get("remember")

        if validate_user(username, password):
            session["user"] = username
            session.permanent = True if remember else False
            return redirect("/")
        else:
            return render_template("login.html", error="Invalid username or password!")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# -------------------- HOME --------------------

@app.route("/")
def index():
    if "user" not in session:
        return redirect("/login")

    return render_template("index.html", username=session["user"])

# -------------------- ADD EXPENSE --------------------

@app.route("/add", methods=["POST"])
def add():
    if "user" not in session:
        return redirect("/login")

    date = request.form["date"]
    category = request.form["category"]
    description = request.form["description"]
    amount = float(request.form["amount"])

    add_expense(date, category, description, amount)
    return redirect("/expenses")

# -------------------- VIEW EXPENSES (SEARCH + FILTER READY) --------------------

@app.route("/expenses")
def expenses():
    if "user" not in session:
        return redirect("/login")

    search = request.args.get("search", "").lower()
    category_filter = request.args.get("category", "")

    data = view_all_expenses()

    # Backend filtering
    if search:
        data = [row for row in data if search in row[3].lower()]

    if category_filter:
        data = [row for row in data if row[2] == category_filter]

    return render_template(
        "expenses.html",
        expenses=data,
        username=session["user"],
        search=search,
        category_filter=category_filter
    )

# -------------------- DELETE EXPENSE --------------------

@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    if "user" not in session:
        return redirect("/login")

    delete_expense(id)
    return redirect("/expenses")

# -------------------- DASHBOARD (FIXED TOTALS + CHART DATA) --------------------

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")

    total_expenses = total_expenses_overall()
    category_totals = total_expenses_by_all_categories()
    monthly_data = monthly_expenses()  # now LIST

    # Specific categories
    food_total = category_totals.get("Food", 0)
    travel_total = category_totals.get("Travel", 0)
    bills_total = category_totals.get("Bills", 0)

    # Top Category
    top_category = "N/A"
    if category_totals:
        top_category = max(category_totals, key=category_totals.get)

    # This Month Total (from monthly_data)
    month_total = 0
    if monthly_data:
        month_total = monthly_data[-1][1]

    # For charts
    categories = list(category_totals.keys())
    amounts = list(category_totals.values())

    month_labels = [m[0] for m in monthly_data]
    month_values = [m[1] for m in monthly_data]

    return render_template(
        "dashboard.html",
        username=session["user"],
        total_expenses=total_expenses,
        food_total=food_total,
        travel_total=travel_total,
        bills_total=bills_total,
        top_category=top_category,
        month_total=month_total,
        categories=categories,
        amounts=amounts,
        month_labels=month_labels,
        month_values=month_values,
        category_totals=category_totals
    )

# -------------------- EXPORT TO EXCEL --------------------

@app.route("/export")
def export_excel():
    if "user" not in session:
        return redirect("/login")

    data = view_all_expenses()
    df = pd.DataFrame(
        data,
        columns=["ID", "Date", "Category", "Description", "Amount"]
    )

    output = BytesIO()
    df.to_excel(output, index=False, engine="openpyxl")
    output.seek(0)

    return send_file(
        output,
        download_name="expenses.xlsx",
        as_attachment=True,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# -------------------- RUN --------------------

if __name__ == "__main__":
    app.run(debug=True)




