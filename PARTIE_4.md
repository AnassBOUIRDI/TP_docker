# TP Docker - PARTIE 4 : Docker Compose et projet final

## Objectifs de la partie 4

À la fin de cette partie, vous serez capable de :
- Comprendre et utiliser Docker Compose pour orchestrer plusieurs containers
- Créer un fichier `docker-compose.yml` complet
- Déployer une application multi-containers avec une seule commande
- Implémenter un CRUD complet avec Flask et PostgreSQL
- Appliquer les bonnes pratiques Docker (multi-stage build, sécurité, optimisation)

---

## 1. Docker Compose

### 1.1. Introduction à Docker Compose

#### Objectif
Comprendre l'utilité de Docker Compose pour gérer des applications multi-containers.

#### Explication technique
- **Problème** : Gérer plusieurs containers manuellement est fastidieux
  - Créer des réseaux
  - Créer des volumes
  - Lancer chaque container avec les bonnes options
  - Gérer les dépendances entre services
- **Solution** : Docker Compose
  - Fichier YAML déclaratif (`docker-compose.yml`)
  - Définit tous les services, réseaux, volumes
  - Une seule commande pour tout lancer : `docker compose up`
  - Gère automatiquement les dépendances
  - Idéal pour le développement et les tests

#### Avantages
- Configuration déclarative (versionnable)
- Reproducibilité (même environnement partout)
- Simplicité (une commande pour tout)
- Gestion des dépendances automatique
- Variables d'environnement centralisées

---

### 1.2. Structure d'un docker-compose.yml

#### Objectif
Comprendre la structure de base d'un fichier Docker Compose.

#### Structure de base
```yaml
version: '3.8'

services:
  # Définition des services

networks:
  # Définition des réseaux (optionnel)

volumes:
  # Définition des volumes (optionnel)
```

#### Explication technique
- `version` : Version du format Compose (3.8 est courant)
- `services` : Section principale, définit chaque container
- `networks` : Réseaux personnalisés (créés automatiquement si non spécifiés)
- `volumes` : Volumes nommés (créés automatiquement si non spécifiés)

---

### 1.3. Docker Compose complet : Flask + PostgreSQL

#### Objectif
Créer un fichier `docker-compose.yml` complet pour une application Flask + PostgreSQL.

#### Fichier docker-compose.yml complet
```yaml
version: '3.8'

services:
  # Service base de données
  db:
    image: postgres:15-alpine
    container_name: flask-postgres-db
    environment:
      POSTGRES_DB: myapp
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: secretpassword
    volumes:
      - postgres-data:/var/lib/postgresql/data
    networks:
      - app-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Service application web
  web:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: flask-app
    command: python app.py
    volumes:
      - .:/app
    ports:
      - "5000:5000"
    environment:
      DB_HOST: db
      DB_NAME: myapp
      DB_USER: postgres
      DB_PASSWORD: secretpassword
    depends_on:
      db:
        condition: service_healthy
    networks:
      - app-network

volumes:
  postgres-data:
    driver: local

networks:
  app-network:
    driver: bridge
```

---

### 1.4. Explication détaillée du docker-compose.yml

#### Section : Service `db`

##### Objectif
Définir le service PostgreSQL avec toutes ses configurations.

##### Code
```yaml
db:
  image: postgres:15-alpine
  container_name: flask-postgres-db
  environment:
    POSTGRES_DB: myapp
    POSTGRES_USER: postgres
    POSTGRES_PASSWORD: secretpassword
  volumes:
    - postgres-data:/var/lib/postgresql/data
  networks:
    - app-network
  healthcheck:
    test: ["CMD-SHELL", "pg_isready -U postgres"]
    interval: 10s
    timeout: 5s
    retries: 5
```

##### Explication technique
- `image: postgres:15-alpine` : Image à utiliser (Alpine = légère)
- `container_name` : Nom explicite du container
- `environment` : Variables d'environnement pour PostgreSQL
- `volumes` : Montage du volume nommé `postgres-data`
- `networks` : Réseau auquel se connecter
- `healthcheck` : Vérifie que PostgreSQL est prêt
  - `test` : Commande de test
  - `interval` : Fréquence de vérification
  - `timeout` : Délai d'attente
  - `retries` : Nombre de tentatives

##### Résultat attendu
Un container PostgreSQL configuré et prêt à recevoir des connexions.

---

#### Section : Service `web`

##### Objectif
Définir le service Flask avec build et dépendances.

##### Code
```yaml
web:
  build:
    context: .
    dockerfile: Dockerfile
  container_name: flask-app
  command: python app.py
  volumes:
    - .:/app
  ports:
    - "5000:5000"
  environment:
    DB_HOST: db
    DB_NAME: myapp
    DB_USER: postgres
    DB_PASSWORD: secretpassword
  depends_on:
    db:
      condition: service_healthy
  networks:
    - app-network
```

##### Explication technique
- `build` : Construit l'image depuis un Dockerfile
  - `context: .` : Répertoire de build
  - `dockerfile: Dockerfile` : Nom du Dockerfile
- `container_name` : Nom du container
- `command` : Commande de démarrage (surcharge CMD du Dockerfile)
- `volumes` : Bind mount pour le développement (modifications en temps réel)
- `ports` : Mapping de ports `hôte:container`
- `environment` : Variables d'environnement
  - `DB_HOST: db` : Nom du service (résolu par DNS Docker)
- `depends_on` : Dépendances entre services
  - `condition: service_healthy` : Attend que le healthcheck passe
- `networks` : Réseau partagé avec `db`

##### Résultat attendu
Un container Flask qui démarre après PostgreSQL et peut s'y connecter.

---

#### Section : Volumes

##### Objectif
Définir les volumes nommés pour la persistance.

##### Code
```yaml
volumes:
  postgres-data:
    driver: local
```

##### Explication technique
- `volumes` : Section pour les volumes nommés
- `postgres-data` : Nom du volume (référencé dans les services)
- `driver: local` : Stockage local (par défaut)
- Le volume est créé automatiquement au premier `docker compose up`

##### Résultat attendu
Un volume nommé créé et monté dans le container PostgreSQL.

---

#### Section : Networks

##### Objectif
Définir le réseau pour la communication entre services.

##### Code
```yaml
networks:
  app-network:
    driver: bridge
```

##### Explication technique
- `networks` : Section pour les réseaux personnalisés
- `app-network` : Nom du réseau
- `driver: bridge` : Type de réseau (par défaut)
- Les services sur le même réseau peuvent communiquer par nom

##### Résultat attendu
Un réseau bridge créé, connectant tous les services.

---

### 1.5. Commandes Docker Compose essentielles

#### Objectif
Maîtriser les commandes principales de Docker Compose.

#### Commandes

##### Démarrer les services
```bash
# Démarrer en arrière-plan
docker compose up -d

# Démarrer avec logs en temps réel
docker compose up

# Reconstruire les images avant de démarrer
docker compose up --build
```

##### Arrêter les services
```bash
# Arrêter les services (conserve les containers)
docker compose stop

# Arrêter et supprimer les containers
docker compose down

# Arrêter et supprimer les volumes aussi
docker compose down -v
```

##### Autres commandes utiles
```bash
# Voir les logs
docker compose logs

# Logs d'un service spécifique
docker compose logs web

# Suivre les logs en temps réel
docker compose logs -f

# Voir le statut
docker compose ps

# Exécuter une commande dans un service
docker compose exec web bash

# Redémarrer un service
docker compose restart web

# Reconstruire une image
docker compose build web
```

#### Explication technique
- `docker compose` : Commande principale (anciennement `docker-compose`)
- `up` : Crée et démarre tous les services
- `-d` : Mode détaché (arrière-plan)
- `--build` : Force la reconstruction des images
- `down` : Arrête et supprime les containers, réseaux
- `-v` : Supprime aussi les volumes
- Les services sont lancés dans l'ordre des dépendances

#### Résultat attendu
Gestion complète de l'application avec des commandes simples.

---

## 2. Projet final : Application CRUD Flask + PostgreSQL

### 2.1. Présentation du projet

#### Objectif
Créer une application complète avec CRUD (Create, Read, Update, Delete) utilisant Docker Compose.

#### Fonctionnalités
- Créer des tâches (Create)
- Lister toutes les tâches (Read)
- Modifier une tâche (Update)
- Supprimer une tâche (Delete)
- Interface web simple
- Base de données PostgreSQL persistante

---

### 2.2. Arborescence du projet

#### Objectif
Organiser la structure du projet de manière claire.

#### Structure complète
```
flask-crud-app/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── routes.py
│   └── database.py
├── templates/
│   └── index.html
├── static/
│   └── style.css
├── app.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── docker-compose.yml
└── README.md
```

#### Explication technique
- `app/` : Package Python de l'application
- `templates/` : Templates HTML (Jinja2)
- `static/` : Fichiers statiques (CSS, JS, images)
- `app.py` : Point d'entrée de l'application
- `requirements.txt` : Dépendances Python
- `Dockerfile` : Instructions de build
- `.dockerignore` : Fichiers à exclure du build
- `docker-compose.yml` : Configuration Compose

---

### 2.3. Fichier requirements.txt

#### Objectif
Définir toutes les dépendances Python.

#### Code complet
```
Flask==3.0.0
psycopg2-binary==2.9.9
python-dotenv==1.0.0
```

#### Explication technique
- `Flask==3.0.0` : Framework web
- `psycopg2-binary==2.9.9` : Driver PostgreSQL pour Python
- `python-dotenv==1.0.0` : Gestion des variables d'environnement (optionnel)

---

### 2.4. Fichier .dockerignore

#### Objectif
Exclure les fichiers inutiles du contexte de build.

#### Code complet
```
__pycache__
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.venv
pip-log.txt
pip-delete-this-directory.txt
.git
.gitignore
.env
*.md
.DS_Store
*.log
```

#### Explication technique
- Réduit la taille du contexte de build
- Accélère les builds
- Évite de copier des fichiers sensibles
- Similaire à `.gitignore`

---

### 2.5. Fichier Dockerfile (avec bonnes pratiques)

#### Objectif
Créer un Dockerfile optimisé avec multi-stage build et utilisateur non-root.

#### Code complet
```dockerfile
# Stage 1: Build
FROM python:3.11-slim as builder

WORKDIR /app

# Installer les dépendances système nécessaires
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copier et installer les dépendances Python
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Stage 2: Runtime
FROM python:3.11-slim

WORKDIR /app

# Copier uniquement les dépendances installées
COPY --from=builder /root/.local /root/.local

# Installer PostgreSQL client (pour les commandes psql si nécessaire)
RUN apt-get update && apt-get install -y --no-install-recommends \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Créer un utilisateur non-root
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app

# Copier le code de l'application
COPY --chown=appuser:appuser . .

# Passer à l'utilisateur non-root
USER appuser

# Ajouter le répertoire local au PATH
ENV PATH=/root/.local/bin:$PATH

# Exposer le port
EXPOSE 5000

# Commande par défaut
CMD ["python", "app.py"]
```

#### Explication technique

##### Multi-stage build
- **Stage 1 (builder)** : Installe les dépendances avec les outils de compilation
- **Stage 2 (runtime)** : Copie uniquement les dépendances installées
- **Avantage** : Image finale plus légère (pas d'outils de build)

##### Utilisateur non-root
- `useradd -m -u 1000 appuser` : Crée un utilisateur avec UID 1000
- `USER appuser` : Passe à cet utilisateur
- **Sécurité** : Réduit les risques si le container est compromis

##### Optimisations
- `--no-install-recommends` : Évite les packages inutiles
- `rm -rf /var/lib/apt/lists/*` : Nettoie le cache apt
- `--no-cache-dir` : Pas de cache pip
- `--chown` : Définit la propriété des fichiers

---

### 2.6. Fichier app/database.py

#### Objectif
Gérer la connexion à la base de données PostgreSQL.

#### Code complet
```python
import psycopg2
import os
from psycopg2.extras import RealDictCursor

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
```

#### Explication technique
- `get_db_connection()` : Fonction réutilisable pour se connecter
- Variables d'environnement : Configuration flexible
- `RealDictCursor` : Retourne des dictionnaires au lieu de tuples
- `init_db()` : Crée la table au démarrage
- Gestion d'erreurs : Affiche les erreurs de connexion

---

### 2.7. Fichier app/models.py

#### Objectif
Définir les modèles de données et les opérations CRUD.

#### Code complet
```python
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
        task_id = cur.fetchone()[0]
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
```

#### Explication technique
- Classe `Task` avec méthodes statiques
- Opérations CRUD complètes :
  - `get_all()` : Read (liste)
  - `get_by_id()` : Read (détail)
  - `create()` : Create
  - `update()` : Update
  - `delete()` : Delete
- Utilisation de paramètres liés (`%s`) pour éviter les injections SQL
- Gestion des transactions avec `commit()`

---

### 2.8. Fichier app/routes.py

#### Objectif
Définir les routes Flask pour l'application CRUD.

#### Code complet
```python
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
```

#### Explication technique
- Blueprint Flask pour organiser les routes
- Routes CRUD :
  - `GET /` : Liste (Read)
  - `GET/POST /create` : Création (Create)
  - `GET/POST /update/<id>` : Modification (Update)
  - `POST /delete/<id>` : Suppression (Delete)
  - `POST /toggle/<id>` : Bascule complété
- Validation des données (titre obligatoire)
- Messages flash pour le feedback utilisateur
- Redirections après actions

---

### 2.9. Fichier app/__init__.py

#### Objectif
Initialiser l'application Flask et enregistrer les blueprints.

#### Code complet
```python
from flask import Flask
from app.database import init_db
from app.routes import bp

def create_app():
    """Factory function pour créer l'application Flask."""
    app = Flask(__name__)
    app.secret_key = 'dev-secret-key-change-in-production'
    
    # Initialiser la base de données
    init_db()
    
    # Enregistrer les blueprints
    app.register_blueprint(bp)
    
    return app
```

#### Explication technique
- Factory pattern : Fonction `create_app()`
- `secret_key` : Nécessaire pour les sessions et flash messages
- Initialisation de la DB au démarrage
- Enregistrement du blueprint

---

### 2.10. Fichier app.py

#### Objectif
Point d'entrée de l'application.

#### Code complet
```python
from app import create_app
import os

app = create_app()

if __name__ == '__main__':
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    app.run(host=host, port=port, debug=debug)
```

#### Explication technique
- Crée l'application via la factory
- Configuration via variables d'environnement
- `host='0.0.0.0'` : Nécessaire pour Docker

---

### 2.11. Fichier templates/index.html

#### Objectif
Créer l'interface utilisateur principale avec liste des tâches.

#### Code complet
```html
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gestionnaire de Tâches</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <div class="container">
        <h1>Gestionnaire de Tâches</h1>
        
        <!-- Messages flash -->
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                <div class="messages">
                    {% for category, message in messages %}
                        <div class="alert alert-{{ category }}">{{ message }}</div>
                    {% endfor %}
                </div>
            {% endif %}
        {% endwith %}
        
        <!-- Bouton créer -->
        <div class="actions">
            <a href="{{ url_for('main.create') }}" class="btn btn-primary">Nouvelle Tâche</a>
        </div>
        
        <!-- Liste des tâches -->
        <div class="tasks">
            {% if tasks %}
                {% for task in tasks %}
                    <div class="task-card {% if task.completed %}completed{% endif %}">
                        <div class="task-header">
                            <h3>{{ task.title }}</h3>
                            <div class="task-actions">
                                <form method="POST" action="{{ url_for('main.toggle', task_id=task.id) }}" style="display: inline;">
                                    <button type="submit" class="btn btn-sm {% if task.completed %}btn-warning{% else %}btn-success{% endif %}">
                                        {% if task.completed %}Marquer non complétée{% else %}Marquer complétée{% endif %}
                                    </button>
                                </form>
                                <a href="{{ url_for('main.update', task_id=task.id) }}" class="btn btn-sm btn-info">Modifier</a>
                                <form method="POST" action="{{ url_for('main.delete', task_id=task.id) }}" style="display: inline;" onsubmit="return confirm('Êtes-vous sûr de vouloir supprimer cette tâche ?');">
                                    <button type="submit" class="btn btn-sm btn-danger">Supprimer</button>
                                </form>
                            </div>
                        </div>
                        {% if task.description %}
                            <p class="task-description">{{ task.description }}</p>
                        {% endif %}
                        <div class="task-footer">
                            <small>Créée le {{ task.created_at.strftime('%d/%m/%Y à %H:%M') }}</small>
                            {% if task.completed %}
                                <span class="badge badge-success">Complétée</span>
                            {% else %}
                                <span class="badge badge-warning">En cours</span>
                            {% endif %}
                        </div>
                    </div>
                {% endfor %}
            {% else %}
                <p class="no-tasks">Aucune tâche pour le moment. Créez-en une !</p>
            {% endif %}
        </div>
    </div>
</body>
</html>
```

#### Explication technique
- Template Jinja2 avec syntaxe Flask
- Affichage conditionnel des messages flash
- Liste des tâches avec actions CRUD
- Formulaire de confirmation pour la suppression
- Classes CSS pour le style

---

### 2.12. Fichier templates/create.html

#### Objectif
Formulaire de création de tâche.

#### Code complet
```html
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Créer une Tâche</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <div class="container">
        <h1>Créer une Nouvelle Tâche</h1>
        
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                <div class="messages">
                    {% for category, message in messages %}
                        <div class="alert alert-{{ category }}">{{ message }}</div>
                    {% endfor %}
                </div>
            {% endif %}
        {% endwith %}
        
        <form method="POST" action="{{ url_for('main.create') }}" class="task-form">
            <div class="form-group">
                <label for="title">Titre *</label>
                <input type="text" id="title" name="title" required class="form-control">
            </div>
            
            <div class="form-group">
                <label for="description">Description</label>
                <textarea id="description" name="description" rows="4" class="form-control"></textarea>
            </div>
            
            <div class="form-actions">
                <button type="submit" class="btn btn-primary">Créer</button>
                <a href="{{ url_for('main.index') }}" class="btn btn-secondary">Annuler</a>
            </div>
        </form>
    </div>
</body>
</html>
```

---

### 2.13. Fichier templates/update.html

#### Objectif
Formulaire de modification de tâche.

#### Code complet
```html
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Modifier une Tâche</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <div class="container">
        <h1>Modifier la Tâche</h1>
        
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                <div class="messages">
                    {% for category, message in messages %}
                        <div class="alert alert-{{ category }}">{{ message }}</div>
                    {% endfor %}
                </div>
            {% endif %}
        {% endwith %}
        
        <form method="POST" action="{{ url_for('main.update', task_id=task.id) }}" class="task-form">
            <div class="form-group">
                <label for="title">Titre *</label>
                <input type="text" id="title" name="title" value="{{ task.title }}" required class="form-control">
            </div>
            
            <div class="form-group">
                <label for="description">Description</label>
                <textarea id="description" name="description" rows="4" class="form-control">{{ task.description or '' }}</textarea>
            </div>
            
            <div class="form-group">
                <label>
                    <input type="checkbox" name="completed" {% if task.completed %}checked{% endif %}>
                    Tâche complétée
                </label>
            </div>
            
            <div class="form-actions">
                <button type="submit" class="btn btn-primary">Enregistrer</button>
                <a href="{{ url_for('main.index') }}" class="btn btn-secondary">Annuler</a>
            </div>
        </form>
    </div>
</body>
</html>
```

---

### 2.14. Fichier static/style.css

#### Objectif
Styliser l'application avec un design moderne.

#### Code complet
```css
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
    padding: 20px;
}

.container {
    max-width: 800px;
    margin: 0 auto;
    background: white;
    border-radius: 10px;
    padding: 30px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
}

h1 {
    color: #333;
    margin-bottom: 30px;
    text-align: center;
}

.messages {
    margin-bottom: 20px;
}

.alert {
    padding: 12px 20px;
    border-radius: 5px;
    margin-bottom: 10px;
}

.alert-success {
    background-color: #d4edda;
    color: #155724;
    border: 1px solid #c3e6cb;
}

.alert-error {
    background-color: #f8d7da;
    color: #721c24;
    border: 1px solid #f5c6cb;
}

.actions {
    margin-bottom: 30px;
    text-align: right;
}

.btn {
    padding: 10px 20px;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    text-decoration: none;
    display: inline-block;
    font-size: 14px;
    transition: all 0.3s;
}

.btn-primary {
    background-color: #667eea;
    color: white;
}

.btn-primary:hover {
    background-color: #5568d3;
}

.btn-secondary {
    background-color: #6c757d;
    color: white;
}

.btn-secondary:hover {
    background-color: #5a6268;
}

.btn-success {
    background-color: #28a745;
    color: white;
}

.btn-warning {
    background-color: #ffc107;
    color: #212529;
}

.btn-info {
    background-color: #17a2b8;
    color: white;
}

.btn-danger {
    background-color: #dc3545;
    color: white;
}

.btn-sm {
    padding: 5px 10px;
    font-size: 12px;
}

.tasks {
    margin-top: 20px;
}

.task-card {
    background: #f8f9fa;
    border: 1px solid #dee2e6;
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 15px;
    transition: all 0.3s;
}

.task-card:hover {
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}

.task-card.completed {
    opacity: 0.7;
    background: #e9ecef;
}

.task-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
}

.task-header h3 {
    color: #333;
    flex: 1;
}

.task-actions {
    display: flex;
    gap: 10px;
}

.task-description {
    color: #666;
    margin-bottom: 10px;
    line-height: 1.6;
}

.task-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 10px;
    padding-top: 10px;
    border-top: 1px solid #dee2e6;
}

.badge {
    padding: 4px 8px;
    border-radius: 4px;
    font-size: 12px;
    font-weight: bold;
}

.badge-success {
    background-color: #28a745;
    color: white;
}

.badge-warning {
    background-color: #ffc107;
    color: #212529;
}

.no-tasks {
    text-align: center;
    color: #666;
    padding: 40px;
    font-size: 18px;
}

.task-form {
    max-width: 600px;
    margin: 0 auto;
}

.form-group {
    margin-bottom: 20px;
}

.form-group label {
    display: block;
    margin-bottom: 5px;
    color: #333;
    font-weight: 500;
}

.form-control {
    width: 100%;
    padding: 10px;
    border: 1px solid #ddd;
    border-radius: 5px;
    font-size: 14px;
    font-family: inherit;
}

.form-control:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-actions {
    display: flex;
    gap: 10px;
    justify-content: flex-end;
    margin-top: 30px;
}
```

---

### 2.15. Fichier docker-compose.yml (projet final)

#### Objectif
Configuration Docker Compose complète pour le projet.

#### Code complet
```yaml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    container_name: flask-crud-db
    environment:
      POSTGRES_DB: myapp
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: secretpassword
    volumes:
      - postgres-data:/var/lib/postgresql/data
    networks:
      - app-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

  web:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: flask-crud-app
    command: python app.py
    volumes:
      - .:/app
    ports:
      - "5000:5000"
    environment:
      DB_HOST: db
      DB_NAME: myapp
      DB_USER: postgres
      DB_PASSWORD: secretpassword
      DB_PORT: 5432
      HOST: 0.0.0.0
      PORT: 5000
      DEBUG: "True"
    depends_on:
      db:
        condition: service_healthy
    networks:
      - app-network
    restart: unless-stopped

volumes:
  postgres-data:
    driver: local

networks:
  app-network:
    driver: bridge
```

#### Explication technique
- `restart: unless-stopped` : Redémarre automatiquement en cas d'erreur
- Bind mount pour le développement : modifications en temps réel
- Healthcheck sur PostgreSQL : attend que la DB soit prête
- Variables d'environnement complètes

---

## 3. Instructions d'installation

### 3.1. Prérequis

#### Objectif
Vérifier que tous les outils nécessaires sont installés.

#### Vérifications
```bash
# Vérifier Docker
docker --version

# Vérifier Docker Compose
docker compose version
```

#### Résultat attendu
Versions de Docker et Docker Compose affichées.

---

### 3.2. Installation du projet

#### Objectif
Cloner/préparer et lancer le projet.

#### Étapes
```bash
# 1. Créer le répertoire du projet
mkdir flask-crud-app
cd flask-crud-app

# 2. Créer tous les fichiers (voir sections précédentes)

# 3. Construire et lancer avec Docker Compose
docker compose up --build

# Ou en arrière-plan
docker compose up -d --build
```

#### Résultat attendu
Les containers démarrent et l'application est accessible sur `http://localhost:5000`.

---

## 4. Commandes de test

### 4.1. Tests fonctionnels

#### Objectif
Vérifier que toutes les fonctionnalités CRUD fonctionnent.

#### Tests manuels
1. **Create** : Accéder à `http://localhost:5000/create` et créer une tâche
2. **Read** : Vérifier que la tâche apparaît sur la page d'accueil
3. **Update** : Cliquer sur "Modifier" et changer les informations
4. **Delete** : Supprimer une tâche et vérifier qu'elle disparaît
5. **Toggle** : Basculer l'état complété d'une tâche

#### Tests en ligne de commande
```bash
# Vérifier les logs
docker compose logs web
docker compose logs db

# Vérifier le statut
docker compose ps

# Tester la connexion à la base
docker compose exec db psql -U postgres -d myapp -c "SELECT * FROM tasks;"
```

---

### 4.2. Tests de persistance

#### Objectif
Vérifier que les données persistent après redémarrage.

#### Commandes
```bash
# Créer quelques tâches via l'interface web

# Arrêter les services
docker compose down

# Relancer
docker compose up -d

# Vérifier que les données sont toujours là
docker compose exec db psql -U postgres -d myapp -c "SELECT COUNT(*) FROM tasks;"
```

#### Résultat attendu
Les données sont conservées après redémarrage.

---

## 5. Section debug

### 5.1. Problèmes courants et solutions

#### Objectif
Résoudre les problèmes fréquents.

#### Problème 1 : Container ne démarre pas

##### Symptômes
```bash
docker compose ps
# Container en statut "Exited"
```

##### Solutions
```bash
# Voir les logs
docker compose logs web

# Vérifier les erreurs de connexion DB
docker compose logs web | grep -i error

# Vérifier que PostgreSQL est prêt
docker compose exec db pg_isready -U postgres
```

---

#### Problème 2 : Erreur de connexion à la base de données

##### Symptômes
```
Erreur de connexion à la base de données: could not connect to server
```

##### Solutions
```bash
# Vérifier que les deux services sont sur le même réseau
docker network inspect flask-crud-app_app-network

# Vérifier les variables d'environnement
docker compose exec web env | grep DB_

# Tester la connexion manuellement
docker compose exec web python -c "from app.database import get_db_connection; get_db_connection()"
```

---

#### Problème 3 : Port déjà utilisé

##### Symptômes
```
Error: bind: address already in use
```

##### Solutions
```bash
# Changer le port dans docker-compose.yml
ports:
  - "5001:5000"  # Au lieu de 5000:5000

# Ou arrêter le service qui utilise le port
lsof -i :5000
kill -9 <PID>
```

---

#### Problème 4 : Permissions sur les fichiers

##### Symptômes
```
Permission denied
```

##### Solutions
```bash
# Vérifier les permissions
ls -la

# Ajuster les permissions si nécessaire
chmod -R 755 .

# Ou modifier le Dockerfile pour utiliser un utilisateur avec les bonnes permissions
```

---

### 5.2. Commandes de debug utiles

#### Objectif
Outils pour diagnostiquer les problèmes.

#### Commandes
```bash
# Entrer dans un container
docker compose exec web bash
docker compose exec db sh

# Voir les processus
docker compose exec web ps aux

# Vérifier les variables d'environnement
docker compose exec web env

# Tester la connexion réseau
docker compose exec web ping -c 3 db

# Voir les logs en temps réel
docker compose logs -f web

# Inspecter un container
docker inspect flask-crud-app

# Voir l'utilisation des ressources
docker stats
```

---

## 6. Bonnes pratiques

### 6.1. Images légères

#### Objectif
Réduire la taille des images Docker.

#### Techniques
- Utiliser des images de base légères (`alpine`, `slim`)
- Multi-stage builds (voir Dockerfile)
- Nettoyer les caches après installation
- Utiliser `.dockerignore`

#### Exemple
```dockerfile
# ❌ Mauvaise pratique
FROM python:3.11

# ✅ Bonne pratique
FROM python:3.11-slim
# ou
FROM python:3.11-alpine
```

---

### 6.2. Multi-stage build

#### Objectif
Séparer l'environnement de build du runtime.

#### Avantages
- Image finale plus légère
- Pas d'outils de compilation dans l'image finale
- Sécurité renforcée

#### Exemple (déjà dans le Dockerfile)
```dockerfile
# Stage 1: Build
FROM python:3.11-slim as builder
# ... installation des dépendances

# Stage 2: Runtime
FROM python:3.11-slim
COPY --from=builder /root/.local /root/.local
# ... seulement le nécessaire
```

---

### 6.3. .dockerignore

#### Objectif
Exclure les fichiers inutiles du contexte de build.

#### Avantages
- Build plus rapide
- Image plus petite
- Sécurité (pas de fichiers sensibles)

#### Fichier (déjà créé)
Voir section 2.4.

---

### 6.4. Utilisateur non-root

#### Objectif
Exécuter les containers avec un utilisateur non-privilégié.

#### Avantages
- Sécurité : réduction des risques en cas de compromission
- Bonnes pratiques de sécurité

#### Exemple (déjà dans le Dockerfile)
```dockerfile
RUN useradd -m -u 1000 appuser
USER appuser
```

---

### 6.5. Healthchecks

#### Objectif
Vérifier automatiquement l'état des services.

#### Exemple (dans docker-compose.yml)
```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U postgres"]
  interval: 10s
  timeout: 5s
  retries: 5
```

#### Avantages
- Détection automatique des problèmes
- Gestion des dépendances (`depends_on` avec condition)

---

### 6.6. Variables d'environnement

#### Objectif
Externaliser la configuration.

#### Bonnes pratiques
- Utiliser des fichiers `.env` pour le développement
- Ne jamais commiter les secrets
- Utiliser des secrets managers en production

#### Exemple
```yaml
environment:
  DB_HOST: ${DB_HOST:-db}
  DB_PASSWORD: ${DB_PASSWORD:-secretpassword}
```

---

### 6.7. Restart policies

#### Objectif
Gérer le redémarrage automatique des containers.

#### Options
- `no` : Ne jamais redémarrer (par défaut)
- `always` : Toujours redémarrer
- `on-failure` : Redémarrer en cas d'erreur
- `unless-stopped` : Redémarrer sauf si arrêté manuellement

#### Exemple
```yaml
restart: unless-stopped
```

---

## 7. Résumé

### 7.1. Commandes essentielles Docker Compose

| Commande | Description |
|----------|-------------|
| `docker compose up` | Démarrer les services |
| `docker compose up -d` | Démarrer en arrière-plan |
| `docker compose down` | Arrêter et supprimer |
| `docker compose logs` | Voir les logs |
| `docker compose ps` | Voir le statut |
| `docker compose exec <service> <cmd>` | Exécuter une commande |
| `docker compose build` | Construire les images |

### 7.2. Structure du projet

```
flask-crud-app/
├── app/              # Code Python
├── templates/        # Templates HTML
├── static/           # Fichiers statiques
├── Dockerfile        # Build optimisé
├── docker-compose.yml # Orchestration
└── requirements.txt  # Dépendances
```

### 7.3. Points clés

1. **Docker Compose** : Simplifie la gestion multi-containers
2. **Volumes** : Persistance des données
3. **Réseaux** : Communication entre services
4. **Healthchecks** : Fiabilité des services
5. **Bonnes pratiques** : Sécurité et performance

---

## 8. Exercices supplémentaires

### Exercice 1 : Ajouter une API REST
Créer des endpoints API JSON en plus de l'interface web.

### Exercice 2 : Ajouter Redis
Intégrer Redis pour le cache et les sessions.

### Exercice 3 : Production
Créer un `docker-compose.prod.yml` avec :
- Pas de volumes de développement
- Variables d'environnement sécurisées
- Nginx comme reverse proxy

### Exercice 4 : Monitoring
Ajouter Prometheus et Grafana pour le monitoring.

---

**Fin de la PARTIE 4**

