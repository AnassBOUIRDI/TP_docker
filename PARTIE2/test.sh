#!/bin/bash

# Script de test pour la PARTIE2
# Ce script construit l'image Docker et lance le container

set -e

echo "🚀 Test de la PARTIE2 - Application Flask Dockerisée"
echo "=================================================="
echo ""

# Vérifier que Docker est installé
if ! command -v docker &> /dev/null; then
    echo "❌ Docker n'est pas installé"
    exit 1
fi

echo "✅ Docker est installé"
echo ""

# Nettoyer les anciens containers et images si ils existent
echo "🧹 Nettoyage des anciens containers..."
docker stop flask-app 2>/dev/null || true
docker rm flask-app 2>/dev/null || true
docker rmi mon-app-flask:latest 2>/dev/null || true

echo ""

# Construire l'image
echo "🔨 Construction de l'image Docker..."
docker build -t mon-app-flask:latest .

if [ $? -eq 0 ]; then
    echo "✅ Image construite avec succès"
else
    echo "❌ Erreur lors de la construction de l'image"
    exit 1
fi

echo ""

# Vérifier l'image
echo "📦 Vérification de l'image..."
docker images mon-app-flask

echo ""

# Lancer le container
echo "🚀 Lancement du container..."
docker run -d --name flask-app -p 8080:5000 mon-app-flask:latest

if [ $? -eq 0 ]; then
    echo "✅ Container lancé avec succès"
else
    echo "❌ Erreur lors du lancement du container"
    exit 1
fi

echo ""

# Attendre que l'application démarre
echo "⏳ Attente du démarrage de l'application (3 secondes)..."
sleep 3

echo ""

# Vérifier le statut
echo "📊 Statut du container:"
docker ps | grep flask-app

echo ""

# Vérifier les logs
echo "📝 Dernières lignes des logs:"
docker logs flask-app | tail -5

echo ""

# Tester l'application
echo "🧪 Test de l'application..."
echo ""

if command -v curl &> /dev/null; then
    echo "Test avec curl:"
    curl -s http://localhost:8080
    echo ""
    echo ""
    
    if curl -s http://localhost:8080 | grep -q "Hello Docker"; then
        echo "✅ Application fonctionne correctement !"
        echo "   Réponse reçue: $(curl -s http://localhost:8080)"
    else
        echo "⚠️  L'application répond mais le contenu est inattendu"
    fi
else
    echo "⚠️  curl n'est pas installé, test manuel requis"
    echo "   Ouvrez http://localhost:8080 dans votre navigateur"
fi

echo ""
echo "=================================================="
echo "✅ Test terminé !"
echo ""
echo "Pour arrêter le container:"
echo "  docker stop flask-app"
echo ""
echo "Pour supprimer le container:"
echo "  docker rm flask-app"
echo ""
echo "Pour voir les logs en temps réel:"
echo "  docker logs -f flask-app"
echo ""

