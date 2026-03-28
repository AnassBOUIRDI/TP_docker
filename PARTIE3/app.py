from flask import Flask
import psycopg2
import os

app = Flask(__name__)

def get_db_connection():
    """Établit une connexion à la base de données PostgreSQL."""
    try:
        conn = psycopg2.connect(
            host=os.environ.get('DB_HOST', 'localhost'),
            database=os.environ.get('DB_NAME', 'myapp'),
            user=os.environ.get('DB_USER', 'postgres'),
            password=os.environ.get('DB_PASSWORD', ''),
            port=os.environ.get('DB_PORT', '5432')
        )
        return conn
    except psycopg2.Error as e:
        print(f"Erreur de connexion à la base de données: {e}")
        raise

def init_db():
    """Initialise la base de données en créant la table si elle n'existe pas."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id SERIAL PRIMARY KEY,
                title VARCHAR(200) NOT NULL,
                description TEXT,
                completed BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        cur.close()
        conn.close()
        print("Base de données initialisée avec succès")
    except Exception as e:
        print(f"Erreur lors de l'initialisation: {e}")

@app.route('/')
def hello():
    return "Hello from Flask + PostgreSQL!"

@app.route('/db')
def test_db():
    """Teste la connexion à la base de données."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT version();')
        version = cur.fetchone()
        cur.close()
        conn.close()
        return f"PostgreSQL version: {version[0]}"
    except Exception as e:
        return f"Error: {str(e)}", 500

@app.route('/tasks')
def list_tasks():
    """Liste toutes les tâches."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT * FROM tasks ORDER BY created_at DESC')
        tasks = cur.fetchall()
        cur.close()
        conn.close()
        
        if not tasks:
            return "Aucune tâche pour le moment."
        
        result = "<h2>Liste des tâches</h2><ul>"
        for task in tasks:
            status = "✓" if task[3] else "○"
            result += f"<li>{status} <strong>{task[1]}</strong> - {task[2] or 'Sans description'}</li>"
        result += "</ul>"
        return result
    except Exception as e:
        return f"Error: {str(e)}", 500

@app.route('/create/<title>')
def create_task(title):
    """Crée une nouvelle tâche."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            'INSERT INTO tasks (title) VALUES (%s) RETURNING id',
            (title,)
        )
        task_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        return f"Tâche créée avec l'ID: {task_id}"
    except Exception as e:
        return f"Error: {str(e)}", 500

if __name__ == '__main__':
    # Initialiser la base de données au démarrage
    init_db()
    
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    app.run(host=host, port=port, debug=debug)

