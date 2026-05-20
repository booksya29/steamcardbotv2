import sqlite3

db = sqlite3.connect("test.db")
cursor = db.cursor()
a = cursor.execute("SELECT * FROM Test WHERE Test = 6")

print(cursor.fetchall())
