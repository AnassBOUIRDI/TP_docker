# PARTIE 4 : Application CRUD complète avec Docker Compose

## Objectifs

- Créer une application CRUD complète (Create, Read, Update, Delete)
- Utiliser Docker Compose pour orchestrer Flask + PostgreSQL
- Appliquer les bonnes pratiques Docker (multi-stage build, utilisateur non-root)
- Gérer une application multi-containers en production

## Structure du projet

```
PARTIE4/
├── app/
│   ├── __init__.py          # Factory Flask
│   ├── database.py          # Connexion PostgreSQL
│   ├── models.py            # Modèle Task (CRUD)
│   └── routes.py            # Routes Flask
├── templates/
│   ├── index.html           # Liste des tâches
│   ├── create.html          # Formulaire de création
│   └── update.html          # Formulaire de modification
├── static/
│   └── style.css            # Styles CSS
├── app.py                   # Point d'entrée
├── requirements.txt         # Dépendances Python
├── Dockerfile               # Build optimisé (multi-stage)
├── .dockerignore            # Fichiers à exclure
├── docker-compose.yml       # Configuration Compose
└── README.md                # Ce fichier
```

## Fonctionnalités

- ✅ **Create** : Créer de nouvelles tâches
- ✅ **Read** : Lister toutes les tâches
- ✅ **Update** : Modifier une tâche existante
- ✅ **Delete** : Supprimer une tâche
- ✅ **Toggle** : Basculer l'état complété d'une tâche
- ✅ Interface web moderne et responsive
- ✅ Persistance des données avec PostgreSQL

## Installation et lancement

### 1. Lancer l'application complète

```bash
cd PARTIE4
docker compose up --build
```

**Explication :**
- `docker compose up` : Lance tous les services (web + db)
- `--build` : Reconstruit les images avant de démarrer

**Résultat attendu :** Les deux containers démarrent et l'application est accessible

### 2. Lancer en arrière-plan

```bash
docker compose up -d --build
```

### 3. Accéder à l'application

Ouvrez votre navigateur et accédez à : **http://localhost:5000**

## Utilisation de l'application

### Créer une tâche
1. Cliquez sur "Nouvelle Tâche"
2. Remplissez le titre (obligatoire) et la description (optionnel)
3. Cliquez sur "Créer"

### Modifier une tâche
1. Cliquez sur "Modifier" sur une tâche
2. Modifiez les informations
3. Cochez/décochez "Tâche complétée" si nécessaire
4. Cliquez sur "Enregistrer"

### Supprimer une tâche
1. Cliquez sur "Supprimer" sur une tâche
2. Confirmez la suppression

### Basculer l'état complété
1. Cliquez sur "Marquer complétée" ou "Marquer non complétée"

## Commandes utiles

### Voir les logs
```bash
# Tous les services
docker compose logs

# Service web uniquement
docker compose logs web

# Service db uniquement
docker compose logs db

# Suivre en temps réel
docker compose logs -f
```

### Vérifier le statut
```bash
docker compose ps
```

### Accéder à la base de données
```bash
# Entrer dans le container PostgreSQL
docker compose exec db psql -U postgres -d myapp

# Commandes SQL utiles :
# SELECT * FROM tasks;
# \q pour quitter
```

### Voir les données directement
```bash
docker compose exec db psql -U postgres -d myapp -c "SELECT * FROM tasks;"
```

### Exécuter une commande dans le container web
```bash
docker compose exec web bash
```

### Redémarrer un service
```bash
docker compose restart web
```

### Reconstruire une image
```bash
docker compose build web
```

## Arrêter l'application

### Arrêter sans supprimer
```bash
docker compose stop
```

### Arrêter et supprimer les containers
```bash
docker compose down
```

### Arrêter et supprimer les volumes (⚠️ perte de données)
```bash
docker compose down -v
```

## Test de persistance

1. Créer quelques tâches via l'interface web
2. Arrêter les services : `docker compose down`
3. Relancer : `docker compose up -d`
4. Vérifier que les données sont toujours là en accédant à l'application

Les données sont persistées dans le volume `postgres-data`.

## Bonnes pratiques implémentées

### 1. Multi-stage build
Le Dockerfile utilise un build en deux étapes :
- **Stage 1 (builder)** : Installe les dépendances avec outils de compilation
- **Stage 2 (runtime)** : Copie uniquement les dépendances installées
- **Résultat** : Image finale plus légère

### 2. Utilisateur non-root
- Container exécuté avec l'utilisateur `appuser` (UID 1000)
- Réduit les risques de sécurité

### 3. .dockerignore
- Exclut les fichiers inutiles du contexte de build
- Build plus rapide et image plus petite

### 4. Healthcheck
- PostgreSQL vérifie automatiquement qu'il est prêt
- Flask attend que la DB soit prête avant de démarrer

### 5. Restart policy
- `restart: unless-stopped` : Redémarre automatiquement en cas d'erreur

## Dépannage

### Problème : Container web ne démarre pas

```bash
# Voir les logs
docker compose logs web

# Vérifier la connexion à la DB
docker compose exec web python -c "from app.database import get_db_connection; get_db_connection()"
```

### Problème : Erreur de connexion à la base

```bash
# Vérifier que PostgreSQL est prêt
docker compose exec db pg_isready -U postgres

# Vérifier les variables d'environnement
docker compose exec web env | grep DB_
```

### Problème : Port 5000 déjà utilisé

Modifier dans `docker-compose.yml` :
```yaml
ports:
  - "5001:5000"  # Changer 5000 en 5001
```

### Problème : Permissions

Si vous avez des problèmes de permissions, vérifiez que les fichiers appartiennent à l'utilisateur :
```bash
chmod -R 755 .
```

## Architecture

```
┌─────────────────┐         ┌──────────────────┐
│  Flask App      │ ──────> │  PostgreSQL      │
│  (Port 5000)    │         │  (Port 5432)     │
└─────────────────┘         └──────────────────┘
         │                           │
         └───────────┬───────────────┘
                     │
              ┌──────▼──────┐
              │ app-network │
              └─────────────┘
                     │
              ┌──────▼──────┐
              │postgres-data│
              │   (volume)   │
              └─────────────┘
```

## Explication des fichiers

### app/__init__.py
Factory function pour créer l'application Flask, initialise la DB et enregistre les blueprints.

### app/database.py
Gère la connexion à PostgreSQL et l'initialisation de la base (création de la table `tasks`).

### app/models.py
Modèle `Task` avec toutes les opérations CRUD :
- `get_all()` : Liste toutes les tâches
- `get_by_id()` : Récupère une tâche
- `create()` : Crée une nouvelle tâche
- `update()` : Met à jour une tâche
- `delete()` : Supprime une tâche

### app/routes.py
Routes Flask pour l'interface web :
- `/` : Liste des tâches
- `/create` : Créer une tâche
- `/update/<id>` : Modifier une tâche
- `/delete/<id>` : Supprimer une tâche
- `/toggle/<id>` : Basculer l'état complété

## Nettoyage complet

```bash
# Arrêter et supprimer tout
docker compose down -v

# Supprimer les images aussi
docker compose down -v --rmi all

# Nettoyer Docker (optionnel)
docker system prune -a
```

## Exercices supplémentaires

1. Ajouter une route API REST pour retourner les tâches en JSON
2. Ajouter un champ "priorité" aux tâches
3. Implémenter la recherche de tâches
4. Ajouter Redis pour le cache
5. Créer un `docker-compose.prod.yml` pour la production

---

**Application prête à l'emploi ! 🚀**

