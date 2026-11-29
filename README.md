
# Kubernetes-Based Multi-Tier Voting Application

A hands-on DevOps project demonstrating the deployment and management of a multi-tier voting application on a local Kubernetes cluster using Minikube.

## Project Overview

This project is based on the open-source Kubernetes Voting App by **N4si / CloudChamp**.

I adapted the original AWS EKS-oriented Kubernetes deployment configuration to run locally on Minikube.

The application allows users to vote for programming languages. Its architecture consists of:

- **Frontend:** React-based web application.
- **Backend:** Go-based API.
- **Database:** MongoDB replica set.

The application runs as separate Kubernetes workloads, while MongoDB uses a StatefulSet and persistent storage.

> Application source code and container images belong to the upstream project. My contribution focuses on Kubernetes deployment, configuration adaptation, infrastructure setup, troubleshooting, and validation.

## Architecture

```text
              User / Browser
                    |
                    v
             Frontend Service
                    |
             Frontend Pods
               (2 replicas)
                    |
                    v
               API Service
                    |
                 API Pod
                    |
                    v
          MongoDB Headless Service
                    |
          MongoDB StatefulSet
             /      |      \
        mongo-0  mongo-1  mongo-2
                    |
             Persistent Storage
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Kubernetes | Container orchestration |
| Minikube | Local Kubernetes cluster |
| Docker | Container runtime |
| Ubuntu Linux | Deployment environment |
| YAML | Kubernetes configuration |
| MongoDB | Database and replica set |
| StatefulSet | Stateful database deployment |
| PersistentVolumeClaim | Persistent storage |
| ClusterIP Service | Internal communication |
| VirtualBox | Virtual machine environment |

## DevOps Implementation

- Adapted AWS EKS-oriented Kubernetes manifests for local Minikube deployment.
- Configured frontend and API Deployments.
- Configured ClusterIP Services for internal communication.
- Deployed MongoDB using a three-member StatefulSet.
- Configured MongoDB replica-set connectivity.
- Configured PersistentVolumeClaims for database storage.
- Used Kubernetes Secrets for database credentials.
- Configured liveness and readiness probes.
- Set up local port forwarding to access the application from Windows.
- Troubleshot pod readiness, service connectivity, and database issues.
- Verified voting data directly in MongoDB.

## Repository Structure

```text
Kubernetes-Voting-App/
|
├── .github/
│   └── workflows/
│       └── ci.yml
|
├── manifests/
│   ├── api-deployment.yaml
│   ├── api-service.yaml
│   ├── frontend-deployment.yaml
│   ├── frontend-service.yaml
│   ├── mongo-secret.example.yaml
│   ├── mongo-service.yaml
│   └── mongo-statefulset.yaml
|
├── .gitignore
├── Jenkinsfile
└── README.md
```

### CI/CD Files

- `.github/workflows/ci.yml` – GitHub Actions workflow for Kubernetes manifest validation.
- `Jenkinsfile` – Jenkins declarative pipeline for Kubernetes manifest validation.

### Kubernetes Resources

| Manifest | Description |
|---|---|
| api-deployment.yaml | Deploys the backend API |
| api-service.yaml | Exposes the API internally |
| frontend-deployment.yaml | Deploys frontend replicas |
| frontend-service.yaml | Exposes the frontend internally |
| mongo-statefulset.yaml | Deploys MongoDB members |
| mongo-service.yaml | Provides MongoDB headless service |
| mongo-secret.example.yaml | Example database credentials |

## Prerequisites

Before deploying the application, ensure the following tools are installed:

- Ubuntu Linux
- Docker Engine
- Minikube
- kubectl
- VirtualBox (if using a virtual machine)

## Deployment Guide

### 1. Start the Minikube Cluster

Start the local Kubernetes cluster using Docker:

```bash
minikube start --driver=docker --memory=2048 --cpus=2
minikube status
kubectl get nodes
kubectl create namespace cloudchamp --dry-run=client -o yaml | kubectl apply -f -
```

### 2. Configure MongoDB Credentials

Create a local copy of the example Secret manifest:

```bash
cp manifests/mongo-secret.example.yaml manifests/mongo-secret.yaml
```

Edit the file and replace the placeholder username and password with your own credentials:

```bash
nano manifests/mongo-secret.yaml
```

Apply the Secret to Kubernetes:

```bash
kubectl apply -f manifests/mongo-secret.yaml
```

**Security note:** The actual Secret file is excluded through `.gitignore`. Never commit database credentials to GitHub.

### 3. Deploy MongoDB

Create the MongoDB headless Service first:

```bash
kubectl apply -f manifests/mongo-service.yaml
```

Deploy the three-member MongoDB StatefulSet:

```bash
kubectl apply -f manifests/mongo-statefulset.yaml
```

Check the MongoDB pods and wait until all three are ready:

```bash
kubectl get pods -n cloudchamp -w
```

Press Ctrl+C after the MongoDB pods show Ready status.

Verify the PersistentVolumeClaims:

```bash
kubectl get pvc -n cloudchamp
```

### 4. Initialize the MongoDB Replica Set

After all three MongoDB pods are running, initialize the replica set from mongo-0:

```bash
kubectl exec -it mongo-0 -n cloudchamp -- mongo --eval 'rs.initiate({_id:"rs0",members:[{_id:0,host:"mongo-0.mongo.cloudchamp.svc.cluster.local:27017"},{_id:1,host:"mongo-1.mongo.cloudchamp.svc.cluster.local:27017"},{_id:2,host:"mongo-2.mongo.cloudchamp.svc.cluster.local:27017"}]})'
```

Check the replica-set status:

```bash
kubectl exec mongo-0 -n cloudchamp -- mongo --quiet --eval 'rs.status().members.map(m => ({name:m.name,stateStr:m.stateStr}))'
```

Verify that one member becomes PRIMARY and the other two become SECONDARY.

### 5. Deploy the API and Frontend

Apply the API Service and Deployment:

```bash
kubectl apply -f manifests/api-service.yaml
kubectl apply -f manifests/api-deployment.yaml
```

Apply the frontend Service and Deployment:

```bash
kubectl apply -f manifests/frontend-service.yaml
kubectl apply -f manifests/frontend-deployment.yaml
```

Check the application workloads and Services:

```bash
kubectl get deployments,services,pods -n cloudchamp
```

Wait until the API pod and both frontend replicas are Ready.

### 6. Access the Application Locally

Use Kubernetes port forwarding to expose the Services on the Ubuntu VM.

Start API port forwarding in one terminal:

```bash
kubectl port-forward --address 0.0.0.0 svc/api 8080:80 -n cloudchamp
```

Start frontend port forwarding in a second terminal:

```bash
kubectl port-forward --address 0.0.0.0 svc/frontend 8081:80 -n cloudchamp
```

For the VirtualBox NAT setup, configure host-to-guest port forwarding:

- Host port 18080 to guest port 8080 (API).
- Host port 18081 to guest port 8081 (Frontend).

Open the frontend in the Windows browser:

```text
http://127.0.0.1:18081
```

Verify API health:

```text
http://127.0.0.1:18080/ok
```

These are local development addresses, not public URLs. Other environments may require different networking and frontend API configuration.

## Verification and Troubleshooting

Use these commands to inspect the deployed Kubernetes resources:

```bash
kubectl get pods -n cloudchamp
kubectl get deployments -n cloudchamp
kubectl get services -n cloudchamp
kubectl get pvc -n cloudchamp
```

Check application logs:

```bash
kubectl logs deployment/api -n cloudchamp
kubectl logs deployment/frontend -n cloudchamp
```

Check MongoDB replica-set health:

```bash
kubectl exec mongo-0 -n cloudchamp -- mongo --quiet --eval 'rs.status().members.map(m => ({name:m.name,stateStr:m.stateStr}))'
```

Inspect the language records stored in MongoDB:

```bash
kubectl exec mongo-0 -n cloudchamp -- mongo --quiet langdb --eval 'db.languages.find().pretty()'
```

If a pod is not Ready, inspect its details and events using `kubectl describe` and check its logs.

## Key Learning Outcomes

- Understanding Kubernetes Deployments, Services, and StatefulSets.
- Deploying a multi-tier application on a local Minikube cluster.
- Configuring MongoDB replica sets and persistent storage.
- Managing application configuration through Kubernetes Secrets.
- Understanding Kubernetes service discovery and internal DNS.
- Troubleshooting pod health, application connectivity, and database issues.
- Exposing local Kubernetes Services using port forwarding.

## Future Enhancements

The following are planned improvements and are not part of the current implementation:

- Extend the existing CI pipelines with Docker image building and publishing.
- Integrate Trivy for container image vulnerability scanning.
- Implement automated deployment to the local Kubernetes cluster through Jenkins.
- Manage infrastructure using Terraform.
- Add monitoring and dashboards using Prometheus and Grafana.
- Introduce centralized application logging.
- Package Kubernetes resources using Helm.
- Explore deployment on AWS EKS.

## Upstream Project and Credits

This project is based on the original K8s Voting App by N4si / CloudChamp:

- Original repository: https://github.com/N4si/K8s-voting-app
- Original tutorial: https://youtu.be/pTmIoKUeU-A

The frontend and API application code and their published container images are provided by the upstream project. This repository focuses on the Kubernetes configuration adaptation, local Minikube deployment, MongoDB StatefulSet and replica-set configuration, persistent storage, service connectivity, and troubleshooting.

This repository documents an independent hands-on DevOps implementation and adaptation for local Kubernetes practice. Credit for the original application belongs to its original authors and contributors.

## Project Environment

- Project type: Hands-on DevOps / Kubernetes portfolio project.
- Deployment environment: Local Minikube cluster.
- Cloud deployment: AWS EKS deployment is not included in this implementation.

## CI/CD Automation

### GitHub Actions

- Configured GitHub Actions to validate Kubernetes manifests using Kubeconform.
- Workflow triggers on pushes and pull requests to the main branch.
- Successfully validated all 7 Kubernetes resources.

### Jenkins

- Configured a Jenkins Pipeline job connected to the GitHub repository.
- Implemented a declarative Jenkins pipeline to install Kubeconform and validate Kubernetes manifests.
- Configured Poll SCM to check the GitHub repository approximately every 5 minutes.
- Verified automatic pipeline triggering when Jenkins detects a new commit on the `main` branch.
- Successfully validated all 7 Kubernetes resources through the automatically triggered Jenkins pipeline.
- Achieved a successful Jenkins build with 7 valid resources, 0 invalid resources, and 0 errors.
