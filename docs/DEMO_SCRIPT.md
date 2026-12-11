# Demonstration Video Script (about 10–15 minutes)

Follows Section VI of the project brief, items 1–17. Split the parts among group members so everyone speaks.
Before recording: run `docker compose down -v` and `docker rmi inventory-app` so the build is shown from scratch.

## Part A: System and Design Pattern

| # | Show | Say |
|---|---|---|
| 1 | Browser at http://localhost:8000 (do this after step 11 if recording in order) | "StockRoom is an inventory management system. It keeps product records, tracks stock in and out, flags low stock and shows inventory value." |
| 2 | Slide or the PDF's design pattern section | "We used the **Repository Pattern**." |
| 3 | Same | "It separates data access from business logic. The controllers don't know SQL or which database we use, so the code is easier to change and test." |
| 4 | Class diagram in the PDF | Walk through: Routes → `ProductRepository` (interface) ← `PostgresProductRepository` / `InMemoryProductRepository`. |
| 5 | `app/repositories/product_repository.py`, `app/routes.py`, `app/__init__.py` | Point at the abstract class, the two implementations, `repo().add(...)` in routes (no SQL there), and `app.repo = repository or PostgresProductRepository(...)`. |
| 6 | Browser: add a product, stock out, try to stock out too many (error), edit, delete. Then run the tests: `docker compose exec web python -m unittest discover -s tests -v` | "The same routes run against PostgreSQL in the app and against the in-memory repository in the tests, with no database." |
| 7 | — | "All SQL is in one file, the routes stay small, and we can swap storage or test without a database." |

## Part B: Docker

| # | Command / show | Say |
|---|---|---|
| 8 | — | "Containerization packages the app with its runtime and dependencies. Containers share the host kernel, so they are lighter than virtual machines. Docker makes it run the same on every machine." |
| 9 | Open `Dockerfile` | Explain each numbered step: base image, env, WORKDIR, install deps (cached layer), copy code, non-root user, EXPOSE, CMD gunicorn. |
| 10 | `docker --version` · `docker compose version` · `docker build -t inventory-app .` · `docker images` | "The image was built from the Dockerfile." |
| 11 | Open `compose.yaml`, then `docker compose up --build -d` | Explain the two services, `depends_on` + healthcheck, env vars from `.env`, and that `.env` is not in Git. |
| 12 | `docker ps` · `docker compose ps` | "Both containers are running; db is healthy." |
| 13 | `docker port inventory_web`, then browser at localhost:8000 | "Host port 8000 maps to container port 8000. The database has no published port, so only the web container can reach it." |
| 14 | `docker volume ls` · `docker volume inspect it120finalproject_pgdata` · add a product · `docker compose down` · `docker compose up -d` · refresh the browser | "The product is still there because PostgreSQL stores its data in the named volume, which outlives the containers." |
| 15 | `docker stop inventory_web` (browser fails) · `docker ps -a` · `docker start inventory_web` · `docker logs inventory_web` · `docker inspect inventory_web` · `docker run -d --name tmp -p 8001:8000 inventory-app` · `docker stop tmp` · `docker rm tmp` | Name each lifecycle step: create/run, stop, start, inspect, logs, remove. |
| 16 | `curl http://localhost:8000/health` · `docker exec -it inventory_db psql -U inventory -d inventory -c "SELECT sku,name,quantity FROM products;"` | "The web container reaches the db container by the hostname `db` over the Compose network; the row we added in the browser is in PostgreSQL." |
| 17 | — | Advantages: same environment everywhere, one-command setup, isolation, easy to scale and use in CI/CD. Limitations: learning curve, Docker Desktop uses RAM, data needs volumes and backups, containers share the host kernel, so isolation is weaker than a VM. |

Upload to YouTube as **Unlisted** or **Public** and submit the link.
