# Flask + MongoDB REST API

A simple CRUD REST API built with Flask and MongoDB (pymongo).

## Project Structure

```
flask_mongo_app/
├── app.py            # Routes and MongoDB logic
├── config.py         # Connection settings
├── requirements.txt  # Dependencies
├── .env.example      # Environment variable template
└── README.md         # This file
```

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
# Edit .env with your MongoDB URI
```

### 3. Start MongoDB (local)
```bash
mongod
```

### 4. Run the server
```bash
python app.py
```

Server runs at `http://localhost:5000`

---

## API Endpoints

| Method | Endpoint            | Description         |
|--------|---------------------|---------------------|
| GET    | /users              | List all users      |
| GET    | /users/<id>         | Get one user        |
| POST   | /users              | Create a user       |
| PUT    | /users/<id>         | Update a user       |
| DELETE | /users/<id>         | Delete a user       |
| GET    | /users/search?q=    | Search by name      |

---

## Example Requests

### Create a user
```bash
curl -X POST http://localhost:5000/users \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice", "email": "alice@example.com", "age": 30}'
```

### Get all users
```bash
curl http://localhost:5000/users
```

### Get one user
```bash
curl http://localhost:5000/users/<_id>
```

### Update a user
```bash
curl -X PUT http://localhost:5000/users/<_id> \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice Smith"}'
```

### Delete a user
```bash
curl -X DELETE http://localhost:5000/users/<_id>
```

### Search users
```bash
curl "http://localhost:5000/users/search?q=alice"
```

---

## Notes

- MongoDB uses `ObjectId` as primary key (`_id`), not integers.
- The `fmt()` helper in `app.py` converts `ObjectId` to string for JSON.
- For cloud hosting, set `MONGO_URI` to a MongoDB Atlas connection string.
