# README -- Tafsut Guard : Broker MQTT

## 1. Présentation

Ce projet utilise **Mosquitto**, un broker MQTT exécuté avec Docker.

Son rôle est de recevoir les messages des capteurs Edge, de gérer les communications MQTT et de contrôler les accès des différents utilisateurs grâce aux comptes et aux ACL.

-   Broker : Mosquitto
-   Conteneur Docker : `tafutguard-mosquitto`
-   Port MQTT : `1883`
-   Port WebSocket : `9001`

## 2. Comptes, mots de passe et droits ACL

L'accès anonyme est désactivé (`allow_anonymous false`). Chaque mot de passe est identique au nom d'utilisateur :

| Utilisateur | Mot de passe | Rôle / Droits ACL |
| :--- | :--- | :--- |
| `admin_racha` | `admin_racha` | Administrateur — lecture et écriture complètes (`#`) |
| `edge_esp32` | `edge_esp32` | Envoi des données — écriture sur `edge/capteurs` et `edge/heartbeat` |
| `fog_ia`      | `fog_ia`         | Couche Fog / IA — lecture sur `edge/#` et écriture sur `fog/#` |
| `nodered_dash` | `nodered_dash` | Dashboard Node-RED — lecture globale sur `m2i2a/tafsut_guard/#` |
| `cloud_api` | `cloud_api`  | API / Cloud — lecture globale sur `m2i2a/tafsut_guard/#` |

## 3. Topics MQTT utilisés

| Topic | Description |
| :--- | :--- |
| `m2i2a/tafsut_guard/edge/capteurs` | Données des capteurs |
| `m2i2a/tafsut_guard/edge/heartbeat` | État des stations Edge (toutes les 15s) |
| `m2i2a/tafsut_guard/fog/#` | Résultats et messages Fog |

## 4. Commandes Docker

Ouvrir PowerShell dans le dossier du projet :

```powershell
cd "C:\Users\I TECH GLOBAL\Documents\projet_SEL\tafut_guard_mosquitto"
```

Démarrer le broker :

```powershell
docker compose up -d
```

Vérifier son état :

```powershell
docker compose ps
```

Afficher les logs :

```powershell
docker compose logs -f
```

Arrêter le broker :

```powershell
docker compose down
```

## 5. Recevoir les messages MQTT

Pour afficher tous les messages reçus par le broker :

```powershell
docker exec -it tafutguard-mosquitto mosquitto_sub -u "admin_racha" -P "admin_racha" -t "m2i2a/tafsut_guard/#" -v
```

## 6. Envoyer un message de test

Pour envoyer un message sur le topic des capteurs :

```powershell
docker exec tafutguard-mosquitto mosquitto_pub -u "edge_esp32" -P "edge_esp32" -t "m2i2a/tafsut_guard/edge/capteurs" -m '{"station":"edge_01","temp":30,"hum":40,"gaz":1200,"flamme":0,"alerte":0}'
```

## 7. Lancer le Bridge EMQX vers Mosquitto local

Dans un autre terminal PowerShell, depuis le dossier du projet :

```powershell
python .\bridge_emqx_to_local.py
```

Ce programme récupère les messages publiés sur le broker public EMQX (`edge/capteurs` et `edge/heartbeat`) et les retransmet vers notre broker Mosquitto local (`localhost:1883`).

## 8. Comment chaque membre de l'équipe doit utiliser le broker

Utiliser `localhost` (ou l'adresse IP locale de la machine qui héberge Docker si connexion depuis un autre PC sur le même réseau) et le port `1883` :

-   **Fog / IA (`fog_ia` / `fog_ia`)** : s'abonner à `m2i2a/tafsut_guard/edge/#` et publier les résultats sur `m2i2a/tafsut_guard/fog/...` :
    ```powershell
    docker exec -it tafutguard-mosquitto mosquitto_sub -u "fog_ia" -P "fog_ia" -t "m2i2a/tafsut_guard/edge/#" -v
    docker exec tafutguard-mosquitto mosquitto_pub -u "fog_ia" -P "fog_ia" -t "m2i2a/tafsut_guard/fog/resultats" -m '{"station":"edge_01","etat":"ok"}'
    ```
-   **Dashboard Node-RED (`nodered_dash` / `nodered_dash`)** : configurer le nœud MQTT in avec `nodered_dash` / `nodered_dash` sur `m2i2a/tafsut_guard/#` (ou tester en ligne de commande) :
    ```powershell
    docker exec tafutguard-mosquitto mosquitto_sub -u "nodered_dash" -P "nodered_dash" -t "m2i2a/tafsut_guard/#" -C 1 -v
    ```
-   **API / Cloud (`cloud_api` / `cloud_api`)** : lire les messages sur `m2i2a/tafsut_guard/#` pour le stockage / l'API :
    ```powershell
    docker exec tafutguard-mosquitto mosquitto_sub -u "cloud_api" -P "cloud_api" -t "m2i2a/tafsut_guard/#" -C 1 -v
    ```

## 9. Fichiers du projet

-   `docker-compose.yml` : configuration Docker.
-   `mosquitto/config/mosquitto.conf` : configuration du broker.
-   `mosquitto/config/passwd` : comptes et mots de passe.
-   `mosquitto/config/acl.conf` : permissions des utilisateurs.
-   `bridge_emqx_to_local.py` : transfert des messages EMQX vers Mosquitto local.
-   `README.md` : documentation et guide d'utilisation.