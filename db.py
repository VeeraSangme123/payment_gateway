from django.db import connection, transaction

def fetch_one(query, params=None):
    with connection.cursor() as cursor:
        cursor.execute(query, params or [])
        row = cursor.fetchone()
        return row

def fetch_all(query, params=None):
    with connection.cursor() as cursor:
        cursor.execute(query, params or [])
        return cursor.fetchall()

def execute(query, params=None):
    with connection.cursor() as cursor:
        cursor.execute(query, params or [])
