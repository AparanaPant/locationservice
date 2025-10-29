# LocationService

**LocationService** is a lightweight **Flask microservice** for managing hierarchical **location data** — provinces, cities, areas, and addresses — stored in **MongoDB**.  
It’s fully **containerized with Docker Compose** and served through **NGINX** for scalability and easy deployment.

---

### Run Project

```shell
docker compose up -d --build
```
==================== Equivalent ===============================
```shell
docker compose build
docker compose up -d
```

---

### Logs

```shell
# Flask Log
docker logs ls-flask

# Nginx Log
docker logs ls-nginx

# App Log (inside project directory)
applog/
  2022-07-14.log
  2022-07-15.log
```

---

###  Access MongoDB Shell

```shell
docker exec -it ls-mongo bash
mongo
```

---

### Run in Production Mode

```shell
docker compose -f docker-compose-prod.yml up -d --build
```

---

### Tech Stack

```shell
Backend Framework : Python (Flask + Flask-RESTful)
Database          : MongoDB
Proxy Server      : NGINX
Containerization  : Docker + Docker Compose
```

### Project Structure

```shell
locationservice/
├─ api/
│  ├─ resources/        # Flask-RESTful resource classes
│  ├─ __init__.py       # Blueprint & route registration
│  └─ ...
├─ applog/              # Local application logs
├─ Dockerfile
├─ docker-compose.yml
├─ docker-compose-prod.yml
└─ requirements.txt
```

---

### Quick Test

```shell
curl http://localhost/smokes
curl http://localhost/provinces
```

---

### Architecture

```shell
Client → NGINX (ls-nginx) → Flask API (ls-flask) → MongoDB (ls-mongo)
```

---

### Summary

```shell
A concise, production-ready Flask microservice for hierarchical location data management,
containerized with Docker Compose, proxied by NGINX, and backed by MongoDB.
Demonstrates clean REST API design, scalable microservice architecture, and modern Python 3.x practices.
```