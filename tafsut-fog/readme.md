# Tafsut Fog 🌫️📡

Ce projet implémente une architecture **Edge-to-Fog** utilisant un microcontrôleur **ESP32** (simulé sous Wokwi) communiquant via le protocole **MQTT** avec un service Fog développé en Python.

## 📋 Prérequis

* **Python 3.8+** installé sur votre machine (Windows PowerShell recommandé).
* **Git** installé pour le clonage et la gestion de version.
* Un accès à **Wokwi** (extension VS Code ou navigateur web) pour la simulation de l'ESP32.
* Un broker MQTT fonctionnel (local ou en ligne, configuré dans votre code).

## 🚀 Installation et Configuration (Partie Fog)

Suivez ces étapes dans votre terminal **PowerShell** pour préparer l'environnement Python du nœud Fog :

### 1. Cloner le dépôt et accéder au répertoire

```powershell
git clone https://github.com/soso518/tafsut-fog.git
cd tafsut-fog
```

*(Si vous avez déjà le dossier en local, entrez simplement dedans avec `cd tafsut-fog`.)*

### 2. Créer et activer l'environnement virtuel

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> **Note :** Si vous rencontrez une erreur d'exécution de script sous Windows, exécutez d'abord :
> `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### 3. Installer les dépendances

Mettez à jour `pip` et installez la bibliothèque client MQTT (`paho-mqtt`) :

```powershell
python -m pip install --upgrade pip
pip install paho-mqtt
```

## ▶️ Exécution du Système

Pour faire fonctionner l'ensemble de l'architecture, ouvrez plusieurs terminaux (avec l'environnement `.venv` activé dans chacun).

### Étape 1 : Démarrer le service Fog

Dans un premier terminal, lancez le service principal qui va traiter les données :

```powershell
python -m fog.service
```

### Étape 2 : Lancer le subscriber de test (Optionnel / Débogage)

Dans un second terminal, lancez le script d'écoute pour vérifier la bonne réception des messages MQTT :

```powershell
python test_subscriber.py
```

### Étape 3 : Démarrer la simulation Edge (Wokwi — ESP32)

1. Ouvrez le projet Wokwi contenant le code de l'**ESP32**.
2. Cliquez sur le bouton vert **Start the Simulation** (Démarrer la simulation).
3. L'ESP32 se connecte au réseau Wi-Fi simulé et publie ses données vers le service Fog.

## 🏗️ Architecture rapide

```text
[ Edge : ESP32 (Wokwi) ]  --- (MQTT) --->  [ Fog : Python Service ]  --->  [ Subscriber / Monitoring ]
```

## 📦 Publication sur GitHub (Contribution / Déploiement)

Pour initialiser le dépôt et envoyer vos modifications sur GitHub sans inclure l'environnement virtuel `.venv` :

1. Créez un fichier `.gitignore` contenant :
   ```text
   .venv/
   __pycache__/
   *.pyc
   .env
   ```

2. Exécutez les commandes Git dans PowerShell :
   ```powershell
   git init
   git add .
   git commit -m "Initial commit: Tafsut Fog service, MQTT subscriber & Wokwi ESP32"
   git branch -M main
   git remote add origin https://github.com/soso518/tafsut-fog.git
   git push -u origin main
   ```