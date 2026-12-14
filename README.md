# StockRoom: Dockerized Inventory Management System

**Group members:** A.J. Jandrei N. Mercado · Christian Angelo M. Gonzaga · Jhared Miguel S. Paderna

IT 120 Final Project. A Flask web app with a PostgreSQL database, packaged and run with Docker and Docker Compose.

![StockRoom products page](docs/screenshots/app_overview.png)

**Features:** product records (create, view, search, edit, delete), stock-in / stock-out transactions with history, low-stock monitoring, inventory value summary, and a `/health` endpoint that confirms the app can reach the database.

## How it fits together

```mermaid
flowchart LR
    B["Web browser"] -- "localhost:8000" --> W
    subgraph Compose["Docker Compose network"]
        W["web container<br/>Flask + Gunicorn<br/>port 8000"] -- "hostname db:5432" --> D["db container<br/>PostgreSQL 16"]
    end
    D --- V[("pgdata volume<br/>database files")]
    E[".env file<br/>passwords and secret key"] -.-> W
    E -.-> D
```

The browser only talks to the web container. The database has no published port, so only the web container can reach it. Its data lives in the `pgdata` volume, so it survives when containers are removed.

## Design pattern: Repository

The routes never write SQL. They call a `ProductRepository`, and the app decides which storage sits behind it ([app/repositories/product_repository.py](app/repositories/product_repository.py)).

```mermaid
classDiagram
    direction LR
    class Routes["routes.py (controllers)"]
    class ProductRepository {
        <<abstract>>
        list_all(search)
        get(product_id)
        add(data)
        update(product_id, data)
        delete(product_id)
        adjust_stock(product_id, change, note)
        list_transactions(limit)
    }
    class PostgresProductRepository {
        used by the running app
    }
    class InMemoryProductRepository {
        used by the tests
    }
    Routes --> ProductRepository : calls
    ProductRepository <|-- PostgresProductRepository
    ProductRepository <|-- InMemoryProductRepository
```

Because both versions follow the same interface, the same routes run against PostgreSQL in Docker and against plain Python lists in the tests.

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (includes Docker Engine and Docker Compose v2)
- Git

## Run it

```bash
git clone https://github.com/ajjandreimercado/IT120-FINAL-PROJECT.git
cd IT120-FINAL-PROJECT
cp .env.example .env        # Windows PowerShell: Copy-Item .env.example .env
# open .env and set DB_PASSWORD and SECRET_KEY to your own values
docker compose up --build -d
```

Open **http://localhost:8000**. The database starts with sample products from `db/init.sql`.

Check it is working:

```bash
docker compose ps                      # both services Up, db (healthy)
curl http://localhost:8000/health      # {"database":"connected","status":"ok",...}
docker compose exec web python -m unittest discover -s tests -v
```

Stop it:

```bash
docker compose down        # removes containers, KEEPS the data volume
docker compose down -v     # also deletes the database volume (fresh start)
```

## Project structure

```
app/
  __init__.py              app setup, reads config from environment variables
  routes.py                controllers (HTTP only, no SQL)
  db.py                    PostgreSQL connection per request
  repositories/
    product_repository.py  Repository Pattern: interface + PostgreSQL + in-memory versions
  templates/, static/      HTML views and CSS
db/init.sql                schema + sample data (runs on first DB start)
tests/test_app.py          tests using the in-memory repository
Dockerfile                 builds the web app image
compose.yaml               web + db services, port mapping, volume, env vars
.env.example               template for secrets (.env is git-ignored)
docs/                      PDF documentation, screenshots, command logs, demo script
```

## Docker setup at a glance

| Item | Value |
|---|---|
| Services | `web` (Flask + Gunicorn, image `inventory-app:latest`), `db` (`postgres:16-alpine`) |
| Port mapping | host `8000` → container `8000` (change with `APP_PORT` in `.env`) |
| Volume | named volume `pgdata` → `/var/lib/postgresql/data` (data persists) |
| Bind mount | `./db/init.sql` → `/docker-entrypoint-initdb.d/init.sql` (read-only) |
| Env vars | `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `SECRET_KEY`, `APP_PORT` from `.env` |
| Network | default Compose network; web reaches db at hostname `db`; db port is not published |

## Useful Docker commands

```bash
docker build -t inventory-app .          # build the image only
docker images                            # list images
docker ps / docker ps -a                 # running / all containers
docker logs inventory_web                # app logs
docker inspect inventory_web             # container details
docker stop inventory_web                # stop
docker start inventory_web               # start again
docker compose logs                      # logs from all services
docker volume ls                         # list volumes
docker exec -it inventory_db psql -U inventory -d inventory   # open the database shell
```

## Running without Docker (optional, for development)

Needs Python 3.10+ and a reachable PostgreSQL. Run `db/init.sql` against the database first, then:

```bash
pip install -r requirements.txt
# set DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, SECRET_KEY in your shell
flask --app wsgi run
```

## Documentation

- [docs/IT120_Final_Project_Documentation.pdf](docs/IT120_Final_Project_Documentation.pdf): full documentation
- [docs/screenshots/](docs/screenshots/): evidence screenshots
- [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md): step-by-step script for the demonstration video
