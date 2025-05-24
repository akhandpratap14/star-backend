# Starwards Setup

## 1. Create a `.env` File

Create a `.env` file in the project root and add the following content:

```env
DB_USER=glosys
DB_PASSWORD=apple
DB_HOST=db
DB_PORT=5432
DB_NAME=starwards
DB_SCHEMA=starwards
database_url=postgresql+asyncpg://glosys:apple@db:5432/starwards

REDIS_CACHE_ENABLED=true
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_CACHE_EXPIRATION_SECONDS=1800
REDIS_DB=0
```

## 2. Install Dependencies

Run the following command to install required packages:

```sh
pip install -r requirements.txt
```

## 3. Setup the Database

Ensure PostgreSQL is running, then create the database:

```sh
psql -U user-name -c "CREATE DATABASE starwards;"
```

Run migrations using Alembic:

```sh
alembic upgrade head
```

## 4. Start FastAPI Server

Run the FastAPI project using Uvicorn:

```sh
uvicorn src.main:app --reload
```

The server will be available at `http://127.0.0.1:8000`

## 5. API Documentation

Access the interactive API docs at:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## docker setup

1. Pull the image from Docker Hub: docker pull akhandprataprai/starwards-backend-web:latest
2. Start containers using Docker Compose (make sure your docker-compose.yml is ready): docker-compose up -d --build
3. Open a terminal to the running backend container: docker exec -it starwards-backend sh
4. Inside the container, run database migrations: alembic upgrade head
5. exit

Your backend server will be accessible (usually at http://localhost:8001 if ports are mapped accordingly).
