import mysql.connector
from flask import g
import os

class DatabaseConnection:
    def __init__(self):
        self.host = os.getenv('DB_HOST', 'localhost')
        self.user = os.getenv('DB_USER', 'root')
        self.password = os.getenv('DB_PASSWORD', '')
        self.database = os.getenv('DB_NAME', 'job_portal')
        self.connection = None
    
    def connect(self):
        if self.connection is None or not self.connection.is_connected():
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
        return self.connection
    
    def disconnect(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
    
    def get_cursor(self):
        connection = self.connect()
        return connection.cursor(dictionary=True)
    
    def commit(self):
        if self.connection:
            self.connection.commit()
    
    def rollback(self):
        if self.connection:
            self.connection.rollback()

# Global database instance
db = DatabaseConnection()

def get_db():
    if 'db' not in g:
        g.db = DatabaseConnection()
    return g.db

def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.disconnect()

def init_app(app):
    app.teardown_appcontext(close_db)