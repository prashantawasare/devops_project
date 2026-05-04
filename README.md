# DevOps Task Manager - Microservices on Kubernetes

## Architecture
```
[Developer] â†’ [GitHub] â†’ [Jenkins CI/CD]
                               â†“
                     [Docker Build + Push DockerHub]
                               â†“
                     [Kubernetes Deployment]
                     â”œâ”€â”€ user-service (2 replicas)
                     â”œâ”€â”€ task-service (2 replicas)
                     â””â”€â”€ postgres (1 pod + PVC)
```

## Services

| Service | Port | Description |
|---------|------|-------------|
| user-service | 5001 | User registration & login |
| task-service | 5002 | Task CRUD operations |
| postgres | 5432 | PostgreSQL database |

## API Endpoints

### user-service
- `GET  /health` â€” Health check
- `POST /users/register` â€” Register new user
- `POST /users/login` â€” Login
- `GET  /users` â€” List all users

### task-service
- `GET    /health` â€” Health check
- `GET    /tasks` â€” List all tasks
- `POST   /tasks` â€” Create task
- `PUT    /tasks/{id}` â€” Update task status
- `DELETE /tasks/{id}` â€” Delete task

## Quick Start

### Option 1: Local Docker Compose
```bash
docker-compose up --build
```

### Option 2: Kubernetes (Minikube)
```bash
minikube start
bash deploy.sh
```

### Option 3: Jenkins CI/CD
- Configure Jenkins with DockerHub credentials (id: `dockerhub-credentials`)
- Point pipeline to this repo
- Jenkins will build, push, and deploy automatically

## Test the APIs
```bash
# Register user
curl -X POST http://localhost:5001/users/register \
  -H "Content-Type: application/json" \
  -d '{"username":"prashant","email":"p@test.com","password":"pass123"}'

# Create task
curl -X POST http://localhost:5002/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Deploy K8s cluster","description":"Setup EKS on AWS","assigned_to":"prashant"}'

# Update task status
curl -X PUT http://localhost:5002/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"status":"in-progress"}'
```

## Tech Stack
- **App:** Python Flask (2 microservices)
- **Database:** PostgreSQL
- **Container:** Docker
- **Orchestration:** Kubernetes (Deployment, Service, Ingress, HPA, Secret, PVC)
- **CI/CD:** Jenkins (parallel build, push, deploy stages)
- **Registry:** DockerHub
