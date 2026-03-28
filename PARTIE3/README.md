# PARTIE 3 : Docker Compose - Application Flask + PostgreSQL

## Objectifs

- Utiliser Docker Compose pour orchestrer plusieurs containers
- Créer une application Flask connectée à PostgreSQL
- Comprendre les volumes et réseaux Docker
- Gérer une application multi-containers

## Structure du projet

```
PARTIE3/
├── docker-compose.yml  # Configuration Compose
├── app.py              # Application Flask
├── Dockerfile          # Build de l'image Flask
├── requirements.txt    # Dépendances Python
└── README.md           # Ce fichier
```

## Prérequis

- Docker installé
- Docker Compose installé (inclus dans Docker Desktop)

## Instructions

### 1. Lancer l'application complète

```bash
cd PARTIE3
docker compose up --build
```

**Explication :**
- `docker compose up` : lance tous les services définis dans `docker-compose.yml`
- `--build` : reconstruit les images avant de démarrer

**Résultat attendu :** Les deux containers (web et db) démarrent

### 2. Lancer en arrière-plan

```bash
docker compose up -d --build
```

### 3. Vérifier le statut

```bash
docker compose ps
```

### 4. Tester l'application

Ouvrez votre navigateur et accédez à :
- `http://localhost:5000` - Page d'accueil
- `http://localhost:5000/db` - Test de connexion à la base de données
- `http://localhost:5000/tasks` - Liste des tâches
- `http://localhost:5000/create/Ma%20tâche` - Créer une tâche

### 5. Consulter les logs

```bash
# Tous les services
docker compose logs

# Un service spécifique
docker compose logs web
docker compose logs db

# Suivre en temps réel
docker compose logs -f
```

### 6. Exécuter une commande dans un container

```bash
# Entrer dans le container web
docker compose exec web bash

# Accéder à PostgreSQL
docker compose exec db psql -U postgres -d myapp

# Dans psql, vous pouvez exécuter :
# SELECT * FROM tasks;
# \q pour quitter
```

### 7. Vérifier les données dans la base

```bash
docker compose exec db psql -U postgres -d myapp -c "SELECT * FROM tasks;"
```

### 8. Arrêter les services

```bash
# Arrêter sans supprimer
docker compose stop

# Arrêter et supprimer les containers
docker compose down

# Arrêter et supprimer les volumes aussi (⚠️ perte de données)
docker compose down -v
```

## Explication du docker-compose.yml

### Service `db` (PostgreSQL)
- Image : `postgres:15-alpine` (légère)
- Variables d'environnement pour la configuration
- Volume `postgres-data` pour la persistance
- Healthcheck pour vérifier que la DB est prête

### Service `web` (Flask)
- Build depuis le Dockerfile local
- Port mapping `5000:5000`
- Variables d'environnement pour la connexion DB
- `depends_on` : attend que la DB soit prête
- Volume bind mount pour le développement

### Réseau
- `app-network` : réseau bridge pour la communication entre services
- Les services communiquent par nom (`db`, `web`)

### Volume
- `postgres-data` : persiste les données de PostgreSQL

## Tests de persistance

1. Créer quelques tâches via l'interface web
2. Arrêter les services : `docker compose down`
3. Relancer : `docker compose up -d`
4. Vérifier que les données sont toujours là : `docker compose exec db psql -U postgres -d myapp -c "SELECT * FROM tasks;"`

## Commandes utiles

| Commande | Description |
|----------|-------------|
| `docker compose up` | Démarrer les services |
| `docker compose up -d` | Démarrer en arrière-plan |
| `docker compose down` | Arrêter et supprimer |
| `docker compose logs` | Voir les logs |
| `docker compose ps` | Voir le statut |
| `docker compose exec <service> <cmd>` | Exécuter une commande |
| `docker compose restart <service>` | Redémarrer un service |
| `docker compose build` | Reconstruire les images |

## Dépannage

### Problème : Container web ne démarre pas

```bash
# Voir les logs
docker compose logs web

# Vérifier la connexion à la DB
docker compose exec web python -c "from app import get_db_connection; get_db_connection()"
```

### Problème : Port déjà utilisé

Modifier dans `docker-compose.yml` :
```yaml
ports:
  - "5001:5000"  # Changer 5000 en 5001
```

### Problème : Erreur de connexion à la base

Vérifier que PostgreSQL est prêt :
```bash
docker compose exec db pg_isready -U postgres
```

## Nettoyage complet

```bash
# Arrêter et supprimer tout
docker compose down -v

# Supprimer les images aussi
docker compose down -v --rmi all
```

