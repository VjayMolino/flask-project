from flask import Flask, request, redirect, render_template, flash, url_for
import mysql.connector
import os
from rdkit import Chem
from tasks import trigger_all_jobs

app = Flask(__name__)
app.secret_key = "your-secret-key"
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")


@app.route("/")
def index():
    conn = mysql.connector.connect(
            host=DB_HOST,
            user="root",
            password="password",
            database="jobs_db",
        )
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM files LIMIT 1;")
    iles = cursor.fetchall()
    columns = [col[0] for col in cursor.description]
    
    if "status" not in columns:
        cursor.execute(
            "ALTER TABLE files ADD COLUMN status VARCHAR(255)"
        )
        conn.commit()
        cursor.close()
        conn.close()  
        return render_template("job-submission.html")
    else:
        conn.close()  
        return render_template("job-submission.html")



@app.route("/upload", methods=["POST"])
def upload():
    smiles = request.form["smiles"]
    concentration = (request.form["concentration"])
    if Chem.MolFromSmiles(smiles) is not None: 
        try:
            concentration = float(concentration)
        except:
            err = ('Please input a valid concentration')
            return render_template("job-submission.html", concentration_error = err)

        conn = mysql.connector.connect(
            host=DB_HOST,
            user="root",
            password="password",
            database="jobs_db",
        )
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO files (smiles, concentration, status) VALUES (%s, %s, %s)",
            (smiles, concentration, "Submitted"),
        )
        conn.commit()
        cursor.close()
        conn.close()       
        
        return redirect(url_for("index", success_message= "Job successfully added to the queue"))

    else:
        err = ('Please input a valid smile')
        return render_template("job-submission.html", error_message = err)

@app.route("/viewjobs")
def viewjobs():
    conn = mysql.connector.connect(
        host=DB_HOST,
        user="root",
        password="password",
        database="jobs_db",
    )
    cursor = conn.cursor()
    cursor.execute("SELECT id, smiles, concentration, status FROM files")
    files = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("viewjobs.html", files=files)

@app.route("/trigger-all", methods=["POST"])
def trigger_all():
    flash("Job submitted to Perlmutter!")
    conn = mysql.connector.connect(
        host=DB_HOST,
        user="root",
        password="password",
        database="jobs_db",
    )
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE files SET status = 'Submitted' WHERE status IS NULL"
    )
    cursor.execute("SELECT id, smiles, concentration, status FROM files")
    files = cursor.fetchall()
    cursor.close()
    conn.close()  
    render_template("viewjobs.html", files=files)
    trigger_all_jobs.delay()
    return render_template("viewjobs.html", files=files)


