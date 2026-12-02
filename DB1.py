import sqlite3

con = sqlite3.connect(":memory:")

cur = con.cursor()

cur.execute("create table PhoneBook (name text, phoneNum text);")

cur.execute("insert into PhoneBook (name, phoneNum) values ('Alice','010-111-1234');")

cur.execute("select * from PhoneBook;")
for row in cur:
    print(row) 

    