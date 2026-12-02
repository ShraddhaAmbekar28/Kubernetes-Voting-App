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

> Application source code and container images belong to the upstream project. My contribution focuses on Kubernetes deployment, configuration adaptation, infrastructure setup, CI/CD integration, security scanning, troubleshooting, and validation.

## Architecture

The following diagram represents the implemented application architecture and CI/CD workflows.

```mermaid
flowchart TB
    GH["GitHub Repository"]

    GH --> GA["GitHub Actions Workflow"]
    GH --> J["Jenkins Pipeline"]

    subgraph GHA["GitHub Actions"]
        GA --> K1["Kubeconform<br/>Manifest Validation"]
        GA --> T1["Trivy<br/>Image Vulnerability Scanning"]
    end

    subgraph JP["Jenkins CI Pipeline"]
        J --> K2["Kubeconform<br/>Manifest Validation"]
        J --> T2["Trivy<br/>API and Frontend Image Scanning"]
        T2 --> PY["Python Vulnerability Summary"]
        PY --> R["Archived JSON Reports"]
    end

    subgraph MK["Minikube Kubernetes Cluster"]
        subgraph NS["Namespace: cloudchamp"]
            FS["Frontend ClusterIP Service"]
            FD["Frontend Deployment<br/>2 Replicas"]

            AS["API ClusterIP Service"]
            AD["API Deployment<br/>1 Replica"]

            MS["MongoDB Headless Service"]
            STS["MongoDB StatefulSet<br/>3 Members"]
            PVC["3 PersistentVolumeClaims"]

            FS --> FD
            FD --> AS
            AS --> AD
            AD --> MS
            MS --> STS
            STS --> PVC
        end
    end

    USER["User Browser"]
    USER --> FS
```

**Architecture notes:**

- GitHub Actions and Jenkins independently execute CI validation and image security scanning.
- Kubeconform validates Kubernetes manifests.
- Trivy scans the upstream API and frontend container images.
- Jenkins generates a vulnerability summary and archives JSON reports.
- The application is deployed separately to the local Minikube cluster using Kubernetes manifests.
- The frontend communicates with the backend API, which connects to MongoDB.
- MongoDB runs as a three-member StatefulSet with persistent storage.

## Technologies Used

| Technology | Purpose |
|---|---|
| Ubuntu Linux | Deployment environment |
| Docker | Container runtime |
| Kubernetes | Container orchestration |
| Minikube | Local Kubernetes cluster |
| kubectl | Kubernetes resource management |
| YAML | Kubernetes configuration |
| MongoDB | Database and replica set |
| StatefulSet | Stateful database deployment |
| PersistentVolumeClaim | Persistent storage |
| ClusterIP Service | Internal application communication |
| Jenkins | CI pipeline automation |
| GitHub Actions | GitHub-based CI automation |
| Kubeconform | Kubernetes manifest validation |
| Trivy | Container image vulnerability scanning |
| Python | Vulnerability summary generation |
| Git and GitHub | Version control and source code management |
| VirtualBox | Virtual machine environment |

## DevOps Implementation

### Kubernetes Deployment

- Adapted AWS EKS-oriented Kubernetes manifests for local Minikube deployment.
- Configured frontend and API Deployments.
- Configured ClusterIP Services for internal communication.
- Deployed MongoDB using a three-member StatefulSet.
- Configured MongoDB replica-set connectivity.
- Configured PersistentVolumeClaims for database storage.
- Used Kubernetes Secrets for database credentials.
- Configured startup, liveness, and readiness probes for the API.
- Set up local port forwarding to access the application from Windows.
- Troubleshot pod readiness, service connectivity, and database issues.
- Verified voting data directly in MongoDB.

### CI/CD and Security Automation

- Configured GitHub Actions to validate Kubernetes manifests using Kubeconform.
- Integrated Trivy into GitHub Actions for container image vulnerability scanning.
- Configured a Jenkins declarative pipeline connected to the GitHub repository.
- Automated Kubernetes manifest validation through Jenkins.
- Integrated Trivy image scanning for API and frontend container images.
- Generated vulnerability reports in JSON format.
- Developed a Python script to summarize CRITICAL and HIGH vulnerability counts.
- Configured Jenkins to archive Trivy JSON reports as build artifacts.
- Configured Jenkins Poll SCM to check the GitHub repository approximately every five minutes.

**Security scanning note:** The current Trivy pipeline uses report-only exit-code settings. Vulnerability findings are reported and archived, but they do not currently fail the pipeline based on severity thresholds.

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
├── scripts/
│   └── trivy-summary.py
|
├── .gitignore
├── Jenkinsfile
└── README.md
```

### CI/CD Files

- `.github/workflows/ci.yml` – GitHub Actions workflow for Kubernetes manifest validation using Kubeconform and container image vulnerability scanning using Trivy.
- `Jenkinsfile` – Jenkins declarative pipeline for repository checkout, Kubernetes manifest validation, Trivy image scanning, vulnerability summary generation, and report archiving.
- `scripts/trivy-summary.py` – Python script that reads Trivy JSON reports and prints CRITICAL and HIGH vulnerability counts.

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
kubectl port-forward --address 0.0.0.0 svc/api 8082:80 -n cloudchamp
```

Start frontend port forwarding in a second terminal:

```bash
kubectl port-forward --address 0.0.0.0 svc/frontend 8081:80 -n cloudchamp
```

For the VirtualBox NAT setup, configure host-to-guest port forwarding:

- Host port 18082 to guest port 8082 (API).
- Host port 18081 to guest port 8081 (Frontend).

Open the frontend in the Windows browser:

```text
http://127.0.0.1:18081
```

Verify API health:

```text
http://127.0.0.1:18082/ok
```

These are local development addresses, not public URLs. Other environments may require different networking and frontend API configuration.

## Verification and Troubleshooting

Use these commands to inspect the deployed Kubernetes resources:

```bash
kubectl get pods -n cloudchamp
kubectl get deployments -n cloudchamp
kubectl get services -n cloudchamp
kubectl get pvc -n cloudchamp
kubectl get statefulset -n cloudchamp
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

## CI/CD Pipeline Verification

### GitHub Actions

- Configured GitHub Actions to validate Kubernetes manifests using Kubeconform.
- Workflow triggers on pushes and pull requests to the main branch.
- Integrated Trivy vulnerability scanning for the API and frontend images.
- Successfully validated all 7 Kubernetes resources.

### Jenkins

- Configured a Jenkins Pipeline job connected to the GitHub repository.
- Implemented a declarative Jenkins pipeline for repository checkout and Kubernetes manifest validation using Kubeconform.
- Integrated Trivy to scan the upstream API and frontend container images for vulnerabilities.
- Generated JSON vulnerability reports for both application images.
- Developed a Python script (`scripts/trivy-summary.py`) to generate a human-readable summary of CRITICAL and HIGH vulnerabilities.
- Configured Jenkins to archive JSON scan reports as build artifacts.
- Configured Poll SCM (`H/5 * * * *`) to check the GitHub repository approximately every five minutes.
- Verified automatic pipeline triggering when Jenkins detects a new commit on the `main` branch.
- Successfully validated all 7 Kubernetes resources, with 7 valid resources, 0 invalid resources, and 0 errors.
- Configured Trivy in report-only mode; vulnerability findings do not currently fail the pipeline.

## Key Learning Outcomes

- Understanding Kubernetes Deployments, Services, and StatefulSets.
- Deploying a multi-tier application on a local Minikube cluster.
- Configuring MongoDB replica sets and persistent storage.
- Managing application configuration through Kubernetes Secrets.
- Understanding Kubernetes service discovery and internal DNS.
- Troubleshooting pod health, application connectivity, and database issues.
- Exposing local Kubernetes Services using port forwarding.
- Automating Kubernetes manifest validation through CI pipelines.
- Integrating Trivy for container image vulnerability scanning.
- Generating and archiving vulnerability reports.
- Understanding CI/CD workflow automation using Jenkins and GitHub Actions.

## Future Enhancements

The following are planned improvements and are not part of the current implementation:

- Build and publish custom Docker images through CI/CD.
- Implement automated deployment to the local Kubernetes cluster through Jenkins.
- Manage infrastructure using Terraform.
- Add monitoring and dashboards using Prometheus and Grafana.
- Introduce centralized application logging.
- Package Kubernetes resources using Helm.
- Explore deployment on AWS EKS.
- Implement and test security-gate policies for vulnerability thresholds.

## Upstream Project and Credits

This project is based on the original K8s Voting App by N4si / CloudChamp:

- Original repository: https://github.com/N4si/K8s-voting-app
- Original tutorial: https://youtu.be/pTmIoKUeU-A

The frontend and API application code and their published container images are provided by the upstream project. This repository focuses on the Kubernetes configuration adaptation, local Minikube deployment, MongoDB StatefulSet and replica-set configuration, persistent storage, service connectivity, CI/CD integration, security scanning, and troubleshooting.

This repository documents an independent hands-on DevOps implementation and adaptation for local Kubernetes practice. Credit for the original application belongs to its original authors and contributors.

## Project Environment

- **Project type:** Hands-on DevOps / Kubernetes portfolio project.
- **Deployment environment:** Local Minikube cluster.
- **Kubernetes namespace:** cloudchamp.
- **Cloud deployment:** AWS EKS deployment is not included in this implementation.
- **Application source code:** Provided by the upstream project.
- **CI/CD:** Jenkins and GitHub Actions.
- **Security scanning:** Trivy.
- **Manifest validation:** Kubeconform.
