# Canary Deployment Laboratory

Quick guide to deploy and run the canary deployment demonstration.

## Architecture

```
┌─────────────────────────────────────────┐
│            Minikube Cluster             │
│                                         │
│  Internet ──► Ingress ──► Services      │
│              (canary.local)             │
│                   │                     │
│                   ▼                     │
│              ┌─────────┐                │
│              │ Traffic │                │
│              │ Split   │                │
│              └─────────┘                │
│                   │                     │
│          ┌────────┴────────┐            │
│          ▼ 80%             ▼ 20%        │
│    ┌──────────┐      ┌──────────┐       │
│    │  STABLE  │      │  CANARY  │       │
│    │  (Blue)  │      │ (Green)  │       │
│    │  :80     │      │   :80    │       │
│    └──────────┘      └──────────┘       │
└─────────────────────────────────────────┘

Canary Strategy:
• Gradual traffic shifting (20% → 50% → 100%)
• Risk mitigation through progressive rollout
• Real-time monitoring during deployment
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
echo "$(minikube ip) canary.local" | sudo tee -a /etc/hosts
```

## Deploy Canary Laboratory

### 1. Deploy All Manifests
```bash
kubectl create namespace canary
kubens canary
kubectl apply -f k8s/canary/
```

### 2. Start Minikube Tunnel
```bash
minikube tunnel
```

## Run Laboratory

### Test Initial 20% Canary Traffic
```bash
# Start load test to observe traffic distribution
locust -f load-tests/locust-canary.py --host=http://localhost -u 50 -r 10 -t 2m --headless
```

### Increase Canary to 50%
```bash
# Terminal 1: Monitor traffic distribution
locust -f load-tests/locust-canary.py --host=http://localhost -u 30 -r 5 --headless

# Terminal 2: Increase canary weight
kubectl patch ingress demo-ingress-canary -n canary -p='{"metadata":{"annotations":{"nginx.ingress.kubernetes.io/canary-weight":"50"}}}'
```

### Promote Canary to 100%
```bash
# Remove canary annotation to promote to full traffic
kubectl patch ingress demo-ingress-canary -n canary -p='{"metadata":{"annotations":{"nginx.ingress.kubernetes.io/canary":"false"}}}'

# Scale down stable version
kubectl scale deployment app-blue --replicas=0 -n canary
```

### Rollback (if needed)
```bash
# Scale up stable version
kubectl scale deployment app-blue --replicas=2 -n canary

# Reset canary to 20%
kubectl patch ingress demo-ingress-canary -n canary -p='{"metadata":{"annotations":{"nginx.ingress.kubernetes.io/canary":"true","nginx.ingress.kubernetes.io/canary-weight":"20"}}}'
```

## Cleanup

```bash
kubectl delete namespace canary
sudo sed -i '' '/canary.local/d' /etc/hosts
```