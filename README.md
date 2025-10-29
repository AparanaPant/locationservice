### Run Project

```shell
docker compose up -d --build
```
==================== Equivalent ===============================
```shell
docker compose build
docker compose up -d
```


### Logs

#### Flask Log

```shell
docker logs ls-flask
```

#### Nginx Log

```shell
docker logs ls-nginx
```
#### App Log
Unlike to Jeevee Backend. Inside Project directory as:
```shell
applog
  2022-07-14.log
  2022-07-15.log
```


### Access MongoDB Shell

```shell
1. docker exec -it ls-mongo bash
2. mongo
```

## Run in Production Mode
```shell
docker compose -f docker-compose-prod.yml up -d --build
```
