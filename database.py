import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "retail_billing")


def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Hareeth@2003",
        database="smartmart_store",
        autocommit=True
    )


db = get_connection()


def fetch_one(sql, params=()):
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute(sql, params)
        return cursor.fetchone()
    finally:
        cursor.close()


def fetch_all(sql, params=()):
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute(sql, params)
        return cursor.fetchall()
    finally:
        cursor.close()


def execute(sql, params=()):
    cursor = db.cursor()
    try:
        cursor.execute(sql, params)
        db.commit()
        return cursor.lastrowid
    except mysql.connector.Error:
        db.rollback()
        raise
    finally:
        cursor.close()


def start_transaction():
    if db.in_transaction:
        db.rollback()
    db.start_transaction()


def execute_transaction(sql, params=()):
    cursor = db.cursor()
    try:
        cursor.execute(sql, params)
        return cursor.rowcount, cursor.lastrowid
    finally:
        cursor.close()


def commit_transaction():
    db.commit()


def rollback_transaction():
    db.rollback()


def close_db():
    if db.is_connected():
        db.close()
