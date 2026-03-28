# PARTIE 1 : Cycle de vie des containers et mapping de ports

## Objectifs

- Comprendre le cycle de vie d'un container Docker
- Utiliser les commandes essentielles de gestion des containers
- Mapper des ports entre l'hôte et le container
- Lancer et manipuler un container Nginx

## Prérequis

- Docker installé sur votre machine
- Accès à un terminal

## Exercices pratiques

### 1. Lancer un container Nginx

```bash
docker run -d --name mon-nginx -p 8080:80 nginx
```

**Explication :**
- `-d` : démarre le container en arrière-plan
- `--name mon-nginx` : donne un nom au container
- `-p 8080:80` : mappe le port 8080 de l'hôte vers le port 80 du container
- `nginx` : image à utiliser

**Résultat attendu :** Un ID de container est affiché

### 2. Vérifier que le container est actif

```bash
docker ps
```

**Résultat attendu :** Le container `mon-nginx` apparaît dans la liste avec le statut "Up"

### 3. Tester dans le navigateur

Ouvrez votre navigateur et accédez à : `http://localhost:8080`

Vous devriez voir la page de bienvenue de Nginx.

### 4. Consulter les logs

```bash
docker logs mon-nginx
```

Pour suivre les logs en temps réel :
```bash
docker logs -f mon-nginx
```

### 5. Exécuter une commande dans le container

```bash
docker exec -it mon-nginx /bin/bash
```

Une fois dans le container, vous pouvez explorer :
```bash
ls -la /usr/share/nginx/html
cat /etc/nginx/nginx.conf
exit
```

### 6. Arrêter le container

```bash
docker stop mon-nginx
```

Vérifier qu'il est arrêté :
```bash
docker ps -a
```

### 7. Redémarrer le container

```bash
docker start mon-nginx
```

### 8. Supprimer le container

```bash
# D'abord arrêter le container
docker stop mon-nginx

# Puis le supprimer
docker rm mon-nginx
```

## Commandes essentielles

| Commande | Description |
|----------|-------------|
| `docker run` | Créer et lancer un container |
| `docker ps` | Lister les containers actifs |
| `docker ps -a` | Lister tous les containers |
| `docker stop` | Arrêter un container |
| `docker start` | Redémarrer un container |
| `docker rm` | Supprimer un container |
| `docker logs` | Afficher les logs |
| `docker exec` | Exécuter une commande dans un container |
| `-p` | Mapping de ports (hôte:container) |

## Exercices supplémentaires

1. Lancer un container Apache avec mapping sur le port 9090
2. Créer plusieurs containers Nginx sur des ports différents (8080, 8081, 8082)
3. Utiliser `docker exec` pour modifier le fichier HTML par défaut de Nginx
4. Nettoyer tous les containers arrêtés avec `docker container prune`

## Nettoyage

Pour supprimer tous les containers arrêtés :
```bash
docker container prune
```

Pour supprimer toutes les images non utilisées :
```bash
docker image prune -a
```

