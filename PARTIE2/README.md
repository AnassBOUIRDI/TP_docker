# PARTIE 2 : Dockeriser une application Python Flask

## Objectifs

- Créer un Dockerfile pour une application Python
- Comprendre les instructions Dockerfile essentielles
- Construire une image Docker personnalisée
- Lancer une application containerisée

## Structure du projet

```
PARTIE2/
├── app.py              # Application Flask
├── requirements.txt    # Dépendances Python
├── Dockerfile          # Instructions de build Docker
└── README.md           # Ce fichier
```

## Instructions

### 1. Construire l'image Docker

```bash
cd PARTIE2
docker build -t mon-app-flask:latest .
```

**Explication :**
- `docker build` : construit une image à partir du Dockerfile
- `-t mon-app-flask:latest` : tag de l'image (nom:version)
- `.` : répertoire de build (répertoire courant)

**Résultat attendu :** L'image est construite avec succès

### 2. Vérifier l'image

```bash
docker images mon-app-flask
```

### 3. Lancer le container

```bash
docker run -d --name flask-app -p 8080:5000 mon-app-flask:latest
```

**Explication :**
- `-d` : mode détaché (arrière-plan)
- `--name flask-app` : nom du container
- `-p 8080:5000` : mapping de port (hôte:container)
- `mon-app-flask:latest` : image à utiliser

### 4. Tester l'application

Ouvrez votre navigateur et accédez à : `http://localhost:8080`

Vous devriez voir : **Hello Docker**

Ou en ligne de commande :
```bash
curl http://localhost:8080
```

### 5. Consulter les logs

```bash
docker logs flask-app
```

### 6. Exécuter une commande dans le container

```bash
docker exec -it flask-app /bin/bash
```

### 7. Arrêter et supprimer le container

```bash
docker stop flask-app
docker rm flask-app
```

## Explication du Dockerfile

- **FROM python:3.11-slim** : Image de base Python (version légère)
- **WORKDIR /app** : Définit le répertoire de travail
- **COPY requirements.txt .** : Copie le fichier de dépendances
- **RUN pip install** : Installe les packages Python
- **COPY app.py .** : Copie le code de l'application
- **EXPOSE 5000** : Documente le port utilisé
- **CMD ["python", "app.py"]** : Commande exécutée au démarrage

## Exercices supplémentaires

1. Modifier `app.py` pour ajouter une route `/health` qui retourne `{"status": "ok"}`
2. Reconstruire l'image et tester la nouvelle route
3. Créer une version 1.0 et 1.1 de l'image avec des tags différents
4. Utiliser un fichier `.dockerignore` pour exclure des fichiers du build

## Nettoyage

```bash
# Supprimer le container
docker rm flask-app

# Supprimer l'image
docker rmi mon-app-flask:latest
```

