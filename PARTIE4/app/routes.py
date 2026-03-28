from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.models import Task

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    """Page principale : liste toutes les tâches."""
    tasks = Task.get_all()
    return render_template('index.html', tasks=tasks)

@bp.route('/create', methods=['GET', 'POST'])
def create():
    """Crée une nouvelle tâche."""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        
        if not title:
            flash('Le titre est obligatoire', 'error')
            return redirect(url_for('main.create'))
        
        Task.create(title, description)
        flash('Tâche créée avec succès', 'success')
        return redirect(url_for('main.index'))
    
    return render_template('create.html')

@bp.route('/update/<int:task_id>', methods=['GET', 'POST'])
def update(task_id):
    """Met à jour une tâche existante."""
    task = Task.get_by_id(task_id)
    
    if not task:
        flash('Tâche non trouvée', 'error')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        completed = request.form.get('completed') == 'on'
        
        if not title:
            flash('Le titre est obligatoire', 'error')
            return redirect(url_for('main.update', task_id=task_id))
        
        Task.update(task_id, title=title, description=description, completed=completed)
        flash('Tâche mise à jour avec succès', 'success')
        return redirect(url_for('main.index'))
    
    return render_template('update.html', task=task)

@bp.route('/delete/<int:task_id>', methods=['POST'])
def delete(task_id):
    """Supprime une tâche."""
    task = Task.get_by_id(task_id)
    
    if not task:
        flash('Tâche non trouvée', 'error')
        return redirect(url_for('main.index'))
    
    Task.delete(task_id)
    flash('Tâche supprimée avec succès', 'success')
    return redirect(url_for('main.index'))

@bp.route('/toggle/<int:task_id>', methods=['POST'])
def toggle(task_id):
    """Bascule l'état complété d'une tâche."""
    task = Task.get_by_id(task_id)
    
    if not task:
        flash('Tâche non trouvée', 'error')
        return redirect(url_for('main.index'))
    
    Task.update(task_id, completed=not task['completed'])
    flash('État de la tâche modifié', 'success')
    return redirect(url_for('main.index'))

