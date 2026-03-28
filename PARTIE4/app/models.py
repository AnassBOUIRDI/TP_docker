from app.database import get_db_connection

class Task:
    """Modèle pour les tâches."""
    
    @staticmethod
    def get_all():
        """Récupère toutes les tâches."""
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT * FROM tasks ORDER BY created_at DESC')
        tasks = cur.fetchall()
        cur.close()
        conn.close()
        return tasks
    
    @staticmethod
    def get_by_id(task_id):
        """Récupère une tâche par son ID."""
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT * FROM tasks WHERE id = %s', (task_id,))
        task = cur.fetchone()
        cur.close()
        conn.close()
        return task
    
    @staticmethod
    def create(title, description=''):
        """Crée une nouvelle tâche."""
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            'INSERT INTO tasks (title, description) VALUES (%s, %s) RETURNING id',
            (title, description)
        )
        task_id = cur.fetchone()['id']
        conn.commit()
        cur.close()
        conn.close()
        return task_id
    
    @staticmethod
    def update(task_id, title=None, description=None, completed=None):
        """Met à jour une tâche."""
        conn = get_db_connection()
        cur = conn.cursor()
        
        updates = []
        values = []
        
        if title is not None:
            updates.append('title = %s')
            values.append(title)
        if description is not None:
            updates.append('description = %s')
            values.append(description)
        if completed is not None:
            updates.append('completed = %s')
            values.append(completed)
        
        if updates:
            values.append(task_id)
            query = f'UPDATE tasks SET {", ".join(updates)} WHERE id = %s'
            cur.execute(query, values)
            conn.commit()
        
        cur.close()
        conn.close()
    
    @staticmethod
    def delete(task_id):
        """Supprime une tâche."""
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('DELETE FROM tasks WHERE id = %s', (task_id,))
        conn.commit()
        cur.close()
        conn.close()

