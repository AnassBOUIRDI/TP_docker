# TP Docker - PARTIE 2 : Dockeriser une application Python Flask

## Objectifs de la partie 2

À la fin de cette partie, vous serez capable de :
- Créer un Dockerfile pour une application Python
- Comprendre les instructions Dockerfile essentielles
- Construire une image Docker personnalisée
- Lancer une application containerisée
- Structurer un projet pour Docker

---

## 1. Présentation de l'application

### 1.1. Application Flask simple

#### Objectif
Créer une application web Flask minimale qui sera containerisée.

#### Spécifications
- Framework : Flask (Python)
- Route principale : `/` retourne "Hello Docker"
- Port d'écoute : 5000
- Interface : 0.0.0.0 (accessible depuis l'extérieur du container)

---

## 2. Structure du projet

### 2.1. Organisation des fichiers

#### Objectif
Créer une structure de projet claire et organisée pour Docker.

#### Structure proposée
```
mon-app-flask/
├── app.py              # Application Flask
├── requirements.txt    # Dépendances Python
├── Dockerfile          # Instructions de build Docker
└── README.md           # Documentation (optionnel)
```

#### Explication technique
- **app.py** : Code source de l'application
- **requirements.txt** : Liste des packages Python nécessaires
- **Dockerfile** : Instructions pour construire l'image Docker
- Tous les fichiers doivent être dans le même répertoire (ou sous-répertoires accessibles)

#### Résultat attendu
Un répertoire de projet organisé, prêt pour la containerisation.

---

## 3. Création de l'application Flask

### 3.1. Fichier app.py

#### Objectif
Créer l'application Flask avec une route simple.

#### Code complet
```python
from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return "Hello Docker"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
```

#### Explication technique
- `from flask import Flask` : Import du framework Flask
- `app = Flask(__name__)` : Création de l'instance de l'application
- `@app.route('/')` : Décorateur définissant la route racine
- `return "Hello Docker"` : Réponse HTTP simple
- `app.run(host='0.0.0.0', port=5000)` :
  - `host='0.0.0.0'` : Écoute sur toutes les interfaces réseau (nécessaire pour Docker)
  - `port=5000` : Port d'écoute
  - `debug=True` : Mode développement (à désactiver en production)

#### Résultat attendu
Une application Flask fonctionnelle qui répond "Hello Docker" sur la route `/`.

---

### 3.2. Fichier requirements.txt

#### Objectif
Définir les dépendances Python nécessaires pour l'application.

#### Code complet
```
Flask==3.0.0
```

#### Explication technique
- Format : `<package>==<version>`
- `==` : Version exacte (recommandé pour la reproductibilité)
- Alternative : `Flask>=3.0.0` (version minimale)
- Chaque ligne = un package Python
- `pip install -r requirements.txt` installera tous les packages listés

#### Résultat attendu
Un fichier listant toutes les dépendances de l'application.

---

## 4. Création du Dockerfile

### 4.1. Vue d'ensemble du Dockerfile

#### Objectif
Créer un fichier Dockerfile qui définit comment construire l'image Docker.

#### Code complet du Dockerfile
```dockerfile
# Étape 1 : Image de base
FROM python:3.11-slim

# Étape 2 : Définir le répertoire de travail
WORKDIR /app

# Étape 3 : Copier le fichier de dépendances
COPY requirements.txt .

# Étape 4 : Installer les dépendances
RUN pip install --no-cache-dir -r requirements.txt

# Étape 5 : Copier le code de l'application
COPY app.py .

# Étape 6 : Exposer le port
EXPOSE 5000

# Étape 7 : Commande par défaut
CMD ["python", "app.py"]
```

#### Explication technique
Un Dockerfile est un script contenant des instructions pour construire une image Docker. Chaque instruction crée une nouvelle couche dans l'image.

---

### 4.2. Instruction FROM

#### Objectif
Définir l'image de base pour notre container.

#### Code
```dockerfile
FROM python:3.11-slim
```

#### Explication technique
- **FROM** : Première instruction obligatoire dans un Dockerfile
- Définit l'image de base à partir de laquelle construire
- `python:3.11-slim` :
  - `python` : Image officielle Python
  - `3.11` : Version de Python
  - `slim` : Variante allégée (moins de packages, image plus petite)
- Alternatives :
  - `python:3.11` : Version complète (plus grande)
  - `python:3.11-alpine` : Version Alpine Linux (très légère)
  - `ubuntu:22.04` : Image Ubuntu (nécessite installation manuelle de Python)

#### Bonnes pratiques
- Utiliser des tags de version spécifiques (éviter `latest`)
- Préférer les variantes `slim` ou `alpine` pour réduire la taille

#### Résultat attendu
Une image de base Python 3.11 installée dans le container.

---

### 4.3. Instruction WORKDIR

#### Objectif
Définir le répertoire de travail dans le container.

#### Code
```dockerfile
WORKDIR /app
```

#### Explication technique
- **WORKDIR** : Crée le répertoire s'il n'existe pas et s'y positionne
- `/app` : Répertoire de travail dans le container
- Toutes les commandes suivantes s'exécutent dans ce répertoire
- Équivalent à `mkdir -p /app && cd /app`
- Avantages :
  - Évite d'utiliser des chemins absolus partout
  - Organise le code de l'application
  - Facilite la maintenance

#### Bonnes pratiques
- Utiliser un chemin absolu (commençant par `/`)
- Nommer le répertoire de manière explicite (`/app`, `/usr/src/app`, etc.)

#### Résultat attendu
Le répertoire `/app` est créé et devient le répertoire courant.

---

### 4.4. Instruction COPY

#### Objectif
Copier des fichiers depuis l'hôte vers le container.

#### Code
```dockerfile
# Copier requirements.txt
COPY requirements.txt .

# Copier app.py
COPY app.py .
```

#### Explication technique
- **COPY** : Copie des fichiers/fichiers de l'hôte vers l'image
- Syntaxe : `COPY <source> <destination>`
- `requirements.txt .` :
  - Source : `requirements.txt` (fichier sur l'hôte)
  - Destination : `.` (répertoire courant, donc `/app`)
- `app.py .` : Copie `app.py` vers `/app/app.py`
- Différences avec `ADD` :
  - `COPY` : Simple copie de fichiers
  - `ADD` : Peut télécharger depuis URL et extraire des archives (moins recommandé)

#### Bonnes pratiques
- Copier `requirements.txt` avant `app.py` pour optimiser le cache Docker
- Utiliser `.dockerignore` pour exclure des fichiers inutiles
- Copier uniquement les fichiers nécessaires

#### Résultat attendu
Les fichiers `requirements.txt` et `app.py` sont copiés dans `/app` du container.

---

### 4.5. Instruction RUN

#### Objectif
Exécuter des commandes pendant la construction de l'image.

#### Code
```dockerfile
RUN pip install --no-cache-dir -r requirements.txt
```

#### Explication technique
- **RUN** : Exécute une commande dans le container pendant le build
- Crée une nouvelle couche dans l'image
- `pip install` : Installe les packages Python
- `-r requirements.txt` : Lit la liste des packages depuis le fichier
- `--no-cache-dir` :
  - Désactive le cache de pip
  - Réduit la taille de l'image finale
  - Recommandé pour les images Docker

#### Exemples supplémentaires
```dockerfile
# Installer des packages système
RUN apt-get update && apt-get install -y curl

# Créer un répertoire
RUN mkdir -p /var/log/app

# Combiner plusieurs commandes (optimisation)
RUN apt-get update && \
    apt-get install -y curl && \
    rm -rf /var/lib/apt/lists/*
```

#### Bonnes pratiques
- Combiner plusieurs commandes avec `&&` pour réduire le nombre de couches
- Nettoyer les caches après installation (`rm -rf /var/lib/apt/lists/*`)
- Utiliser `--no-cache-dir` avec pip

#### Résultat attendu
Tous les packages listés dans `requirements.txt` sont installés dans le container.

---

### 4.6. Instruction EXPOSE

#### Objectif
Documenter le port sur lequel l'application écoute.

#### Code
```dockerfile
EXPOSE 5000
```

#### Explication technique
- **EXPOSE** : Documente le port utilisé par l'application
- **Important** : N'ouvre PAS réellement le port, c'est uniquement de la documentation
- Utile pour :
  - La documentation
  - Les outils qui lisent le Dockerfile
  - `docker run -P` (mapping automatique)
- Le port doit être mappé avec `-p` lors de `docker run`

#### Différence avec `-p` dans docker run
- `EXPOSE 5000` : Documentation uniquement
- `docker run -p 8080:5000` : Mapping réel du port

#### Résultat attendu
Le Dockerfile documente que l'application utilise le port 5000.

---

### 4.7. Instruction CMD

#### Objectif
Définir la commande par défaut exécutée au démarrage du container.

#### Code
```dockerfile
CMD ["python", "app.py"]
```

#### Explication technique
- **CMD** : Commande exécutée quand le container démarre
- Format tableau (recommandé) : `["executable", "param1", "param2"]`
- Format shell : `CMD python app.py` (moins recommandé)
- Différence avec `RUN` :
  - `RUN` : Exécuté pendant le build
  - `CMD` : Exécuté au démarrage du container
- Peut être surchargé avec `docker run <image> <nouvelle_commande>`

#### Formats possibles
```dockerfile
# Format tableau (recommandé - pas de shell)
CMD ["python", "app.py"]

# Format shell (utilise /bin/sh)
CMD python app.py

# Avec paramètres
CMD ["python", "-u", "app.py"]
```

#### Différence avec ENTRYPOINT
- `CMD` : Peut être surchargé
- `ENTRYPOINT` : Ne peut pas être surchargé (sauf avec `--entrypoint`)

#### Résultat attendu
L'application Flask démarre automatiquement quand le container est lancé.

---

## 5. Construction de l'image Docker

### 5.1. Commande docker build

#### Objectif
Construire l'image Docker à partir du Dockerfile.

#### Commande
```bash
docker build -t mon-app-flask:latest .
```

#### Explication technique
- `docker build` : Construit une image à partir d'un Dockerfile
- `-t mon-app-flask:latest` : Tag de l'image
  - `mon-app-flask` : Nom de l'image
  - `latest` : Tag/version (par défaut si non spécifié)
- `.` : Contexte de build (répertoire courant)
  - Docker envoie tout le contenu de ce répertoire au daemon Docker
  - C'est pourquoi on utilise `.dockerignore`

#### Variantes de la commande
```bash
# Avec tag spécifique
docker build -t mon-app-flask:v1.0 .

# Avec Dockerfile personnalisé
docker build -f Dockerfile.prod -t mon-app-flask:prod .

# Sans cache (force la reconstruction)
docker build --no-cache -t mon-app-flask:latest .

# Afficher les logs détaillés
docker build --progress=plain -t mon-app-flask:latest .
```

#### Étapes du build
1. Docker lit le Dockerfile
2. Envoie le contexte (répertoire courant) au daemon
3. Exécute chaque instruction dans l'ordre
4. Crée une couche pour chaque instruction
5. Génère l'image finale avec le tag spécifié

#### Résultat attendu
```
[+] Building 15.2s (8/8) FINISHED
 => [internal] load build definition from Dockerfile
 => => transferring dockerfile: 38B
 => [internal] load .dockerignore
 => => transferring context: 2B
 => [internal] load metadata for docker.io/library/python:3.11-slim
 => [1/4] FROM docker.io/library/python:3.11-slim
 => [2/4] WORKDIR /app
 => [3/4] COPY requirements.txt .
 => [4/4] RUN pip install --no-cache-dir -r requirements.txt
 => [5/4] COPY app.py .
 => exporting to image
 => => exporting layers
 => => writing image sha256:abc123...
 => => naming to docker.io/library/mon-app-flask:latest
```

---

### 5.2. Vérification de l'image

#### Objectif
Confirmer que l'image a été créée avec succès.

#### Commandes
```bash
# Lister les images
docker images

# Filtrer par nom
docker images mon-app-flask

# Inspecter l'image
docker inspect mon-app-flask:latest
```

#### Résultat attendu
```
REPOSITORY       TAG       IMAGE ID       CREATED         SIZE
mon-app-flask    latest    abc123def456   2 minutes ago   150MB
python           3.11-slim xyz789uvw012   1 week ago      120MB
```

---

## 6. Lancement du container

### 6.1. Commande docker run

#### Objectif
Lancer le container avec l'application Flask.

#### Commande
```bash
docker run -d --name flask-app -p 8080:5000 mon-app-flask:latest
```

#### Explication technique
- `docker run` : Crée et démarre un container
- `-d` : Mode détaché (arrière-plan)
- `--name flask-app` : Nom du container
- `-p 8080:5000` : Mapping de port
  - `8080` : Port sur l'hôte
  - `5000` : Port dans le container (celui exposé par EXPOSE)
- `mon-app-flask:latest` : Image à utiliser

#### Résultat attendu
```
a1b2c3d4e5f6789012345678901234567890abcdef
```
(Un ID de container est affiché)

---

### 6.2. Vérification du container

#### Objectif
Vérifier que le container fonctionne correctement.

#### Commandes
```bash
# Vérifier le statut
docker ps

# Consulter les logs
docker logs flask-app

# Vérifier les logs en temps réel
docker logs -f flask-app
```

#### Résultat attendu
```
CONTAINER ID   IMAGE              COMMAND           CREATED         STATUS         PORTS                    NAMES
a1b2c3d4e5f6   mon-app-flask:latest   "python app.py"   10 seconds ago   Up 9 seconds   0.0.0.0:8080->5000/tcp   flask-app
```

Logs :
```
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
 * Running on http://172.17.0.2:5000
```

---

### 6.3. Test de l'application

#### Objectif
Tester que l'application répond correctement.

#### Méthode 1 : Navigateur web
1. Ouvrir un navigateur
2. Accéder à : `http://localhost:8080`
3. Vérifier l'affichage de "Hello Docker"

#### Méthode 2 : Ligne de commande
```bash
# Avec curl
curl http://localhost:8080

# Avec wget
wget -O- http://localhost:8080
```

#### Résultat attendu
```
Hello Docker
```

---

## 7. Optimisations du Dockerfile

### 7.1. Optimisation du cache Docker

#### Objectif
Améliorer les performances de build en optimisant l'utilisation du cache.

#### Dockerfile optimisé
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Copier requirements.txt en premier (change moins souvent)
COPY requirements.txt .

# Installer les dépendances (cache séparé)
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code ensuite (change plus souvent)
COPY app.py .

EXPOSE 5000

CMD ["python", "app.py"]
```

#### Explication technique
- **Ordre des instructions** : Important pour le cache Docker
- Copier `requirements.txt` avant `app.py` :
  - Si seul `app.py` change, Docker réutilise le cache pour l'installation des dépendances
  - Évite de réinstaller les packages à chaque modification du code
- Chaque instruction crée une couche
- Si une couche change, toutes les suivantes sont reconstruites

#### Résultat attendu
Builds plus rapides lors des modifications du code source.

---

### 7.2. Fichier .dockerignore

#### Objectif
Exclure des fichiers inutiles du contexte de build.

#### Création du fichier .dockerignore
```bash
# Créer le fichier
touch .dockerignore
```

#### Contenu du .dockerignore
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
README.md
.env
.venv
*.md
```

#### Explication technique
- `.dockerignore` : Similaire à `.gitignore`
- Fichiers listés sont exclus du contexte de build
- Avantages :
  - Build plus rapide (moins de fichiers à transférer)
  - Image plus petite
  - Sécurité (évite de copier des secrets)

#### Résultat attendu
Build plus rapide et contexte de build plus léger.

---

## 8. Commandes utiles pour le développement

### 8.1. Rebuild après modification

#### Objectif
Reconstruire l'image après modification du code.

#### Commandes
```bash
# Arrêter et supprimer l'ancien container
docker stop flask-app
docker rm flask-app

# Reconstruire l'image
docker build -t mon-app-flask:latest .

# Relancer le container
docker run -d --name flask-app -p 8080:5000 mon-app-flask:latest
```

#### Alternative avec script
Créer un script `rebuild.sh` :
```bash
#!/bin/bash
docker stop flask-app 2>/dev/null
docker rm flask-app 2>/dev/null
docker build -t mon-app-flask:latest .
docker run -d --name flask-app -p 8080:5000 mon-app-flask:latest
```

---

### 8.2. Mode développement avec volumes

#### Objectif
Développer sans reconstruire l'image à chaque modification.

#### Commande
```bash
docker run -d --name flask-app-dev \
  -p 8080:5000 \
  -v $(pwd)/app.py:/app/app.py \
  mon-app-flask:latest
```

#### Explication technique
- `-v $(pwd)/app.py:/app/app.py` : Montage de volume
  - `$(pwd)/app.py` : Fichier sur l'hôte
  - `/app/app.py` : Chemin dans le container
- Les modifications de `app.py` sur l'hôte sont immédiatement visibles
- Nécessite un rechargement automatique (Flask en mode debug)

#### Résultat attendu
Modifications du code sans rebuild de l'image.

---

## 9. Résumé des instructions Dockerfile

| Instruction | Description | Exemple |
|-------------|-------------|---------|
| `FROM` | Image de base | `FROM python:3.11-slim` |
| `WORKDIR` | Répertoire de travail | `WORKDIR /app` |
| `COPY` | Copier des fichiers | `COPY app.py .` |
| `RUN` | Exécuter une commande (build) | `RUN pip install flask` |
| `EXPOSE` | Documenter un port | `EXPOSE 5000` |
| `CMD` | Commande par défaut (runtime) | `CMD ["python", "app.py"]` |

---

## 10. Checklist de dockerisation

- [ ] Application fonctionne localement
- [ ] `requirements.txt` créé avec toutes les dépendances
- [ ] `Dockerfile` créé avec toutes les instructions nécessaires
- [ ] `.dockerignore` créé (optionnel mais recommandé)
- [ ] Image construite avec succès (`docker build`)
- [ ] Container lancé avec mapping de port (`docker run`)
- [ ] Application accessible et fonctionnelle
- [ ] Logs vérifiés (`docker logs`)

---

## 11. Exercices pratiques

### Exercice 1 : Modification de l'application
1. Modifier `app.py` pour ajouter une route `/health` qui retourne `{"status": "ok"}`
2. Reconstruire l'image
3. Tester la nouvelle route

### Exercice 2 : Versionning
1. Créer une version 1.0 de l'image : `mon-app-flask:v1.0`
2. Modifier l'application
3. Créer une version 1.1 : `mon-app-flask:v1.1`
4. Lancer les deux versions sur des ports différents

### Exercice 3 : Variables d'environnement
1. Modifier `app.py` pour utiliser une variable d'environnement `MESSAGE`
2. Utiliser `ENV` dans le Dockerfile
3. Tester avec `docker run -e MESSAGE="Hello from env"`

---

## 12. Points clés à retenir

1. **FROM** : Toujours la première instruction, définit l'image de base
2. **WORKDIR** : Organise le répertoire de travail
3. **COPY** : Copie les fichiers nécessaires (ordre important pour le cache)
4. **RUN** : Exécute pendant le build (installations, configurations)
5. **EXPOSE** : Documente les ports (ne les ouvre pas)
6. **CMD** : Commande exécutée au démarrage du container
7. **Cache Docker** : Ordre des instructions impacte les performances
8. **.dockerignore** : Optimise le contexte de build

---

**Fin de la PARTIE 2**

