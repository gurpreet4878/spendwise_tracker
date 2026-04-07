from flask import Flask, render_template, request, redirect
import mysql.connector

app = Flask(__name__)

# Database connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="spendwise_db"
    )

# Home Route
@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Filter
    category_filter = request.args.get('category')

    if category_filter:
        cursor.execute("SELECT * FROM expenses WHERE category=%s ORDER BY date_added DESC", (category_filter,))
    else:
        cursor.execute("SELECT * FROM expenses ORDER BY date_added DESC")

    expenses_data = cursor.fetchall()

    # Total
    cursor.execute("SELECT SUM(amount) AS total FROM expenses")
    total_result = cursor.fetchone()
    total_amount = total_result['total'] if total_result['total'] else 0

    # Category summary
    cursor.execute("SELECT category, SUM(amount) AS cat_total FROM expenses GROUP BY category")
    category_summary = cursor.fetchall()

    conn.close()

    return render_template(
    'index.html',
    expenses=expenses_data,
    total=total_amount,
    categories=category_summary,
    chart_labels=[c['category'] for c in category_summary],
    chart_values=[float(c['cat_total']) for c in category_summary]
)

# Add Expense
@app.route('/add', methods=['POST'])
def add_expense():
    amount = request.form['amount']
    category = request.form['category']
    desc = request.form['description']

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO expenses (amount, category, description) VALUES (%s, %s, %s)",
        (amount, category, desc)
    )

    conn.commit()
    conn.close()

    return redirect('/')

# Delete Expense
@app.route('/delete/<int:id>')
def delete_expense(id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM expenses WHERE id=%s", (id,))

    conn.commit()
    conn.close()

    return redirect('/')

# Edit Page
@app.route('/edit/<int:id>')
def edit_page(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM expenses WHERE id=%s", (id,))
    expense = cursor.fetchone()

    conn.close()

    return render_template("edit.html", expense=expense)

# Update Expense
@app.route('/update/<int:id>', methods=['POST'])
def update_expense(id):
    amount = request.form['amount']
    category = request.form['category']
    desc = request.form['description']

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE expenses SET amount=%s, category=%s, description=%s WHERE id=%s",
        (amount, category, desc, id)
    )

    conn.commit()
    conn.close()

    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
    