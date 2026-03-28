# TP Docker - PARTIE 3 : Volumes et réseaux Docker

## Objectifs de la partie 3

À la fin de cette partie, vous serez capable de :
- Comprendre et utiliser les volumes Docker pour la persistance des données
- Différencier les bind mounts et les named volumes
- Créer et gérer des réseaux Docker personnalisés
- Faire communiquer plusieurs containers via un réseau
- Configurer une application multi-containers (Flask + PostgreSQL)

---

## 1. Volumes Docker

### 1.1. Introduction aux volumes

#### Objectif
Comprendre le concept de volumes Docker et leur utilité.

#### Explication technique
- **Problème** : Par défaut, les données dans un container sont éphémères
- Si un container est supprimé, toutes ses données sont perdues
- **Solution** : Les volumes Docker permettent de persister les données
- Les volumes existent indépendamment du cycle de vie des containers
- Types de volumes :
  - **Named volumes** : Gérés par Docker, stockés dans `/var/lib/docker/volumes/`
  - **Bind mounts** : Pointent vers un répertoire spécifique de l'hôte
  - **Anonymous volumes** : Créés automatiquement, difficiles à référencer

#### Cas d'usage
- Bases de données (données persistantes)
- Fichiers de configuration
- Logs à conserver
- Partages de fichiers entre containers

---

### 1.2. Création d'un volume nommé

#### Objectif
Créer un volume Docker nommé pour stocker des données.

#### Commandes
```bash
# Créer un volume nommé
docker volume create mon-volume

# Lister tous les volumes
docker volume ls

# Inspecter un volume
docker volume inspect mon-volume
```

#### Explication technique
- `docker volume create` : Crée un volume nommé
- Le volume est stocké dans `/var/lib/docker/volumes/<nom>/_data` (Linux)
- Sur macOS/Windows, Docker Desktop gère l'emplacement
- Un volume nommé peut être réutilisé par plusieurs containers
- Avantages :
  - Facile à référencer par nom
  - Géré par Docker (portabilité)
  - Peut être sauvegardé/restauré facilement

#### Résultat attendu
```
mon-volume
```

Inspection :
```json
[
    {
        "CreatedAt": "2024-01-15T10:00:00Z",
        "Driver": "local",
        "Labels": {},
        "Mountpoint": "/var/lib/docker/volumes/mon-volume/_data",
        "Name": "mon-volume",
        "Options": {},
        "Scope": "local"
    }
]
```

---

### 1.3. Utilisation d'un volume avec un container

#### Objectif
Monter un volume dans un container pour persister des données.

#### Commandes
```bash
# Lancer un container avec un volume
docker run -d --name test-volume \
  -v mon-volume:/data \
  alpine:latest \
  sh -c "echo 'Hello from volume' > /data/test.txt && tail -f /dev/null"

# Vérifier le contenu du volume
docker exec test-volume cat /data/test.txt
```

#### Explication technique
- `-v mon-volume:/data` : Monte le volume nommé dans `/data`
  - `mon-volume` : Nom du volume (créé automatiquement s'il n'existe pas)
  - `/data` : Point de montage dans le container
- Syntaxe : `-v <nom_volume>:<chemin_container>`
- Le volume est monté au démarrage du container
- Les données écrites dans `/data` sont persistées dans le volume

#### Résultat attendu
```
Hello from volume
```

---

### 1.4. Test de persistance des données

#### Objectif
Démontrer que les données persistent même après suppression du container.

#### Commandes
```bash
# Étape 1 : Créer un container avec un volume et écrire des données
docker run -d --name container1 \
  -v mon-volume:/data \
  alpine:latest \
  sh -c "echo 'Données importantes' > /data/important.txt && tail -f /dev/null"

# Étape 2 : Vérifier les données
docker exec container1 cat /data/important.txt

# Étape 3 : Supprimer le container
docker stop container1
docker rm container1

# Étape 4 : Créer un nouveau container avec le même volume
docker run -d --name container2 \
  -v mon-volume:/data \
  alpine:latest \
  sh -c "tail -f /dev/null"

# Étape 5 : Vérifier que les données sont toujours présentes
docker exec container2 cat /data/important.txt
```

#### Explication technique
- Les données dans un volume persistent indépendamment des containers
- Même si tous les containers utilisant le volume sont supprimés, le volume existe toujours
- Un nouveau container peut monter le même volume et accéder aux données
- C'est le mécanisme principal pour la persistance des données en Docker

#### Résultat attendu
```
Données importantes
```
Les données sont toujours présentes après suppression et recréation du container.

---

### 1.5. Suppression d'un volume

#### Objectif
Apprendre à supprimer un volume Docker.

#### Commandes
```bash
# Lister les volumes
docker volume ls

# Supprimer un volume (doit être non utilisé)
docker volume rm mon-volume

# Supprimer tous les volumes non utilisés
docker volume prune
```

#### Explication technique
- `docker volume rm` : Supprime un volume spécifique
- **Important** : Un volume doit être non utilisé (aucun container ne l'utilise)
- Si un container utilise le volume :
  1. Arrêter le container : `docker stop <container>`
  2. Supprimer le container : `docker rm <container>`
  3. Supprimer le volume : `docker volume rm <volume>`
- `docker volume prune` : Supprime tous les volumes non utilisés (attention : irréversible)

#### Résultat attendu
```
mon-volume
```
Le volume est supprimé de la liste.

---

### 1.6. Bind mount vs Named volume

#### Objectif
Comprendre les différences entre bind mount et named volume.

#### Explication technique

**Named Volume** :
- Géré par Docker
- Stocké dans `/var/lib/docker/volumes/` (Linux)
- Portable entre machines
- Recommandé pour les données de production
- Syntaxe : `-v nom-volume:/chemin/container`

**Bind Mount** :
- Pointe vers un répertoire spécifique de l'hôte
- Contrôle total sur l'emplacement
- Utile pour le développement (modifications immédiates)
- Peut poser des problèmes de permissions
- Syntaxe : `-v /chemin/hôte:/chemin/container`

---

### 1.7. Exemple : Named volume

#### Objectif
Utiliser un named volume pour une base de données.

#### Commandes
```bash
# Créer un volume pour PostgreSQL
docker volume create postgres-data

# Lancer PostgreSQL avec le volume
docker run -d --name postgres-db \
  -e POSTGRES_PASSWORD=secret \
  -v postgres-data:/var/lib/postgresql/data \
  postgres:15

# Vérifier que le volume est utilisé
docker volume inspect postgres-data
```

#### Explication technique
- `postgres-data` : Volume nommé créé explicitement
- `/var/lib/postgresql/data` : Répertoire par défaut de PostgreSQL pour les données
- Toutes les données de la base sont stockées dans le volume
- Le container peut être supprimé et recréé sans perte de données

#### Résultat attendu
Le container PostgreSQL démarre et les données sont persistées dans le volume.

---

### 1.8. Exemple : Bind mount

#### Objectif
Utiliser un bind mount pour le développement.

#### Commandes
```bash
# Créer un répertoire sur l'hôte
mkdir -p ~/docker-data

# Lancer un container avec bind mount
docker run -d --name test-bind \
  -v ~/docker-data:/data \
  alpine:latest \
  sh -c "echo 'Hello from bind mount' > /data/test.txt && tail -f /dev/null"

# Vérifier sur l'hôte
cat ~/docker-data/test.txt

# Modifier sur l'hôte
echo "Modified from host" > ~/docker-data/test.txt

# Vérifier dans le container
docker exec test-bind cat /data/test.txt
```

#### Explication technique
- `~/docker-data` : Répertoire sur l'hôte (chemin absolu ou relatif)
- `/data` : Point de montage dans le container
- Les modifications sur l'hôte sont immédiatement visibles dans le container
- Utile pour le développement : modifications du code sans rebuild

#### Résultat attendu
```
Hello from bind mount
Modified from host
```
Les modifications sont synchronisées entre l'hôte et le container.

---

### 1.9. Comparaison pratique

#### Objectif
Comparer visuellement les deux approches.

#### Tableau comparatif

| Caractéristique | Named Volume | Bind Mount |
|----------------|--------------|------------|
| **Gestion** | Par Docker | Par l'utilisateur |
| **Emplacement** | `/var/lib/docker/volumes/` | Chemin spécifié |
| **Portabilité** | ✅ Haute | ❌ Dépend du chemin hôte |
| **Performance** | ✅ Optimisée | Variable |
| **Développement** | ⚠️ Moins pratique | ✅ Idéal |
| **Production** | ✅ Recommandé | ⚠️ À éviter généralement |
| **Permissions** | ✅ Gérées par Docker | ⚠️ Peuvent poser problème |

#### Recommandations
- **Production** : Utiliser des named volumes
- **Développement** : Utiliser des bind mounts pour le code
- **Données de production** : Toujours des named volumes

---

## 2. Réseaux Docker

### 2.1. Introduction aux réseaux Docker

#### Objectif
Comprendre le système de réseaux Docker.

#### Explication technique
- Par défaut, Docker crée 3 réseaux :
  - **bridge** : Réseau par défaut pour les containers
  - **host** : Utilise directement le réseau de l'hôte
  - **none** : Aucune connectivité réseau
- Les containers sur le même réseau peuvent communiquer par nom
- Isolation : containers sur des réseaux différents ne communiquent pas
- Types de réseaux :
  - **bridge** : Réseau isolé (par défaut)
  - **host** : Partage le réseau de l'hôte
  - **overlay** : Pour Docker Swarm (multi-hôte)
  - **macvlan** : Attribution d'adresses MAC aux containers

#### Avantages des réseaux personnalisés
- Isolation logique des applications
- Communication par nom de container (DNS automatique)
- Meilleure organisation
- Sécurité renforcée

---

### 2.2. Création d'un réseau bridge personnalisé

#### Objectif
Créer un réseau Docker personnalisé pour isoler des containers.

#### Commandes
```bash
# Créer un réseau bridge personnalisé
docker network create mon-reseau

# Lister tous les réseaux
docker network ls

# Inspecter le réseau
docker network inspect mon-reseau
```

#### Explication technique
- `docker network create` : Crée un nouveau réseau
- Par défaut, crée un réseau de type `bridge`
- Options disponibles :
  - `--driver bridge` : Type de réseau (par défaut)
  - `--subnet 172.20.0.0/16` : Sous-réseau personnalisé
  - `--gateway 172.20.0.1` : Passerelle par défaut
- Le réseau fournit automatiquement un DNS interne
- Les containers peuvent se résoudre par nom

#### Résultat attendu
```
mon-reseau
```

Inspection :
```json
[
    {
        "Name": "mon-reseau",
        "Id": "abc123...",
        "Created": "2024-01-15T10:00:00Z",
        "Scope": "local",
        "Driver": "bridge",
        "IPAM": {
            "Driver": "default",
            "Config": [
                {
                    "Subnet": "172.18.0.0/16",
                    "Gateway": "172.18.0.1"
                }
            ]
        }
    }
]
```

---

### 2.3. Lancer des containers sur un réseau

#### Objectif
Connecter des containers à un réseau personnalisé.

#### Commandes
```bash
# Lancer un container sur le réseau
docker run -d --name container1 \
  --network mon-reseau \
  alpine:latest \
  sh -c "ping -c 3 container2 || tail -f /dev/null"

# Lancer un autre container sur le même réseau
docker run -d --name container2 \
  --network mon-reseau \
  alpine:latest \
  sh -c "tail -f /dev/null"

# Tester la communication
docker exec container1 ping -c 3 container2
```

#### Explication technique
- `--network mon-reseau` : Connecte le container au réseau spécifié
- Les containers sur le même réseau peuvent communiquer par nom
- Le DNS Docker résout automatiquement les noms de containers
- Pas besoin de connaître les adresses IP
- Les containers peuvent aussi communiquer par IP si nécessaire

#### Résultat attendu
```
PING container2 (172.18.0.3): 56 data bytes
64 bytes from 172.18.0.3: seq=0 ttl=64 time=0.123 ms
64 bytes from 172.18.0.3: seq=1 ttl=64 time=0.098 ms
64 bytes from 172.18.0.3: seq=2 ttl=64 time=0.105 ms
```

---

### 2.4. Application Flask + PostgreSQL

#### Objectif
Créer une application multi-containers avec Flask et PostgreSQL communiquant via un réseau Docker.

#### Architecture
```
┌─────────────────┐         ┌──────────────────┐
│  Flask App      │ ──────> │  PostgreSQL      │
│  (Port 5000)    │         │  (Port 5432)     │
└─────────────────┘         └──────────────────┘
         │                           │
         └───────────┬───────────────┘
                     │
              ┌──────▼──────┐
              │ mon-reseau  │
              └─────────────┘
```

---

### 2.5. Préparation de l'application Flask

#### Objectif
Créer une application Flask qui se connecte à PostgreSQL.

#### Structure du projet
```
flask-postgres/
├── app.py
├── requirements.txt
└── Dockerfile
```

#### Fichier app.py
```python
from flask import Flask
import psycopg2
import os

app = Flask(__name__)

def get_db_connection():
    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST', 'postgres-db'),
        database=os.environ.get('DB_NAME', 'mydb'),
        user=os.environ.get('DB_USER', 'postgres'),
        password=os.environ.get('DB_PASSWORD', 'secret')
    )
    return conn

@app.route('/')
def hello():
    return "Hello from Flask + PostgreSQL!"

@app.route('/db')
def test_db():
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

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
```

#### Fichier requirements.txt
```
Flask==3.0.0
psycopg2-binary==2.9.9
```

#### Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 5000

CMD ["python", "app.py"]
```

---

### 2.6. Création du réseau et des volumes

#### Objectif
Préparer l'infrastructure réseau et de stockage.

#### Commandes
```bash
# Créer le réseau
docker network create app-network

# Créer le volume pour PostgreSQL
docker volume create postgres-data
```

#### Explication technique
- `app-network` : Réseau isolé pour l'application
- `postgres-data` : Volume pour persister les données de la base
- Ces ressources existent indépendamment des containers

#### Résultat attendu
Réseau et volume créés et prêts à être utilisés.

---

### 2.7. Lancement de PostgreSQL

#### Objectif
Lancer un container PostgreSQL sur le réseau personnalisé.

#### Commandes
```bash
# Lancer PostgreSQL
docker run -d --name postgres-db \
  --network app-network \
  -e POSTGRES_DB=mydb \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=secret \
  -v postgres-data:/var/lib/postgresql/data \
  postgres:15

# Vérifier que PostgreSQL est actif
docker logs postgres-db

# Tester la connexion
docker exec -it postgres-db psql -U postgres -d mydb -c "SELECT version();"
```

#### Explication technique
- `--network app-network` : Connecte PostgreSQL au réseau
- `--name postgres-db` : Nom utilisé par Flask pour la connexion
- Variables d'environnement :
  - `POSTGRES_DB` : Nom de la base de données
  - `POSTGRES_USER` : Utilisateur
  - `POSTGRES_PASSWORD` : Mot de passe
- `-v postgres-data:/var/lib/postgresql/data` : Persistance des données
- Le container est accessible par le nom `postgres-db` depuis les autres containers du réseau

#### Résultat attendu
```
PostgreSQL 15.x on x86_64-pc-linux-gnu, compiled by gcc...
```

---

### 2.8. Construction de l'image Flask

#### Objectif
Construire l'image Docker de l'application Flask.

#### Commandes
```bash
# Se placer dans le répertoire du projet
cd flask-postgres

# Construire l'image
docker build -t flask-app:latest .

# Vérifier l'image
docker images flask-app
```

#### Résultat attendu
Image `flask-app:latest` créée avec succès.

---

### 2.9. Lancement de l'application Flask

#### Objectif
Lancer Flask sur le même réseau que PostgreSQL.

#### Commandes
```bash
# Lancer Flask
docker run -d --name flask-app \
  --network app-network \
  -p 8080:5000 \
  -e DB_HOST=postgres-db \
  -e DB_NAME=mydb \
  -e DB_USER=postgres \
  -e DB_PASSWORD=secret \
  flask-app:latest

# Vérifier les logs
docker logs flask-app

# Vérifier le statut
docker ps
```

#### Explication technique
- `--network app-network` : Même réseau que PostgreSQL
- `-p 8080:5000` : Mapping de port pour accéder depuis l'hôte
- Variables d'environnement pour la connexion DB :
  - `DB_HOST=postgres-db` : Nom du container PostgreSQL (résolu par DNS Docker)
  - `DB_NAME`, `DB_USER`, `DB_PASSWORD` : Identifiants de connexion
- Flask peut maintenant se connecter à PostgreSQL via le nom `postgres-db`

#### Résultat attendu
```
CONTAINER ID   IMAGE           COMMAND           CREATED         STATUS         PORTS                    NAMES
abc123...      flask-app:latest "python app.py"   10 seconds ago  Up 9 seconds   0.0.0.0:8080->5000/tcp   flask-app
def456...      postgres:15     "docker-entrypoint.sh postgres"   2 minutes ago   Up 2 minutes   5432/tcp   postgres-db
```

---

### 2.10. Test de la connexion à la base de données

#### Objectif
Vérifier que Flask peut communiquer avec PostgreSQL.

#### Commandes
```bash
# Tester la route principale
curl http://localhost:8080/

# Tester la connexion à la base de données
curl http://localhost:8080/db
```

#### Explication technique
- La route `/` teste que Flask fonctionne
- La route `/db` teste la connexion à PostgreSQL
- Flask utilise le nom `postgres-db` pour se connecter
- Le DNS Docker résout automatiquement `postgres-db` en adresse IP
- La communication se fait sur le réseau isolé `app-network`

#### Résultat attendu
```bash
# Route principale
Hello from Flask + PostgreSQL!

# Route /db
PostgreSQL version: PostgreSQL 15.x on x86_64-pc-linux-gnu, compiled by gcc...
```

---

### 2.11. Vérification de la communication réseau

#### Objectif
Vérifier que les containers communiquent bien via le réseau.

#### Commandes
```bash
# Inspecter le réseau
docker network inspect app-network

# Vérifier la connectivité depuis Flask
docker exec flask-app ping -c 3 postgres-db

# Vérifier les variables d'environnement
docker exec flask-app env | grep DB_
```

#### Explication technique
- `docker network inspect` : Affiche tous les containers connectés
- `ping` : Teste la connectivité réseau
- Les containers apparaissent dans la section `Containers` du réseau
- Chaque container a une adresse IP dans le sous-réseau du réseau

#### Résultat attendu
```json
{
    "Containers": {
        "abc123...": {
            "Name": "flask-app",
            "IPv4Address": "172.18.0.2/16"
        },
        "def456...": {
            "Name": "postgres-db",
            "IPv4Address": "172.18.0.3/16"
        }
    }
}
```

Ping :
```
PING postgres-db (172.18.0.3): 56 data bytes
64 bytes from 172.18.0.3: seq=0 ttl=64 time=0.123 ms
```

---

### 2.12. Test de persistance des données

#### Objectif
Vérifier que les données PostgreSQL persistent après redémarrage.

#### Commandes
```bash
# Créer une table de test
docker exec -it postgres-db psql -U postgres -d mydb -c "CREATE TABLE test (id SERIAL PRIMARY KEY, message TEXT);"
docker exec -it postgres-db psql -U postgres -d mydb -c "INSERT INTO test (message) VALUES ('Données persistantes');"

# Vérifier les données
docker exec -it postgres-db psql -U postgres -d mydb -c "SELECT * FROM test;"

# Arrêter et supprimer le container PostgreSQL
docker stop postgres-db
docker rm postgres-db

# Relancer PostgreSQL (même volume)
docker run -d --name postgres-db \
  --network app-network \
  -e POSTGRES_DB=mydb \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=secret \
  -v postgres-data:/var/lib/postgresql/data \
  postgres:15

# Attendre quelques secondes que PostgreSQL démarre
sleep 5

# Vérifier que les données sont toujours là
docker exec -it postgres-db psql -U postgres -d mydb -c "SELECT * FROM test;"
```

#### Explication technique
- Les données sont stockées dans le volume `postgres-data`
- Même après suppression du container, le volume persiste
- Un nouveau container montant le même volume retrouve les données
- C'est le mécanisme standard pour la persistance des bases de données

#### Résultat attendu
```
 id |        message        
----+-----------------------
  1 | Données persistantes
```
Les données sont toujours présentes après redémarrage.

---

### 2.13. Nettoyage

#### Objectif
Apprendre à nettoyer les ressources créées.

#### Commandes
```bash
# Arrêter les containers
docker stop flask-app postgres-db

# Supprimer les containers
docker rm flask-app postgres-db

# Supprimer le réseau (doit être vide)
docker network rm app-network

# Supprimer le volume (attention : perte de données)
docker volume rm postgres-data

# Ou supprimer tous les volumes non utilisés
docker volume prune
```

#### Explication technique
- Un réseau doit être vide (aucun container connecté) pour être supprimé
- Les volumes peuvent être supprimés même s'ils contiennent des données
- `docker volume prune` : Supprime tous les volumes non utilisés (irréversible)

#### Résultat attendu
Toutes les ressources sont supprimées.

---

## 3. Résumé des commandes essentielles

### 3.1. Volumes

| Commande | Description |
|----------|-------------|
| `docker volume create <nom>` | Créer un volume |
| `docker volume ls` | Lister les volumes |
| `docker volume inspect <nom>` | Inspecter un volume |
| `docker volume rm <nom>` | Supprimer un volume |
| `docker volume prune` | Supprimer les volumes non utilisés |
| `-v <nom>:/chemin` | Monter un named volume |
| `-v /hôte:/container` | Monter un bind mount |

### 3.2. Réseaux

| Commande | Description |
|----------|-------------|
| `docker network create <nom>` | Créer un réseau |
| `docker network ls` | Lister les réseaux |
| `docker network inspect <nom>` | Inspecter un réseau |
| `docker network rm <nom>` | Supprimer un réseau |
| `--network <nom>` | Connecter un container au réseau |
| `docker network prune` | Supprimer les réseaux non utilisés |

---

## 4. Points clés à retenir

### Volumes
1. **Named volumes** : Gérés par Docker, recommandés pour la production
2. **Bind mounts** : Utiles pour le développement, pointent vers l'hôte
3. Les données dans les volumes persistent après suppression des containers
4. Un volume peut être partagé entre plusieurs containers
5. Toujours utiliser des volumes pour les bases de données

### Réseaux
1. Les containers sur le même réseau peuvent communiquer par nom
2. Le DNS Docker résout automatiquement les noms de containers
3. Les réseaux isolent les applications (sécurité)
4. Un container peut être sur plusieurs réseaux
5. Utiliser des réseaux personnalisés pour les applications multi-containers

### Bonnes pratiques
- Utiliser des named volumes pour les données de production
- Créer un réseau par application
- Nommer les containers de manière explicite
- Utiliser des variables d'environnement pour la configuration
- Documenter les dépendances entre containers

---

## 5. Exercices pratiques

### Exercice 1 : Volume partagé
1. Créer un volume nommé `shared-data`
2. Lancer deux containers montant ce volume
3. Écrire un fichier depuis le premier container
4. Lire le fichier depuis le second container

### Exercice 2 : Réseau multi-containers
1. Créer un réseau `test-network`
2. Lancer 3 containers Alpine sur ce réseau
3. Tester la communication entre tous les containers par ping

### Exercice 3 : Application complète
1. Créer une application Node.js + MongoDB
2. Utiliser un réseau personnalisé
3. Utiliser un volume pour MongoDB
4. Tester la persistance des données

### Exercice 4 : Isolation
1. Créer deux réseaux différents
2. Lancer des containers sur chaque réseau
3. Démontrer qu'ils ne peuvent pas communiquer

---

**Fin de la PARTIE 3**

