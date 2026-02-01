from database import get_connection

# -------------------- VIEW ALL EXPENSES --------------------
def view_all_expenses():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, date, category, description, amount 
        FROM expenses 
        ORDER BY date DESC
    """)
    data = cur.fetchall()
    conn.close()
    return data


# -------------------- TOTAL EXPENSES OVERALL --------------------
def total_expenses_overall():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT IFNULL(SUM(amount), 0) FROM expenses")
    total = cur.fetchone()[0]
    conn.close()
    return float(total)


# -------------------- TOTAL BY ALL CATEGORIES --------------------
def total_expenses_by_all_categories():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT category, IFNULL(SUM(amount), 0)
        FROM expenses
        GROUP BY category
    """)
    rows = cur.fetchall()
    conn.close()

    category_totals = {}
    for category, total in rows:
        category_totals[category] = float(total)

    return category_totals


# -------------------- MONTHLY EXPENSES (CHART READY) --------------------
def monthly_expenses():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT strftime('%m', date) as month, IFNULL(SUM(amount), 0)
        FROM expenses
        GROUP BY month
        ORDER BY month
    """)
    rows = cur.fetchall()
    conn.close()

    # Return as LIST for charts
    month_map = {
        "01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr",
        "05": "May", "06": "Jun", "07": "Jul", "08": "Aug",
        "09": "Sep", "10": "Oct", "11": "Nov", "12": "Dec"
    }

    monthly_list = []

    for month, total in rows:
        if month in month_map:
            monthly_list.append((month_map[month], float(total)))

    return monthly_list
