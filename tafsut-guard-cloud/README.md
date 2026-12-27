# 🌲 Tafsut Guard — Guide du test final

## 1. Présentation du projet

**Tafsut Guard** est un système intelligent de surveillance forestière basé sur une architecture distribuée **Edge–Fog–Cloud (AIoT)**.

Le système permet de collecter les données environnementales à partir de capteurs simulés sur un ESP32, de les transmettre via MQTT, de les traiter au niveau Fog et de les stocker dans une API Cloud.

### Objectifs du test final

- Vérifier la communication entre Edge, Fog et Cloud.
- Tester le transfert des données via MQTT.
- Vérifier la validation et le traitement des messages au niveau Fog.
- Vérifier la réception automatique des résultats par le Cloud.
- Confirmer l'enregistrement des mesures dans SQLite.
- Vérifier l'affichage des données sur le dashboard Node-RED.

## 2. Architecture globale

```text
                 EDGE LAYER
          ESP32 (Wokwi Simulation)
          Sensors: Temperature, Humidity,
                   Gas, Flame
                       |
                       | MQTT
                       v
              EMQX PUBLIC BROKER
                       |
                       | Bridge
                       v
                 MOSQUITTO
              (Local Docker Broker)
                       |
                       v
                  FOG LAYER
               Python Fog Service
          - MQTT Subscription
          - JSON Validation
          - Data Processing
          - MQTT Publication
                       |
              MQTT: fog/resultats
                       |
             +---------+---------+
             |                   |
             v                   v
          CLOUD LAYER        MONITORING
          MQTT Client         Node-RED
             |                Dashboard
             v
          FastAPI
          REST API
             |
             v
          SQLite Database
```

## 3. Prérequis

Avant de commencer, vérifier que les outils suivants sont installés :

- Python 3.8 ou supérieur.
- Docker Desktop.
- Git.
- Visual Studio Code.
- Accès à Wokwi.
- Bibliothèques Python : `paho-mqtt`, `fastapi`, `uvicorn`, `pydantic`, `requests`.

## 4. Démarrage du système

Le test nécessite plusieurs terminaux PowerShell. Chaque service doit rester actif pendant la démonstration.

### Étape 1 — Démarrer le broker Mosquitto

Accéder au dossier du projet Mosquitto :

```powershell
cd C:\Users\pc\tafut_guard_mosquitto
```

Démarrer les conteneurs :

```powershell
docker compose up -d
```

Vérifier leur état :

```powershell
docker compose ps
```

Le conteneur `tafutguard-mosquitto` doit être actif.

### Étape 2 — Démarrer le Bridge EMQX vers Mosquitto

Dans un nouveau terminal :

```powershell
cd C:\Users\pc\tafut_guard_mosquitto
```

Lancer le bridge :

```powershell
py .\bridge_emqx_to_local.py
```

Ce service récupère les messages publiés par l'ESP32 sur le broker public EMQX et les retransmet au broker Mosquitto local.

### Étape 3 — Démarrer le service Fog

Dans un nouveau terminal, accéder au dossier du projet Fog :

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

Le service Fog s'abonne au topic des capteurs et publie les résultats validés sur :

```text
m2i2a/tafsut_guard/fog/resultats
```

### Étape 4 — Démarrer l'API Cloud

Dans un nouveau terminal :

```powershell
cd C:\Users\pc\tafsut-guard-cloud
```

Activer l'environnement virtuel :

```powershell
.\.venv\Scripts\Activate.ps1
```

Démarrer FastAPI :

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

L'API est accessible à l'adresse :

```text
http://localhost:8000
```

Documentation interactive Swagger :

```text
http://localhost:8000/docs
```

### Étape 5 — Démarrer le client MQTT Cloud

Dans un autre terminal, depuis le dossier `tafsut-guard-cloud` :

```powershell
.\.venv\Scripts\Activate.ps1
```

Exécuter :

```powershell
py -m app.mqtt_client
```

Le client doit afficher :

```text
[CLOUD] Démarrage du client MQTT...
[MQTT] Connecté à Mosquitto
[MQTT] Abonné au topic : m2i2a/tafsut_guard/fog/resultats
```

Il écoute les résultats du Fog et les transmet automatiquement à l'API FastAPI.

### Étape 6 — Démarrer la simulation Edge

1. Ouvrir le projet ESP32 sur Wokwi.
2. Cliquer sur **Start the Simulation**.
3. Vérifier la connexion MQTT de l'ESP32.
4. Observer la publication des mesures des capteurs.

Projet Wokwi :

https://wokwi.com/projects/482215796958326785

## 5. Vérification des communications MQTT

Les topics utilisés dans le projet sont :

| Topic MQTT | Description |
|---|---|
| `m2i2a/tafsut_guard/edge/capteurs` | Données des capteurs ESP32 |
| `m2i2a/tafsut_guard/edge/heartbeat` | État de la station Edge |
| `m2i2a/tafsut_guard/fog/resultats` | Résultats publiés par Fog |

Pour observer les messages MQTT depuis Mosquitto :

```powershell
docker exec -it tafutguard-mosquitto mosquitto_sub -u "admin_racha" -P "admin_racha" -t "m2i2a/tafsut_guard/#" -v
```

Cette commande permet de visualiser les messages échangés sur les différents topics.

## 6. Vérification de l'API Cloud

Ouvrir Swagger :

http://localhost:8000/docs

### Test 1 — Vérifier l'état de l'API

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

### Test 2 — Vérifier la réception et le stockage des données

L'endpoint utilisé est :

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

Exécuter :

```http
GET /api/v1/sensor-data/latest
```

Résultat attendu : `200 OK`, avec les informations de la dernière mesure enregistrée dans SQLite.

## 7. Résultats du test d'intégration Fog–Cloud

Lors des tests réalisés, le client MQTT Cloud a reçu les messages publiés par le service Fog.

Exemple de résultat observé :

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

Ces résultats confirment le fonctionnement de la chaîne de communication **Fog → MQTT → Cloud → SQLite**.

## 8. Dashboard Node-RED

### Configuration de la connexion MQTT dans Node-RED

Avant de consulter le Dashboard, vérifier que Node-RED est correctement connecté au broker Mosquitto.

Dans l'éditeur Node-RED :

1. Ouvrir le nœud `MQTT IN`.
2. Accéder à la configuration du broker MQTT en cliquant sur l'icône de modification du serveur.
3. Configurer les paramètres suivants :

| Paramètre | Valeur |
|---|---|
| Host | `tafutguard-mosquitto` |
| Port | `1883` |
| Username | `nodered_dash` |
| Password | `nodered_dash` |
| TLS | Désactivé |

4. Enregistrer la configuration avec `Update`.
5. Cliquer sur `Deploy`.

Le nœud MQTT IN doit être abonné au topic :

`m2i2a/tafsut_guard/edge/capteurs`

La connexion est considérée comme opérationnelle lorsque Mosquitto accepte le client Node-RED et que les messages des capteurs sont reçus.

**Important :** Node-RED et Mosquitto doivent être connectés au même réseau Docker `tafutguard_net`.


L'interface Node-RED permet de visualiser les données environnementales et les alertes.

Accéder à l'éditeur :

```text
http://localhost:1880
```

Accéder au dashboard :

```text
http://localhost:1880/dashboard/forest
```

Le dashboard permet notamment de suivre :

- La température.
- L'humidité.
- Le niveau du gaz détecté par le capteur MQ-2.
- L'état d'alerte de la station.

## 9. Comptes MQTT et sécurité

L'accès anonyme est désactivé sur Mosquitto.

Les comptes configurés sont :

| Utilisateur | Rôle |
|---|---|
| `admin_racha` | Administration |
| `edge_esp32` | Publication Edge |
| `fog_ia` | Lecture Edge et publication Fog |
| `nodered_dash` | Lecture Dashboard |
| `cloud_api` | Lecture Cloud |

Les mots de passe de démonstration sont identiques aux noms des utilisateurs dans la configuration actuelle.

**Remarque :** ces identifiants sont réservés à l'environnement de démonstration. Il faut les remplacer par des secrets robustes avant tout déploiement réel et ne jamais publier le fichier `passwd` sur GitHub.

## 10. Checklist du test final

- [ ] Mosquitto démarre correctement avec Docker.
- [ ] Le Bridge EMQX vers Mosquitto est opérationnel.
- [ ] L'ESP32 se connecte et publie ses données.
- [ ] Le service Fog reçoit et traite les données.
- [ ] Fog publie les résultats sur son topic MQTT.
- [ ] Le client MQTT Cloud reçoit les résultats.
- [ ] FastAPI valide les données reçues.
- [ ] SQLite enregistre automatiquement les mesures.
- [ ] `GET /api/v1/sensor-data/latest` retourne la dernière mesure.
- [ ] Le dashboard Node-RED affiche les données.

## 11. Conclusion

Le test d'intégration de Tafsut Guard permet de vérifier la communication entre les différentes couches de l'architecture Edge–Fog–Cloud.

Les tests réalisés ont déjà confirmé la transmission des données depuis Fog vers Cloud, leur validation par FastAPI et leur enregistrement dans SQLite.

L'objectif final est de démontrer une chaîne complète de surveillance environnementale distribuée, depuis l'acquisition des données jusqu'à leur stockage et leur visualisation.
