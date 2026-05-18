import sqlite3
import os

dbFile = "database.db"
if os.path.exists(dbFile):
    os.remove(dbFile)
