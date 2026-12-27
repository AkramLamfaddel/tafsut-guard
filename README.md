# 🌲 Tafsut Guard — Intelligent Forest Monitoring System

**Architecture Edge–Fog–Cloud | AIoT | MQTT | Machine Learning | Docker | FastAPI | Node-RED**

## 1. Présentation du projet

**Tafsut Guard** est un système intelligent de surveillance forestière basé sur une architecture distribuée **Edge–Fog–Cloud (AIoT)**.

Le système collecte les données environnementales à partir de capteurs connectés à un ESP32. L'intelligence artificielle est intégrée à deux niveaux :

- **Edge :** première classification locale à l'aide d'un modèle de Machine Learning basé sur un Arbre de décision.
- **Fog :** traitement complémentaire et inférence avec un modèle d'Arbre de décision exécuté dans un service Python.

Les résultats sont ensuite transmis via MQTT vers le Cloud, où une API FastAPI assure leur validation et leur stockage dans une base SQLite. Un dashboard Node-RED permet de superviser les données.

### Objectifs

- Collecter les données environnementales en temps réel.
- Surveiller la température, l'humidité, le gaz et la présence de flammes.
- Détecter les situations à risque grâce à l'intelligence artificielle.
- Traiter les données au niveau Fog.
- Transmettre les résultats au Cloud.
- Stocker les mesures dans une base SQLite.
- Visualiser les données avec un dashboard Node-RED.
- Assurer une communication MQTT sécurisée entre les composants.

## 2. Architecture globale

```text
                 EDGE LAYER
              ESP32 (Wokwi)
       Temperature | Humidity | MQ-2 | Flame
                      |
              Data Acquisition
                      |
          Decision Tree - Edge AI
          Local Classification
          Initial Alert Detection
                      |
                     MQTT
                      |
             EMQX PUBLIC BROKER
                      |
                 MQTT Bridge
                      |
                  MOSQUITTO
                (Docker Broker)
                      |
                  FOG LAYER
                Python Service
                      |
               JSON Validation
                      |
           Decision Tree - Fog AI
              ML Inference
                      |
              Data Processing
              Buffer Management
                      |
                     MQTT
                      |
              FOG RESULTS TOPIC
                      |
              +-------+-------+
              |               |
         CLOUD LAYER      MONITORING
         MQTT Client       Node-RED
              |             Dashboard
              v
            FastAPI
           REST API
              |
          SQLite Database
```

## 3. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| ESP32 / Wokwi | Acquisition des données |
| MQTT | Communication entre les composants |
| EMQX | Broker MQTT public |
| Mosquitto | Broker MQTT local |
| Python | Traitement des données |
| Scikit-learn | Modèle de Machine Learning |
| FastAPI | API Cloud |
| Pydantic | Validation des données |
| SQLite | Stockage des mesures |
| Docker | Conteneurisation |
| Node-RED | Supervision et visualisation |
| Git / GitHub | Gestion du code source |

## 4. Structure du projet

```text
tafsut-guard/
│
├── tafsut-fog/
│   ├── fog/
│   │   ├── __init__.py
│   │   ├── buffer.py
│   │   ├── config.py
│   │   ├── inference.py
│   │   ├── processor.py
│   │   └── service.py
│   ├── models/
│   │   └── decision_tree.pkl
│   ├── data/
│   ├── requirements.txt
│   └── README.md
│
├── tafsut-guard-cloud/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── main.py
│   │   ├── mqtt_client.py
│   │   ├── schemas.py
│   │   └── storage.py
│   ├── requirements.txt
│   └── README.md
│
├── tafut_guard_mosquitto/
│   ├── mosquitto/
│   │   ├── config/
│   │   │   ├── acl.conf
│   │   │   ├── mosquitto.conf
│   │   │   └── passwd
│   │   ├── data/
│   │   └── log/
│   ├── bridge_emqx_to_local.py
│   ├── docker-compose.yml
│   └── README.md
│
├── tafsut-nodered/
│   └── flows.json
│
├── .gitignore
└── README.md
```

**Remarque :** les dossiers `data/`, les bases de données locales, les fichiers de mots de passe et les environnements virtuels ne doivent pas être publiés avec les sources du projet.

## GITHUB. Gestion du projet avec Git et GitHub

Le code source de **Tafsut Guard** est hébergé sur GitHub afin de faciliter la gestion des versions, le partage du projet et la collaboration entre les membres de l'équipe.

### Dépôt GitHub

- **Plateforme :** GitHub
- **Nom du dépôt :** `tafsut-guard`
- **Branche principale :** `main`
- **Lien du dépôt :** https://github.com/AkramLamfaddel/tafsut-guard

### Cloner le projet

Pour récupérer le projet sur une autre machine, exécuter :

```powershell
git clone https://github.com/AkramLamfaddel/tafsut-guard.git
```

Accéder au dossier :

```powershell
cd tafsut-guard
```

### Télécharger les dernières modifications

Pour récupérer les dernières modifications publiées sur GitHub :

```powershell
git pull origin main
```

### Publier des modifications

Après avoir modifié les fichiers du projet, utiliser les commandes suivantes :

```powershell
git add .
git commit -m "Description des modifications"
git push origin main
```

### Organisation du dépôt

Le dépôt contient les principaux composants du système :

- `tafsut-fog/` : traitement Fog et inférence du modèle de Machine Learning.
- `tafsut-guard-cloud/` : API FastAPI et communication MQTT Cloud.
- `tafut_guard_mosquitto/` : configuration du broker Mosquitto et bridge EMQX.
- `tafsut-nodered/` : flow du dashboard de supervision.
- `README.md` : documentation générale du projet.

### Bonnes pratiques

- Ne jamais publier les mots de passe, tokens ou fichiers `.env`.
- Ne pas ajouter les environnements virtuels `.venv/`.
- Décrire clairement chaque modification dans les messages de commit.
- Vérifier les fichiers avant chaque `git push`.
- Maintenir le README à jour avec les évolutions du projet.


## 5. Prérequis

Avant de commencer, installer les outils suivants :

- Python 3.10 ou supérieur.
- Docker Desktop avec Docker Compose.
- Node.js (utile si l'on souhaite également exécuter Node-RED directement sur Windows).
- Git.
- Visual Studio Code.
- Un compte Wokwi pour la simulation ESP32.

Vérifier les installations :

```powershell
python --version
py --version
docker --version
docker compose version
git --version
node --version
npm --version
```

## 6. Installation des bibliothèques

### 6.1. Installation des bibliothèques Fog

Accéder au dossier Fog :

```powershell
cd C:\Users\pc\tafsut-fog
```

Créer un environnement virtuel :

```powershell
py -m venv .venv
```

Activer l'environnement :

```powershell
.\.venv\Scripts\Activate.ps1
```

Mettre pip à jour :

```powershell
python -m pip install --upgrade pip
```

Installer les dépendances :

```powershell
pip install -r requirements.txt
```

Les principales bibliothèques utilisées sont :

- `paho-mqtt` : communication MQTT.
- `numpy` : manipulation des données numériques.
- `scikit-learn` : chargement et exécution du modèle de Machine Learning.
- `joblib` : gestion des modèles sérialisés, si utilisé par le projet.

Si le fichier `requirements.txt` n'existe pas encore, installer les dépendances nécessaires :

```powershell
pip install paho-mqtt numpy scikit-learn joblib
```

### 6.2. Installation des bibliothèques Cloud

Accéder au dossier Cloud :

```powershell
cd C:\Users\pc\tafsut-guard-cloud
```

Créer l'environnement virtuel :

```powershell
py -m venv .venv
```

Activer l'environnement :

```powershell
.\.venv\Scripts\Activate.ps1
```

Mettre pip à jour :

```powershell
python -m pip install --upgrade pip
```

Installer les dépendances :

```powershell
pip install -r requirements.txt
```

Les principales bibliothèques utilisées :

- `fastapi` : création de l'API REST.
- `uvicorn` : serveur ASGI.
- `pydantic` : validation des données.
- `paho-mqtt` : réception des messages MQTT.
- `requests` : communication HTTP.

Si nécessaire, installer directement :

```powershell
pip install fastapi uvicorn pydantic paho-mqtt requests
```

### 6.3. Vérifier les dépendances

Dans chaque environnement virtuel :

```powershell
pip list
```

Pour enregistrer les dépendances installées :

```powershell
pip freeze > requirements.txt
```

**Important :** utiliser de préférence les fichiers `requirements.txt` fournis avec le projet pour garantir la compatibilité entre les versions des bibliothèques.

## 7. Configuration MQTT et Docker

### 7.1. Démarrer Mosquitto

Accéder au dossier Mosquitto :

```powershell
cd C:\Users\pc\tafut_guard_mosquitto
```

Démarrer le broker :

```powershell
docker compose up -d
```

Vérifier son état :

```powershell
docker compose ps
```

Le conteneur `tafutguard-mosquitto` doit être actif.

### 7.2. Configuration réseau Docker

Le réseau utilisé par le projet est :

```text
tafutguard_net
```

Vérifier sa présence :

```powershell
docker network ls
```

Node-RED et Mosquitto doivent appartenir au même réseau Docker pour communiquer avec le nom d'hôte du broker.

### 7.3. Démarrer Node-RED avec Docker

Créer un volume persistant :

```powershell
docker volume create tafsut_nodered_data
```

Créer le conteneur :

```powershell
docker run -d `
  --name tafsutguard-nodered `
  --network tafutguard_net `
  -p 1880:1880 `
  -v tafsut_nodered_data:/data `
  --restart unless-stopped `
  nodered/node-red:latest
```

Installer Dashboard 2.0 :

```powershell
docker exec -it tafsutguard-nodered npm install --prefix /data @flowfuse/node-red-dashboard
```

Redémarrer Node-RED :

```powershell
docker restart tafsutguard-nodered
```

### 7.4. Charger le flow Node-RED

Le fichier du dashboard est conservé dans :

```text
tafsut-nodered/flows.json
```

Pour le charger dans le conteneur :

```powershell
docker cp ".\tafsut-nodered\flows.json" tafsutguard-nodered:/data/flows.json
```

Puis :

```powershell
docker restart tafsutguard-nodered
```

Accès aux interfaces :

- Éditeur : http://localhost:1880
- Dashboard : http://localhost:1880/dashboard/forest

Le volume Docker conserve les données Node-RED entre les redémarrages du conteneur.

## 8. Démarrage du système complet

Le fonctionnement nécessite plusieurs terminaux PowerShell. Chaque service doit rester actif pendant le test.

### Étape 1 — Démarrer Mosquitto

```powershell
cd C:\Users\pc\tafut_guard_mosquitto
docker compose up -d
```

### Étape 2 — Démarrer Node-RED

```powershell
docker start tafsutguard-nodered
```

Vérifier les conteneurs :

```powershell
docker ps
```

### Étape 3 — Démarrer le Bridge EMQX vers Mosquitto

Dans un nouveau terminal :

```powershell
cd C:\Users\pc\tafut_guard_mosquitto
```

Exécuter :

```powershell
py .\bridge_emqx_to_local.py
```

Le bridge récupère les messages publiés sur EMQX et les retransmet vers Mosquitto.

### Étape 4 — Démarrer le service Fog

Dans un nouveau terminal :

```powershell
cd C:\Users\pc\tafsut-fog
```

Activer l'environnement virtuel :

```powershell
.\.venv\Scripts\Activate.ps1
```

Démarrer le service :

```powershell
python -m fog.service
```

Le service Fog s'abonne aux données des capteurs, valide les messages, effectue l'inférence et publie les résultats sur :

```text
m2i2a/tafsut_guard/fog/resultats
```

### Étape 5 — Démarrer l'API Cloud

Dans un nouveau terminal :

```powershell
cd C:\Users\pc\tafsut-guard-cloud
```

Activer l'environnement virtuel :

```powershell
.\.venv\Scripts\Activate.ps1
```

Lancer FastAPI :

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

L'API est accessible à :

http://localhost:8000

Documentation interactive Swagger :

http://localhost:8000/docs

### Étape 6 — Démarrer le client MQTT Cloud

Dans un autre terminal :

```powershell
cd C:\Users\pc\tafsut-guard-cloud
```

Activer l'environnement virtuel :

```powershell
.\.venv\Scripts\Activate.ps1
```

Exécuter :

```powershell
py -m app.mqtt_client
```

Le client MQTT doit se connecter à Mosquitto et s'abonner au topic :

```text
m2i2a/tafsut_guard/fog/resultats
```

### Étape 7 — Démarrer la simulation Edge

1. Ouvrir le projet ESP32 sur Wokwi.
2. Cliquer sur **Start the Simulation**.
3. Vérifier la connexion MQTT de l'ESP32.
4. Observer la publication des mesures des capteurs.

Projet Wokwi :

https://wokwi.com/projects/482215796958326785

## 9. Topics MQTT utilisés

| Topic | Description |
|---|---|
| `m2i2a/tafsut_guard/edge/capteurs` | Données environnementales |
| `m2i2a/tafsut_guard/edge/heartbeat` | État de la station Edge |
| `m2i2a/tafsut_guard/fog/resultats` | Résultats du traitement Fog |

Pour observer les messages MQTT :

```powershell
docker exec -it tafutguard-mosquitto mosquitto_sub -u "admin_racha" -P "<MOT_DE_PASSE>" -t "m2i2a/tafsut_guard/#" -v
```

Remplacer `<MOT_DE_PASSE>` par le mot de passe configuré pour cet utilisateur.

## 10. Configuration du dashboard Node-RED

Dans l'éditeur Node-RED :

1. Ouvrir le nœud `MQTT IN`.
2. Accéder à la configuration du broker.
3. Configurer les paramètres suivants :

| Paramètre | Valeur |
|---|---|
| Host | `tafutguard-mosquitto` |
| Port | `1883` |
| Username | `nodered_dash` |
| Password | Mot de passe configuré dans Mosquitto |
| TLS | Désactivé |

4. Enregistrer la configuration.
5. Cliquer sur `Deploy`.

Le nœud MQTT IN doit écouter :

```text
m2i2a/tafsut_guard/edge/capteurs
```

Lorsque la connexion est opérationnelle, le dashboard permet de visualiser :

- Température.
- Humidité.
- Niveau de gaz détecté par MQ-2.
- État d'alerte de la station.

Accès au dashboard :

http://localhost:1880/dashboard/forest

## 11. Vérification de l'API Cloud

### Test 1 — Vérifier l'état de l'API

Ouvrir :

http://localhost:8000/docs

Exécuter :

```http
GET /
```

Résultat attendu :

```json
{
  "message": "Welcome to Tafsut Guard Cloud API",
  "version": "1.0.0",
  "status": "running"
}
```

### Test 2 — Envoyer une mesure

Endpoint :

```http
POST /api/v1/sensor-data
```

Exemple de données :

```json
{
  "station": "edge_01",
  "temp": 24.7,
  "hum": 46.7,
  "gaz": 3628,
  "flamme": 0,
  "alerte": 2,
  "ts": 1703
}
```

Réponse attendue : `201 Created`.

### Test 3 — Récupérer la dernière mesure

Endpoint :

```http
GET /api/v1/sensor-data/latest
```

Résultat attendu : `200 OK`, avec les informations de la dernière mesure enregistrée dans SQLite.

## 12. Résultats des tests d'intégration

Les tests d'intégration Fog–Cloud ont permis de vérifier :

- La connexion du client MQTT Cloud à Mosquitto.
- La réception des résultats publiés par Fog.
- La transmission des données à FastAPI.
- La validation des données.
- L'enregistrement automatique dans SQLite.
- La récupération de la dernière mesure.

Exemple de message observé :

```text
[MQTT] Connecté à Mosquitto
[MQTT] Abonné au topic : m2i2a/tafsut_guard/fog/resultats

[MQTT] Données reçues :
{'station': 'edge_01', 'temp': 24.7, 'hum': 46.7,
 'gaz': 3628, 'flamme': 0, 'alerte': 2, 'ts': 1703}

[CLOUD] Données enregistrées avec succès
```

Quatre mesures successives ont été reçues et enregistrées avec succès, avec les identifiants SQLite suivants :

| Mesure | Identifiant |
|---|---:|
| 1 | 6 |
| 2 | 7 |
| 3 | 8 |
| 4 | 9 |

La récupération de la dernière mesure a également été validée avec une réponse HTTP `200 OK` et l'identifiant `9`.

## 13. Sécurité MQTT

L'accès anonyme est désactivé dans Mosquitto.

Les comptes configurés sont :

| Utilisateur | Rôle |
|---|---|
| `admin_racha` | Administration |
| `edge_esp32` | Publication Edge |
| `fog_ia` | Lecture Edge et publication Fog |
| `nodered_dash` | Lecture Dashboard |
| `cloud_api` | Lecture Cloud |

Les autorisations sont définies dans le fichier `acl.conf`.

Les mots de passe sont gérés dans le fichier `passwd`.

**Recommandations de sécurité :**

- Ne jamais publier `passwd` sur GitHub.
- Ne pas publier les fichiers `.env` contenant des secrets.
- Ne pas inscrire les mots de passe réels dans le README.
- Utiliser des mots de passe robustes en dehors de la démonstration.
- Limiter les permissions MQTT à chaque rôle.

## 14. Checklist du test final

- [ ] Mosquitto démarre correctement avec Docker.
- [ ] Node-RED démarre correctement avec Docker.
- [ ] Dashboard 2.0 est accessible.
- [ ] Le bridge EMQX vers Mosquitto est opérationnel.
- [ ] L'ESP32 se connecte et publie ses données.
- [ ] Le service Fog reçoit et traite les données.
- [ ] Le modèle de Machine Learning effectue l'inférence.
- [ ] Fog publie les résultats sur son topic MQTT.
- [ ] Le client MQTT Cloud reçoit les résultats.
- [ ] FastAPI valide les données reçues.
- [ ] SQLite enregistre automatiquement les mesures.
- [ ] L'endpoint `/api/v1/sensor-data/latest` retourne la dernière mesure.
- [ ] Node-RED affiche les données des capteurs.

## 15. Conclusion

Tafsut Guard met en œuvre une architecture distribuée intelligente Edge–Fog–Cloud destinée à la surveillance environnementale.

Le système associe l'acquisition des données par ESP32, le traitement intelligent au niveau Fog, la transmission MQTT, le stockage Cloud avec FastAPI et SQLite, ainsi que la supervision en temps réel avec Node-RED.

Les tests d'intégration réalisés ont confirmé le fonctionnement de la chaîne Fog → MQTT → Cloud → SQLite.

L'objectif final est de proposer une solution modulaire, évolutive et sécurisée permettant de surveiller les conditions environnementales et de détecter rapidement les situations à risque.

---

**Projet académique — Tafsut Guard**  
*Intelligent Forest Monitoring System | Edge–Fog–Cloud AIoT*