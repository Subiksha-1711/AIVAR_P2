from outputs.generated_project.config import (
    DB_HOST,
    DB_USER,
    DB_PASSWORD,
    DB_NAME
)

import mysql.connector


connection = mysql.connector.connect(
    host=DB_HOST,
    user=DB_USER,
    password=DB_PASSWORD,
    database=DB_NAME
)

cursor = connection.cursor(dictionary=True)

tables = ["Books", "Students", "Borrowings"]

for table in tables:

    print(f"\n========== {table} ==========")

    cursor.execute(f"SELECT * FROM `{table}`")

    records = cursor.fetchall()

    for record in records:
        print(record)

cursor.close()
connection.close()