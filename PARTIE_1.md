# TP Docker - PARTIE 1 : Cycle de vie des containers et mapping de ports

## Objectifs de la partie 1

À la fin de cette partie, vous serez capable de :
- Comprendre le cycle de vie d'un container Docker
- Utiliser les commandes essentielles de gestion des containers
- Mapper des ports entre l'hôte et le container
- Lancer et manipuler un container Nginx

---

## 1. Cycle de vie des containers

### 1.1. `docker run` - Créer et lancer un container

#### Objectif
Créer et démarrer un nouveau container à partir d'une image Docker.

#### Commande
```bash
docker run [options] <image>
```

#### Explication technique
- `docker run` télécharge l'image si elle n'existe pas localement
- Crée un nouveau container à partir de l'image
- Démarre le container immédiatement
- Options courantes :
  - `-d` ou `--detach` : exécute le container en arrière-plan
  - `-it` : mode interactif avec terminal
  - `-p` : mapping de ports (hôte:container)
  - `--name` : nommer le container
  - `--rm` : supprimer automatiquement le container à l'arrêt

#### Exemple
```bash
docker run -d --name mon-container nginx
```

#### Résultat attendu
- Le container démarre en arrière-plan
- Un ID unique est affiché (ex: `a1b2c3d4e5f6...`)
- Le container est accessible via `docker ps`

---

### 1.2. `docker ps` - Lister les containers

#### Objectif
Afficher la liste des containers en cours d'exécution.

#### Commandes
```bash
# Lister les containers actifs
docker ps

# Lister tous les containers (actifs + arrêtés)
docker ps -a

# Afficher uniquement les IDs
docker ps -q
```

#### Explication technique
- `docker ps` affiche uniquement les containers en cours d'exécution
- `docker ps -a` affiche tous les containers (running, stopped, exited)
- Informations affichées :
  - CONTAINER ID : identifiant unique
  - IMAGE : image utilisée
  - COMMAND : commande exécutée
  - CREATED : date de création
  - STATUS : état actuel
  - PORTS : ports mappés
  - NAMES : nom du container

#### Exemple
```bash
docker ps
```

#### Résultat attendu
```
CONTAINER ID   IMAGE     COMMAND                  CREATED         STATUS         PORTS     NAMES
a1b2c3d4e5f6   nginx     "/docker-entrypoint.…"   2 minutes ago   Up 2 minutes   80/tcp    mon-container
```

---

### 1.3. `docker stop` - Arrêter un container

#### Objectif
Arrêter proprement un container en cours d'exécution.

#### Commande
```bash
docker stop <container_id ou nom>
```

#### Explication technique
- Envoie un signal SIGTERM au processus principal du container
- Donne 10 secondes au processus pour s'arrêter proprement
- Si nécessaire, envoie SIGKILL après le délai
- Le container passe à l'état "Exited"

#### Exemple
```bash
docker stop mon-container
# ou
docker stop a1b2c3d4e5f6
```

#### Résultat attendu
- Le nom/ID du container est affiché
- Le container s'arrête proprement
- `docker ps` ne l'affiche plus (utiliser `docker ps -a` pour le voir)

---

### 1.4. `docker rm` - Supprimer un container

#### Objectif
Supprimer définitivement un container (arrêté ou actif).

#### Commandes
```bash
# Supprimer un container arrêté
docker rm <container_id ou nom>

# Supprimer un container actif (force l'arrêt)
docker rm -f <container_id ou nom>

# Supprimer tous les containers arrêtés
docker container prune
```

#### Explication technique
- Un container doit être arrêté avant d'être supprimé (sauf avec `-f`)
- La suppression est irréversible
- Les données dans le container sont perdues (sauf volumes)
- `docker container prune` nettoie tous les containers arrêtés

#### Exemple
```bash
docker rm mon-container
```

#### Résultat attendu
- Le nom/ID du container est affiché
- Le container est supprimé définitivement
- `docker ps -a` ne l'affiche plus

---

### 1.5. `docker logs` - Consulter les logs

#### Objectif
Afficher les logs d'un container pour le débogage et le monitoring.

#### Commandes
```bash
# Afficher les logs
docker logs <container_id ou nom>

# Suivre les logs en temps réel (comme tail -f)
docker logs -f <container_id ou nom>

# Afficher les dernières lignes
docker logs --tail 50 <container_id ou nom>

# Afficher avec timestamp
docker logs -t <container_id ou nom>
```

#### Explication technique
- Les logs proviennent de la sortie standard (stdout) et erreur (stderr) du processus principal
- Les logs sont stockés dans le système de fichiers Docker
- `-f` ou `--follow` : suit les nouveaux logs en temps réel
- `--tail N` : affiche les N dernières lignes
- `-t` ou `--timestamps` : ajoute les timestamps

#### Exemple
```bash
docker logs mon-container
docker logs -f mon-container
```

#### Résultat attendu
```
/docker-entrypoint.sh: /docker-entrypoint.d/ is not empty, will attempt to perform configuration
/docker-entrypoint.sh: Looking for shell scripts in /docker-entrypoint.d/
...
```

---

### 1.6. `docker exec` - Exécuter une commande dans un container

#### Objectif
Exécuter une commande dans un container en cours d'exécution.

#### Commande
```bash
docker exec [options] <container_id ou nom> <commande>
```

#### Explication technique
- Exécute une nouvelle commande dans un container actif
- `-it` : mode interactif avec terminal (nécessaire pour les shells)
- Utile pour :
  - Déboguer
  - Installer des packages
  - Modifier des fichiers
  - Inspecter l'environnement

#### Exemples
```bash
# Ouvrir un shell interactif
docker exec -it mon-container /bin/bash

# Exécuter une commande simple
docker exec mon-container ls -la

# Vérifier les processus
docker exec mon-container ps aux
```

#### Résultat attendu
- Pour `-it /bin/bash` : vous obtenez un prompt shell dans le container
- Pour les commandes simples : la sortie de la commande s'affiche

---

## 2. Mapping de ports

### 2.1. Concept du mapping de ports

#### Objectif
Comprendre comment exposer les services d'un container vers l'hôte.

#### Explication technique
- Par défaut, les ports d'un container ne sont pas accessibles depuis l'hôte
- Le mapping de ports permet de rediriger un port de l'hôte vers un port du container
- Format : `-p <port_hôte>:<port_container>`
- Exemple : `-p 8080:80` signifie que le port 8080 de l'hôte est mappé au port 80 du container

#### Schéma
```
┌─────────────┐         ┌──────────────┐
│   Hôte      │         │  Container   │
│  Port 8080  │ ──────> │  Port 80     │
└─────────────┘         └──────────────┘
```

---

### 2.2. Syntaxe de mapping

#### Commandes
```bash
# Mapping simple
docker run -p 8080:80 nginx

# Mapping avec protocole spécifique
docker run -p 8080:80/tcp nginx

# Mapping de plusieurs ports
docker run -p 8080:80 -p 3306:3306 <image>

# Mapping automatique (Docker choisit le port hôte)
docker run -p 80 nginx
```

#### Explication technique
- `-p` ou `--publish` : crée un mapping de port
- Format : `[IP_hôte:]port_hôte:port_container[/protocole]`
- Si l'IP hôte n'est pas spécifiée, le port est accessible sur toutes les interfaces (0.0.0.0)
- Le protocole peut être `tcp` ou `udp` (par défaut : `tcp`)

---

## 3. Exercice pratique : Container Nginx

### 3.1. Lancer un container Nginx

#### Objectif
Créer et démarrer un container Nginx avec mapping de port.

#### Commandes
```bash
# Lancer Nginx en arrière-plan avec mapping de port
docker run -d --name mon-nginx -p 8080:80 nginx
```

#### Explication technique
- `-d` : démarre le container en mode détaché (arrière-plan)
- `--name mon-nginx` : donne un nom explicite au container
- `-p 8080:80` : mappe le port 8080 de l'hôte vers le port 80 du container
- `nginx` : utilise l'image officielle Nginx

#### Résultat attendu
```
Unable to find image 'nginx:latest' locally
latest: Pulling from library/nginx
...
Status: Downloaded newer image for nginx:latest
a1b2c3d4e5f6789012345678901234567890abcdef
```

---

### 3.2. Vérifier que le container est actif

#### Objectif
Confirmer que le container Nginx fonctionne correctement.

#### Commandes
```bash
# Lister les containers actifs
docker ps

# Vérifier les logs
docker logs mon-nginx
```

#### Résultat attendu
```
CONTAINER ID   IMAGE     COMMAND                  CREATED         STATUS         PORTS                   NAMES
a1b2c3d4e5f6   nginx     "/docker-entrypoint.…"   10 seconds ago  Up 9 seconds   0.0.0.0:8080->80/tcp    mon-nginx
```

Note : Le mapping de port `0.0.0.0:8080->80/tcp` est visible dans la colonne PORTS.

---

### 3.3. Tester dans le navigateur

#### Objectif
Accéder à Nginx via le navigateur web.

#### Étapes
1. Ouvrir un navigateur web
2. Accéder à l'URL : `http://localhost:8080`
3. Vous devriez voir la page de bienvenue de Nginx

#### Résultat attendu
- Page web Nginx s'affiche avec le message "Welcome to nginx!"
- Le serveur répond correctement sur le port 8080

#### Alternative en ligne de commande
```bash
# Tester avec curl
curl http://localhost:8080

# Ou avec wget
wget -O- http://localhost:8080
```

---

### 3.4. Manipuler les logs

#### Objectif
Consulter et suivre les logs du container Nginx.

#### Commandes
```bash
# Afficher tous les logs
docker logs mon-nginx

# Afficher les 20 dernières lignes
docker logs --tail 20 mon-nginx

# Suivre les logs en temps réel
docker logs -f mon-nginx
```

#### Explication technique
- Les logs montrent les requêtes HTTP reçues par Nginx
- Rafraîchir la page dans le navigateur génère de nouvelles entrées dans les logs
- `-f` permet de voir les requêtes en temps réel

#### Résultat attendu
```
/docker-entrypoint.sh: /docker-entrypoint.d/ is not empty, will attempt to perform configuration
...
172.17.0.1 - - [01/Jan/2024:10:00:00 +0000] "GET / HTTP/1.1" 200 615 "-" "Mozilla/5.0..."
```

---

### 3.5. Exécuter des commandes dans le container

#### Objectif
Explorer l'intérieur du container avec `docker exec`.

#### Commandes
```bash
# Ouvrir un shell interactif
docker exec -it mon-nginx /bin/bash

# Une fois dans le container, explorer :
ls -la /usr/share/nginx/html
cat /etc/nginx/nginx.conf
exit
```

#### Commandes alternatives (sans entrer dans le container)
```bash
# Lister les fichiers du répertoire web
docker exec mon-nginx ls -la /usr/share/nginx/html

# Afficher la configuration Nginx
docker exec mon-nginx cat /etc/nginx/nginx.conf

# Vérifier les processus
docker exec mon-nginx ps aux
```

#### Résultat attendu
- Accès au système de fichiers du container
- Visualisation de la configuration Nginx
- Liste des processus en cours d'exécution

---

### 3.6. Arrêter le container

#### Objectif
Arrêter proprement le container Nginx.

#### Commandes
```bash
# Arrêter le container
docker stop mon-nginx

# Vérifier qu'il est arrêté
docker ps -a
```

#### Résultat attendu
```
CONTAINER ID   IMAGE     COMMAND                  CREATED         STATUS                     PORTS     NAMES
a1b2c3d4e5f6   nginx     "/docker-entrypoint.…"   5 minutes ago   Exited (0) 2 seconds ago             mon-nginx
```

Note : Le STATUS indique "Exited (0)" et la colonne PORTS est vide.

---

### 3.7. Redémarrer le container

#### Objectif
Relancer un container arrêté.

#### Commande
```bash
docker start mon-nginx
```

#### Explication technique
- `docker start` redémarre un container existant (arrêté)
- Contrairement à `docker run`, ne crée pas un nouveau container
- Conserve toutes les configurations précédentes

#### Résultat attendu
- Le container redémarre
- `docker ps` le montre à nouveau comme actif
- Le service est à nouveau accessible sur `http://localhost:8080`

---

### 3.8. Supprimer le container

#### Objectif
Nettoyer en supprimant le container.

#### Commandes
```bash
# Arrêter le container s'il est actif
docker stop mon-nginx

# Supprimer le container
docker rm mon-nginx

# Vérifier la suppression
docker ps -a
```

#### Résultat attendu
- Le container est supprimé définitivement
- `docker ps -a` ne l'affiche plus
- L'image Nginx reste disponible localement (non supprimée)

---

## 4. Résumé des commandes essentielles

| Commande | Description | Exemple |
|----------|-------------|---------|
| `docker run` | Créer et lancer un container | `docker run -d nginx` |
| `docker ps` | Lister les containers actifs | `docker ps` |
| `docker ps -a` | Lister tous les containers | `docker ps -a` |
| `docker stop` | Arrêter un container | `docker stop mon-container` |
| `docker start` | Redémarrer un container | `docker start mon-container` |
| `docker rm` | Supprimer un container | `docker rm mon-container` |
| `docker logs` | Afficher les logs | `docker logs mon-container` |
| `docker exec` | Exécuter une commande | `docker exec -it mon-container /bin/bash` |
| `-p` | Mapping de ports | `-p 8080:80` |

---

## 5. Points clés à retenir

1. **Cycle de vie** : run → ps → logs/exec → stop → rm
2. **Mapping de ports** : `-p <port_hôte>:<port_container>` expose les services
3. **Mode détaché** : `-d` pour lancer en arrière-plan
4. **Noms explicites** : `--name` facilite la gestion des containers
5. **Logs** : `docker logs -f` pour suivre en temps réel
6. **Exécution** : `docker exec -it` pour un shell interactif

---

## 6. Exercices supplémentaires (optionnel)

1. Lancer un container Apache avec mapping sur le port 9090
2. Créer un container avec plusieurs ports mappés (ex: 8080:80 et 8443:443)
3. Utiliser `docker exec` pour modifier le fichier HTML par défaut de Nginx
4. Créer plusieurs containers Nginx avec des ports différents (8080, 8081, 8082)
5. Nettoyer tous les containers arrêtés avec `docker container prune`

---

**Fin de la PARTIE 1**

