# Piazza

For this assignment, I was asked to recreate Piazza. Piazza is a mini Reddit-style
messaging board where students can post and answer questions.


## Stack

- **FastAPI** for the web framework and defining the endpoints
- **Pydantic** to check that incoming data is valid
- **SQLAlchemy** to work with database tables as Python classes rather than raw SQL
- **SQLite** as the database itself, holding the users, posts and comment information
- **JWT** to create the login token that validates a user on each request
- **pwdlib** to hash passwords
- **pytest** to run automated tests along the development process
- **Docker** to package the app in one container under a uniform environment
- **Kubernetes** to run the container on Google Cloud

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
source .venv/bin/activate
export JWT_SECRET="<xx>"
uvicorn main:app --reload
```

## Tests

The project uses pytest to verify authentication, password hashing, post creation,
reactions, comments, expiry rules, topic browsing, and the TC01-TC20 scenario tests.
There are 15 tests in total.

From the project root, activate the virtual environment and run the test suite:

```bash
source .venv/bin/activate
python -m pytest
```

The test suite uses an isolated database, so it does not modify the application's
main SQLite database. To show individual test names and results:

```bash
python -m pytest -v
```

To run one test file or one test function:

```bash
python -m pytest tests/test_auth.py
python -m pytest tests/test_scenarios.py::test_tc14_to_tc20
```


## Endpoint List

| Method | Path | Token? | Success | Description |
|--------|------|--------|---------|-------------|
| GET | `/health` | No | 200 | Checks the app is running |
| POST | `/auth/register` | No | 201 | Creates an account |
| POST | `/auth/login` | No | 200 | Returns the JWT token |
| GET | `/profile/me` | Yes | 200 | Gets the logged-in user |
| POST | `/posts` | Yes | 201 | Creates a post |
| GET | `/posts` | Yes | 200 | Gets posts with optional topic / status split |
| POST | `/post/{post_id}` | Yes | 200 | Individual posts with status + comments |
| POST | `/post/{post_id}/reaction` | Yes | 200 | Like or dislike |
| POST | `/post/{post_id}/comments` | Yes | 201 | Comment on a live post |
| GET | `/post/{post_id}/most-active` | Yes | 200 | Shows the live post with the highest likes and dislikes |

## Docker

A published image is available on Docker Hub under the name **zaynisk/piazza-api:v2**

- Image is run from the project folder: `docker build -t zaynisk/piazza-api:v2 .`
- Digests:

v1: `sha256:c5ddcf5e95a9ac288d2f3aff79ad669fe68ae835823c4814881070a45fbc55c5`
v2:
`sha256:449b952e20d5f30a3167b206f5855802f627a5e6fa8400998d45a34c90403856`
- `.dockerignore` keeps `.venv`, `.env` and tests out of the image

### Config

- **JWT_SECRET** is required and never baked into the image
- **DATABASE_PATH**: defaults to `/data/piazza.db` in the container
- `.env.example` signals the format

```bash
docker run -d --name piazza -p 80:8000 \
  -e JWT_SECRET="<secret>" \
  -v piazza-data:/data \
  zaynisk/piazza-api:v2
```

- `-d` runs the background
- `--name piazza` gives the container a name
- `-p 80:8000` maps the machine port 80 to the container port 8000
- `-e JWT_SECRET=x` passes the secret at run time
- `-v piazza-data:/data` stores the database on a named volume

```bash
curl http://localhost/health
```

`curl http://localhost/health` returns the health message

Open `http://<server-ip>/docs` in a browser

## Kubernetes

The `k8s/` directory contains the Deployment, PersistentVolumeClaim, and
LoadBalancer Service used to run Piazza on Kubernetes.

Create the JWT secret, apply the storage and application manifests:

```bash
kubectl create secret generic piazza-secret \
  --from-literal=JWT_SECRET="<secret>"

kubectl apply -f k8s/pvc.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

Check the deployment and find the external address:

```bash
kubectl get pods
kubectl get service piazza
kubectl get pvc piazza-data
```