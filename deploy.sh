#!/bin/bash
# Manual deployment script - use when Jenkins is not available

set -e

DOCKERHUB_USER="pawasare"
BUILD_TAG=${1:-"latest"}

echo "=== Step 1: Build Docker Images ==="
docker build -t ${DOCKERHUB_USER}/user-service:${BUILD_TAG} ./user-service
docker build -t ${DOCKERHUB_USER}/task-service:${BUILD_TAG} ./task-service
echo "Images built successfully"

echo "=== Step 2: Push to DockerHub ==="
docker push ${DOCKERHUB_USER}/user-service:${BUILD_TAG}
docker push ${DOCKERHUB_USER}/task-service:${BUILD_TAG}
echo "Images pushed successfully"

echo "=== Step 3: Deploy to Kubernetes ==="
kubectl apply -f k8s/00-namespace.yaml
kubectl apply -f k8s/01-postgres-secret.yaml
kubectl apply -f k8s/02-postgres.yaml

echo "Waiting for PostgreSQL to be ready..."
kubectl wait --for=condition=ready pod -l app=postgres -n taskmanager --timeout=60s

kubectl apply -f k8s/03-user-service.yaml
kubectl apply -f k8s/04-task-service.yaml
kubectl apply -f k8s/05-ingress.yaml
kubectl apply -f k8s/06-hpa.yaml

echo "=== Step 4: Verify ==="
kubectl rollout status deployment/user-service -n taskmanager
kubectl rollout status deployment/task-service -n taskmanager

echo ""
echo "=== All Pods ==="
kubectl get pods -n taskmanager
echo ""
echo "=== Services ==="
kubectl get svc -n taskmanager
echo ""
echo "Deployment complete!"
