from celery import Celery
from flask import render_template
import mysql.connector
import os
import time

celery_app = Celery(
    "tasks", broker=os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0"),
    backend=os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
)

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")


@celery_app.task
def trigger_all_jobs():
    conn = mysql.connector.connect(
        host=DB_HOST,
        user="root",
        password="password",
        database="jobs_db",
    )
    cursor = conn.cursor()

    cursor.execute("SELECT id, smiles, concentration, status FROM files")
    rows = cursor.fetchall()
    for id_name, smiles, concentration, status in rows: 
        cmd = f"UPDATE files SET status = 'Finished' WHERE id = {id_name}"         
        cursor.execute(
            cmd            
        )
        time.sleep(30)   
    cursor.close()
    conn.commit()
    conn.close()
