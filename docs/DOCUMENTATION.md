<div class="cover">
<p class="school">Caraga State University · College of Computing and Information Sciences</p>
<p>IT 120 – Integrative Programming and Technologies 2<br>Final Project · 1st Semester, 2026–2027</p>
<h1>StockRoom</h1>
<p class="sub">Containerization and Deployment of a Web-Based Inventory Management System Using Docker</p>
<table class="members">
<tr><th>Group Members</th></tr>
<tr><td>A.J. Jandrei N. Mercado</td></tr>
<tr><td>Christian Angelo M. Gonzaga</td></tr>
<tr><td>Jhared Miguel S. Paderna</td></tr>
</table>
<p>GitHub repository: https://github.com/ajjandreimercado/IT120-FINAL-PROJECT<br>Demonstration video: [YouTube link]<br>Submitted: December 2026</p>
</div>

# 1. System Overview

**StockRoom** is a web-based Inventory Management System (Project Option 2: a new system). Small stores and offices use it to keep product records and watch stock levels.

| Feature | What it does |
|---|---|
| Product records | Create, view, search (name, SKU, category), edit and delete products |
| Stock transactions | Record stock-in and stock-out with a note; the system refuses stock-out beyond what is on hand |
| Transaction history | List of all stock movements, newest first |
| Stock monitoring | Products at or below their reorder level are flagged **Low** and counted on the dashboard |
| Summary | Total products, units in stock, low-stock count, total inventory value (₱) |
| Health check | `/health` confirms the web container can reach the database container |

Input is validated (required fields, numbers, no negatives, unique SKU), and the database enforces the same rules with constraints.

# 2. Technologies Used

| Layer | Technology |
|---|---|
| Language / framework | Python 3.12, Flask 3.1 |
| Web server (in container) | Gunicorn 23 (WSGI, 2 workers) |
| Database | PostgreSQL 16 (Alpine image), driver psycopg2 |
| Front end | Jinja2 templates, HTML5, CSS |
| Containerization | Docker Engine 29, Docker Compose v5 (Compose Specification `compose.yaml`) |
| Testing | Python `unittest` with Flask test client |
| Version control | Git, GitHub |

# 3. Containerization and Docker Concepts

**Containerization** packages an application together with its runtime, libraries and configuration into one isolated unit, a *container*. A container runs the same way on a laptop, a classmate's PC or a server.

**Containers vs. virtual machines.** A VM runs a full guest operating system on top of a hypervisor, so each VM needs gigabytes of disk and takes a while to boot. Containers share the host's kernel and isolate only the processes, file system and network. Our web image is about 200 MB and starts in about a second. The trade-off is weaker isolation, since every container shares the host kernel.

<svg viewBox="0 0 640 210" class="diagram" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, sans-serif" font-size="12">
<text x="150" y="16" text-anchor="middle" font-weight="bold">Virtual Machines</text>
<text x="490" y="16" text-anchor="middle" font-weight="bold">Containers</text>
<g fill="#e0f2f1" stroke="#0f766e"><rect x="20" y="28" width="80" height="30"/><rect x="110" y="28" width="80" height="30"/><rect x="200" y="28" width="80" height="30"/>
<rect x="20" y="62" width="80" height="30" fill="#fff7ed" stroke="#b45309"/><rect x="110" y="62" width="80" height="30" fill="#fff7ed" stroke="#b45309"/><rect x="200" y="62" width="80" height="30" fill="#fff7ed" stroke="#b45309"/>
<rect x="360" y="28" width="80" height="64"/><rect x="450" y="28" width="80" height="64"/><rect x="540" y="28" width="80" height="64"/></g>
<g text-anchor="middle"><text x="60" y="47">App + libs</text><text x="150" y="47">App + libs</text><text x="240" y="47">App + libs</text>
<text x="60" y="81">Guest OS</text><text x="150" y="81">Guest OS</text><text x="240" y="81">Guest OS</text>
<text x="400" y="64">App + libs</text><text x="490" y="64">App + libs</text><text x="580" y="64">App + libs</text></g>
<g fill="#f2f4f7" stroke="#667085"><rect x="20" y="100" width="260" height="30"/><rect x="20" y="134" width="260" height="30"/><rect x="20" y="168" width="260" height="30"/>
<rect x="360" y="100" width="260" height="30"/><rect x="360" y="134" width="260" height="30"/><rect x="360" y="168" width="260" height="30"/></g>
<g text-anchor="middle"><text x="150" y="119">Hypervisor</text><text x="150" y="153">Host OS</text><text x="150" y="187">Hardware</text>
<text x="490" y="119">Docker Engine</text><text x="490" y="153">Host OS (shared kernel)</text><text x="490" y="187">Hardware</text></g>
</svg>

**Docker architecture.**

- **Docker client** (`docker` CLI): where we type commands. It sends them to the daemon through the Docker API.
- **Docker daemon** (`dockerd`, part of **Docker Engine**): builds images, runs containers, and manages networks and volumes.
- **Image**: a read-only template built in layers from a Dockerfile (e.g. `inventory-app:latest`).
- **Container**: a running instance of an image with its own writable layer.
- **Registry**: stores and distributes images. Docker Hub supplied `python:3.12-slim` and `postgres:16-alpine`.

**Docker in modern development.** In **DevOps**, the same image moves from development to testing to production, so "it works on my machine" problems go away. In **CI/CD**, a pipeline can run `docker build` and the tests inside the image on every push, then publish the image to a registry for deployment. In **microservices**, each service (here: web and database) runs in its own container and can be updated or scaled on its own.

# 4. Docker Architecture of the System

<svg viewBox="0 0 680 250" class="diagram" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, sans-serif" font-size="12">
<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#1d2433"/></marker></defs>
<rect x="10" y="80" width="110" height="56" rx="8" fill="#fff" stroke="#1d2433"/><text x="65" y="104" text-anchor="middle" font-weight="bold">Web Browser</text><text x="65" y="122" text-anchor="middle">localhost:8000</text>
<rect x="150" y="20" width="520" height="220" rx="10" fill="#f8fafc" stroke="#667085" stroke-dasharray="5 4"/>
<text x="160" y="38" fill="#667085">Docker host · Compose network "it120finalproject_default"</text>
<rect x="200" y="70" width="180" height="80" rx="8" fill="#e0f2f1" stroke="#0f766e"/><text x="290" y="94" text-anchor="middle" font-weight="bold">web (inventory_web)</text><text x="290" y="112" text-anchor="middle">Flask + Gunicorn :8000</text><text x="290" y="130" text-anchor="middle">image inventory-app:latest</text>
<rect x="460" y="70" width="180" height="80" rx="8" fill="#e8eefc" stroke="#3b5bdb"/><text x="550" y="94" text-anchor="middle" font-weight="bold">db (inventory_db)</text><text x="550" y="112" text-anchor="middle">PostgreSQL 16 :5432</text><text x="550" y="130" text-anchor="middle">not published to host</text>
<rect x="460" y="180" width="180" height="44" rx="8" fill="#fff7ed" stroke="#b45309"/><text x="550" y="199" text-anchor="middle" font-weight="bold">volume pgdata</text><text x="550" y="215" text-anchor="middle">/var/lib/postgresql/data</text>
<rect x="200" y="180" width="180" height="44" rx="8" fill="#fff" stroke="#667085"/><text x="290" y="199" text-anchor="middle" font-weight="bold">.env (not in Git)</text><text x="290" y="215" text-anchor="middle">DB_*, SECRET_KEY</text>
<line x1="120" y1="108" x2="198" y2="108" stroke="#1d2433" marker-end="url(#a)"/><text x="158" y="100" text-anchor="middle" font-size="11">8000:8000</text>
<line x1="380" y1="110" x2="458" y2="110" stroke="#1d2433" marker-end="url(#a)"/><text x="419" y="102" text-anchor="middle" font-size="11">host "db"</text>
<line x1="550" y1="150" x2="550" y2="178" stroke="#b45309" marker-end="url(#a)"/>
<line x1="290" y1="180" x2="290" y2="152" stroke="#667085" stroke-dasharray="3 3" marker-end="url(#a)"/>
</svg>

The browser connects to the **web** container through the mapped port **8000**. The web container talks to the **db** container over the Compose network, using the service name `db` as the hostname. PostgreSQL keeps its data in the named volume **pgdata**, so the data outlives the containers. The database port is not published, so nothing outside the Compose network can reach it.

# 5. Implementation

## 5.1 Dockerfile

```dockerfile
FROM python:3.12-slim                       # small official Python base image
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1                      # logs go straight to `docker logs`
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt   # cached layer: rebuilt only when deps change
COPY . .                                    # application code
RUN useradd --create-home appuser
USER appuser                                # do not run as root
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-", "wsgi:app"]
```

The dependencies are copied and installed before the source code, so a code-only change reuses the cached `pip install` layer and the rebuild takes about a second. `.dockerignore` keeps `.env`, `.git` and `docs/` out of the image.

## 5.2 Docker Compose (`compose.yaml`)

```yaml
services:
  db:
    image: postgres:16-alpine
    container_name: inventory_db
    environment:
      POSTGRES_DB: ${DB_NAME:-inventory}
      POSTGRES_USER: ${DB_USER:-inventory}
      POSTGRES_PASSWORD: ${DB_PASSWORD:?Set DB_PASSWORD in .env}
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./db/init.sql:/docker-entrypoint-initdb.d/init.sql:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}"]
      interval: 5s
      retries: 10
  web:
    build: .
    image: inventory-app:latest
    container_name: inventory_web
    environment:
      DB_HOST: db
      DB_PASSWORD: ${DB_PASSWORD:?Set DB_PASSWORD in .env}
      SECRET_KEY: ${SECRET_KEY:?Set SECRET_KEY in .env}
      # (DB_PORT, DB_NAME, DB_USER also set)
    ports:
      - "${APP_PORT:-8000}:8000"
    depends_on:
      db:
        condition: service_healthy
volumes:
  pgdata:
```

| Requirement | How it is met |
|---|---|
| Two services | `web` (built from our Dockerfile) and `db` (official PostgreSQL image) |
| Port mapping | `8000:8000` (host:container), host port configurable via `APP_PORT` |
| Environment variables | DB connection settings and `SECRET_KEY` are read from `.env`. Only `.env.example` with placeholder values is committed; `.env` is in `.gitignore`. `${VAR:?}` stops Compose with a clear message if a secret is missing. |
| Volumes | Named volume `pgdata` for persistent data; read-only bind mount for `init.sql` (schema + sample data on first start) |
| Start-up order | `depends_on` with `condition: service_healthy` waits for `pg_isready` to pass, so the app never starts before the database is ready |
| Restart policy | `restart: unless-stopped` on both services |

## 5.3 Application configuration

`app/__init__.py` reads every setting from environment variables (`os.environ`), so the same image can run in any environment without code changes. `app/db.py` opens one PostgreSQL connection per request with those settings and closes it when the request ends.

# 6. Software Design Pattern Implementation

## 6.1 Selected Design Pattern

**Repository Pattern** (with a supporting MVC-style split: templates = views, `routes.py` = controllers).

## 6.2 Purpose

A repository is an object that sits between the business logic and the data store. It offers collection-like methods (`list_all`, `get`, `add`, `update`, `delete`, `adjust_stock`), so the rest of the program never writes SQL or knows which database is used.

## 6.3 Reason for Selection

An inventory system is mostly data operations on products and stock. Without a repository, SQL would be scattered across every route. With one:

- all product data access lives in a single file;
- the controllers stay short and only handle HTTP;
- the storage backend can be replaced, which we use for testing: the same routes run against PostgreSQL in Docker and against an in-memory store in the unit tests.

## 6.4 Implementation

1. **`ProductRepository`** (abstract base class) defines the contract.
2. **`PostgresProductRepository`** implements it with SQL through psycopg2. It is used in the running Docker app.
3. **`InMemoryProductRepository`** implements the same contract with Python dicts. The tests use it.
4. **`create_app(repository=None)`** chooses the implementation and stores it as `app.repo` (dependency injection).
5. **Controllers** in `routes.py` call `current_app.repo` and depend only on the interface.

## 6.5 Code Implementation

**The contract** (`app/repositories/product_repository.py`):

```python
class ProductRepository(ABC):
    """Contract every storage backend must fulfil."""
    @abstractmethod
    def list_all(self, search=""): ...
    @abstractmethod
    def get(self, product_id): ...
    @abstractmethod
    def add(self, data): ...
    @abstractmethod
    def update(self, product_id, data): ...
    @abstractmethod
    def delete(self, product_id): ...
    @abstractmethod
    def adjust_stock(self, product_id, change, note=""): ...
    @abstractmethod
    def list_transactions(self, limit=50): ...
```

**PostgreSQL implementation.** The SQL lives here and nowhere else. The stock update and the transaction log run in one database transaction:

```python
class PostgresProductRepository(ProductRepository):
    def adjust_stock(self, product_id, change, note=""):
        conn = self._get_conn()
        with conn, conn.cursor() as cur:      # commit both statements, or roll back both
            cur.execute("UPDATE products SET quantity = quantity + %s "
                        "WHERE id = %s AND quantity + %s >= 0 RETURNING id",
                        (change, product_id, change))
            if cur.fetchone() is None:
                raise ValueError("Not enough stock for this transaction")
            cur.execute("INSERT INTO stock_transactions (product_id, change, note) "
                        "VALUES (%s, %s, %s)", (product_id, change, note))
```

**In-memory implementation.** Same methods, no database:

```python
class InMemoryProductRepository(ProductRepository):
    def adjust_stock(self, product_id, change, note=""):
        p = self._products.get(product_id)
        if p is None or p["quantity"] + change < 0:
            raise ValueError("Not enough stock for this transaction")
        p["quantity"] += change
        self._transactions.append({...})
```

**Choosing the implementation** (`app/__init__.py`):

```python
def create_app(repository=None):
    app = Flask(__name__)
    ...
    app.repo = repository or PostgresProductRepository(get_connection)
```

**The controller only talks to the interface** (`app/routes.py`), with no SQL:

```python
@bp.route("/products/<int:pid>/stock", methods=["POST"])
def stock(pid):
    ...
    change = qty if request.form.get("type") == "in" else -qty
    repo().adjust_stock(pid, change, request.form.get("note", "").strip())
```

**The tests swap the backend** (`tests/test_app.py`):

```python
def setUp(self):
    self.repo = InMemoryProductRepository()
    self.client = create_app(self.repo).test_client()
```

## 6.6 Architecture Diagram

<svg viewBox="0 0 680 330" class="diagram" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, sans-serif" font-size="12">
<defs><marker id="b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#1d2433"/></marker>
<marker id="t" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" orient="auto"><path d="M0 0L12 6L0 12z" fill="#fff" stroke="#1d2433"/></marker></defs>
<rect x="20" y="20" width="170" height="70" rx="6" fill="#fff" stroke="#1d2433"/><text x="105" y="42" text-anchor="middle" font-weight="bold">Views</text><text x="105" y="60" text-anchor="middle">templates/*.html</text><text x="105" y="76" text-anchor="middle">(Jinja2)</text>
<rect x="20" y="130" width="170" height="90" rx="6" fill="#fff" stroke="#1d2433"/><text x="105" y="152" text-anchor="middle" font-weight="bold">Controllers</text><text x="105" y="170" text-anchor="middle">routes.py</text><text x="105" y="188" text-anchor="middle">index, create, edit,</text><text x="105" y="204" text-anchor="middle">delete, stock, health</text>
<line x1="105" y1="130" x2="105" y2="92" stroke="#1d2433" marker-end="url(#b)"/><text x="112" y="115">renders</text>
<rect x="260" y="110" width="220" height="130" rx="6" fill="#e0f2f1" stroke="#0f766e"/><text x="370" y="130" text-anchor="middle" font-style="italic" font-weight="bold">«interface» ProductRepository</text>
<line x1="260" y1="138" x2="480" y2="138" stroke="#0f766e"/>
<g font-size="11"><text x="272" y="155">+ list_all(search)</text><text x="272" y="170">+ get(id)  + add(data)</text><text x="272" y="185">+ update(id, data)  + delete(id)</text><text x="272" y="200">+ adjust_stock(id, change, note)</text><text x="272" y="215">+ list_transactions(limit)</text></g>
<line x1="190" y1="175" x2="258" y2="175" stroke="#1d2433" marker-end="url(#b)"/><text x="224" y="167" text-anchor="middle" font-size="11">uses</text>
<rect x="190" y="275" width="210" height="44" rx="6" fill="#fff" stroke="#1d2433"/><text x="295" y="294" text-anchor="middle" font-weight="bold">PostgresProductRepository</text><text x="295" y="310" text-anchor="middle" font-size="11">SQL via psycopg2 (production)</text>
<rect x="420" y="275" width="210" height="44" rx="6" fill="#fff" stroke="#1d2433"/><text x="525" y="294" text-anchor="middle" font-weight="bold">InMemoryProductRepository</text><text x="525" y="310" text-anchor="middle" font-size="11">Python dicts (unit tests)</text>
<line x1="295" y1="275" x2="340" y2="242" stroke="#1d2433" marker-end="url(#t)"/><line x1="525" y1="275" x2="420" y2="242" stroke="#1d2433" marker-end="url(#t)"/>
<rect x="20" y="270" width="120" height="54" rx="6" fill="#e8eefc" stroke="#3b5bdb"/><text x="80" y="292" text-anchor="middle" font-weight="bold">PostgreSQL</text><text x="80" y="309" text-anchor="middle">db container</text>
<line x1="190" y1="297" x2="142" y2="297" stroke="#3b5bdb" stroke-dasharray="4 3" marker-end="url(#b)"/>
<rect x="260" y="20" width="220" height="56" rx="6" fill="#fff" stroke="#667085"/><text x="370" y="42" text-anchor="middle" font-weight="bold">create_app(repository)</text><text x="370" y="60" text-anchor="middle" font-size="11">injects the chosen implementation</text>
<line x1="370" y1="76" x2="370" y2="108" stroke="#667085" stroke-dasharray="3 3" marker-end="url(#b)"/>
</svg>

Controllers depend on the **interface** only. Both concrete repositories implement it (hollow arrows). Only `PostgresProductRepository` touches the database container.

## 6.7 Benefits and Limitations

**Benefits**

- **Organization.** All data-access code is in one module, and routes contain only HTTP logic.
- **Maintainability.** A schema or query change happens in one place. For example, the SKU uniqueness error is translated into a friendly message once, inside the repository.
- **Testability.** The unit tests run in 0.15 s with no database, by injecting `InMemoryProductRepository`.
- **Flexibility.** Moving to MySQL, MongoDB or a REST API needs one new class. Routes and templates do not change.
- **Data integrity.** The repository owns the transaction boundary, so a stock change and its log entry are saved together or not at all.

**Limitations**

- More files and indirection than writing SQL in the routes. For a very small app this can feel like overhead.
- Every implementation must behave the same. If the in-memory version drifts from the PostgreSQL version, tests could pass while production fails. That is why we also tested against the real database (Section 7).
- Complex reports or joins may not fit neatly behind simple collection-style methods.

# 7. Testing Results

All tests were run on Windows 11 with Docker Desktop (Docker 29.9.3, Compose v5.7.0). The full command output is in `docs/logs/`, and screenshots are in `docs/screenshots/`.

| # | Test | Command / action | Expected | Result |
|---|---|---|---|---|
| 1 | Build image | `docker build -t inventory-app:latest .` | Image built | **Pass** (198 MB) |
| 2 | Start services | `docker compose up --build -d` | db healthy, web started | **Pass** |
| 3 | Running containers | `docker ps`, `docker compose ps` | Both Up | **Pass** |
| 4 | Port mapping | `docker port inventory_web`, open browser | 8000 → 8000, page loads | **Pass** |
| 5 | App ↔ DB | `GET /health` | `"database":"connected"` | **Pass** |
| 6 | Unit tests (repository swap) | `docker compose exec web python -m unittest discover -s tests -v` | 5 tests OK | **Pass** (5/5) |
| 7 | Create product | POST form | Saved in PostgreSQL | **Pass** |
| 8 | Duplicate SKU | POST same SKU | Error shown, no new row | **Pass** |
| 9 | Stock out / oversell | Out 2, then out 50 | 2 accepted; 50 rejected, rolled back | **Pass** |
| 10 | Edit product | POST edit form | Name updated | **Pass** |
| 11 | Persistence | `docker compose down` → `up -d` | Data still present | **Pass** |
| 12 | Lifecycle | `run`, `stop`, `start`, `inspect`, `logs`, `rm` | All succeed | **Pass** |

<div class="shots" markdown="1">

**Docker and Compose versions**
![](screenshots/01_versions.png)

**Building the image**
![](screenshots/02_build.png)

**Starting the services with Docker Compose**
![](screenshots/03_compose_up.png)

**Running containers and port mapping**
![](screenshots/04_running.png)

**Volumes**
![](screenshots/05_volumes.png)

**Web ↔ database communication**
![](screenshots/06_app_db.png)

**Unit tests inside the container (in-memory repository)**
![](screenshots/07_tests.png)

**CRUD and stock operations against PostgreSQL**
![](screenshots/08_crud_against_postgres.png)

**Data persists after the containers are removed and recreated**
![](screenshots/09_persistence.png)

**Container lifecycle: stop, start, inspect, logs, run, rm**
![](screenshots/10_lifecycle.png)

**Application: dashboard at http://localhost:8000**
![](screenshots/11_app_dashboard.png)

**Application: add product form**
![](screenshots/12_app_add_product.png)

**Application: transaction history**
![](screenshots/13_app_transactions.png)

**Application: health check**
![](screenshots/14_app_health.png)

</div>

# 8. Advantages and Limitations of Docker for This Project

**Advantages**

- **Consistency.** Every member and the instructor run the same Python, PostgreSQL and library versions.
- **One-command setup.** `docker compose up --build -d` installs nothing on the host besides Docker.
- **Isolation.** The database is not exposed to the host, and the app runs as a non-root user.
- **Persistence and disposability.** Containers can be deleted and recreated freely while the data stays safe in the volume.
- **Ready for CI/CD and scaling.** The image can be built and tested in a pipeline and deployed unchanged.

**Limitations**

- Docker Desktop needs virtualization (WSL 2) and uses noticeable RAM on Windows.
- There is a learning curve: images, layers, networks, volumes.
- Volumes still need backups (`pg_dump`), because `docker compose down -v` deletes the data.
- Containers share the host kernel, so isolation is weaker than a VM's.
- Debugging inside containers needs extra commands (`docker logs`, `docker exec`).

# 9. How to Run

```bash
git clone <repository-url>
cd <repository-folder>
cp .env.example .env          # then set DB_PASSWORD and SECRET_KEY
docker compose up --build -d
# open http://localhost:8000
docker compose down           # stop (data is kept in the volume)
```

See `README.md` in the repository for the full instructions and command reference.
