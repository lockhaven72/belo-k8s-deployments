# Blue-Green Deployment Laboratory

Quick guide to deploy and run the blue-green deployment demonstration.

## Architecture

```
┌─────────────────────────────────────────┐
│            Minikube Cluster             │
│                                         │
│  Internet ──► Ingress ──► Services      │
│               (demo.local)              │
│                   │                     │
│                   ▼                     │
│              ┌─────────┐                │
│              │ Traffic │                │
│              │ Switch  │                │
│              └─────────┘                │
│                   │                     │
│          ┌────────┴────────┐            │
│          ▼                 ▼            │
│    ┌──────────┐      ┌──────────┐       │
│    │   BLUE   │      │  GREEN   │       │
│    │ Version  │      │ Version  │       │
│    │  :80     │      │   :80    │       │
│    └──────────┘      └──────────┘       │
└─────────────────────────────────────────┘

Blue-Green Strategy:
• Two identical environments (Blue/Green)
• Instant traffic switching via Ingress
• Zero downtime deployments
```

## Prerequisites

- Minikube running
- kubectl configured
- Python 3.x with pip

## Setup

### 1. Start Minikube
```bash
minikube start
minikube addons enable ingress
```

### 2. Install Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure Hosts
```bash
echo "$(minikube ip) demo.local blue.demo.local green.demo.local" | sudo tee -a /etc/hosts
```

## Deploy Blue-Green Laboratory

### 1. Deploy All Manifests
```bash
kubectl create namespace blue-green
kubens blue-green
kubectl apply -f k8s/blue-green/
```

### 2. Start Minikube Tunnel
```bash
minikube tunnel
```

## Run Laboratory

### Load Test During Blue-Green Switch
```bash
# Terminal 1: Start load test
locust -f load-tests/locust-monitor.py --host=http://demo.local -u 20 -r 5 --headless

# Terminal 2: Execute switch from blue to green
kubectl patch ingress demo-ingress -n blue-green --type='merge' -p='{"spec":{"rules":[{"host":"demo.local","http":{"paths":[{"path":"/","pathType":"Prefix","backend":{"service":{"name":"demo-green","port":{"number":80}}}}]}}]}}'
```

## Cleanup

```bash
kubectl delete namespace blue-green
sudo sed -i '' '/demo.local/d' /etc/hosts
```

## Conclusions

* Very small connection disruption after switching
```
Response from BLUE version


Type     Name                    # reqs      # fails |    Avg     Min     Max    Med |   req/s  failures/s
--------|----------------------|-------|-------------|-------|-------|-------|-------|--------|-----------
GET      /                           51     0(0.00%) |   2567       1    8031      8 |    2.80        0.00
--------|----------------------|-------|-------------|-------|-------|-------|-------|--------|-----------
         Aggregated                  51     0(0.00%) |   2567       1    8031      8 |    2.80        0.00


Type     Name                    # reqs      # fails |    Avg     Min     Max    Med |   req/s  failures/s
--------|----------------------|-------|-------------|-------|-------|-------|-------|--------|-----------
GET      /                           52     1(1.92%) |   2517       1    8031      8 |    2.80        0.00
--------|----------------------|-------|-------------|-------|-------|-------|-------|--------|-----------
         Aggregated                  52     1(1.92%) |   2517       1    8031      8 |    2.80        0.00

Response from GREEN version
```