
# FastAPI Assessment Project

> This project is a FastAPI backend using SQLModel and PostgreSQL for user and post management. It demonstrates CRUD operations, caching, filtering, aggregation, and relationships.

## Features
- CRUD endpoints for users and posts
- Redis caching for GET /users endpoint
- Pagination for user listing
- Filtering and aggregation endpoints
- Relationship between users and posts
- Automatic table creation on startup

## Project Setup

### 1. Clone the repository
```sh
git clone <your-repo-url>
cd Assessment-fastapi
```

### 2. Create and activate a virtual environment
```sh
python -m venv venv
venv\Scripts\activate  # On Windows
# Or
source venv/bin/activate  # On Mac/Linux
```

### 3. Install dependencies
```sh
pip install -r requirements.txt
```

### 4. Create a `.env` file
Example:
```
DATABASE_URL=postgresql://username:password@localhost:5432/yourdatabase
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
```

### 5. Database Setup
- Make sure PostgreSQL is installed and running.
- Create a database (e.g., `yourdatabase`).
```sh
psql -U username
CREATE DATABASE yourdatabase;
```
- Update your `.env` file with the correct credentials.

### 6. Redis Setup
- Make sure Redis is installed and running (default: localhost:6379).

### 7. Run the app
```sh
uvicorn main:app --reload
```

## Endpoints

### Users
- `POST /users` - Create a new user (email must be unique)
- `GET /users` - List users (supports `limit` and `offset` for pagination)
- `GET /users/search` - Search users by name and created_after
- `GET /users/stats` - Aggregated user statistics (total, last 7 days, by domain)
- `GET /users/{id}` - Get user by ID
- `PUT /users/{id}` - Update user
- `DELETE /users/{id}` - Delete user

### Posts
- `POST /posts` - Create a new post for a user
- `GET /posts` - List posts (optionally filter by user_id)
- `GET /posts/stats` - Aggregate posts per user

## Example Requests

Create user:
```sh
curl -X POST http://localhost:8000/users -H "Content-Type: application/json" -d '{"name": "Alice", "email": "alice@example.com"}'
```

List users:
```sh
curl http://localhost:8000/users?limit=5&offset=0
```

Create post:
```sh
curl -X POST http://localhost:8000/posts -H "Content-Type: application/json" -d '{"user_id": 1, "title": "First Post", "content": "Hello!"}'
```

## Notes
- Tables are created automatically on startup.
- Redis is used for caching user lists.
- All endpoints return JSON responses.

## License
MIT
