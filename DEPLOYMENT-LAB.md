# Kubernetes Deployment Strategies Laboratory

Complete guide for Blue-Green and Canary deployment demonstrations.

## Architecture Overview

### Blue-Green Deployment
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
```

### Canary Deployment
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
echo "$(minikube ip) demo.local blue.demo.local green.demo.local canary.local" | sudo tee -a /etc/hosts
```

### 4. Start Minikube Tunnel
```bash
minikube tunnel
```

## Blue-Green Deployment Laboratory

### Deploy Blue-Green Environment
```bash
kubectl apply -f k8s/blue-green/
```

### Run Blue-Green Switch Demo
```bash
# Terminal 1: Start load test
locust -f load-tests/locust-bluegreen.py --host=http://localhost -u 20 -r 5 --headless

# Terminal 2: Execute switch from blue to green
kubectl patch ingress demo-ingress -n blue-green --type='merge' -p='{"spec":{"rules":[{"host":"demo.local","http":{"paths":[{"path":"/","pathType":"Prefix","backend":{"service":{"name":"demo-green","port":{"number":80}}}}]}}]}}'
```

### Cleanup Blue-Green
```bash
kubectl delete namespace blue-green
```

## Canary Deployment Laboratory

### Deploy Canary Environment
```bash
kubectl apply -f k8s/canary/
```

### Test Initial 20% Canary Traffic
```bash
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
kubectl patch ingress demo-ingress-canary -n canary -p='{"metadata":{"annotations":{"nginx.ingress.kubernetes.io/canary":"false"}}}'
kubectl scale deployment app-blue --replicas=0 -n canary
```

### Cleanup Canary
```bash
kubectl delete namespace canary
```

## Complete Cleanup

```bash
kubectl delete namespace blue-green canary
sudo sed -i '' '/demo.local/d' /etc/hosts
sudo sed -i '' '/canary.local/d' /etc/hosts
```

## Key Concepts

**Blue-Green:**
- Instant traffic switching
- Zero downtime deployments
- Full environment switching

**Canary:**
- Gradual traffic shifting (20% → 50% → 100%)
- Risk mitigation through progressive rollout
- Real-time monitoring during deployment