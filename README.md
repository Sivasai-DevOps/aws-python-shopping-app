# CloudCart – Python Shopping Application on AWS EKS

A portfolio/demo shopping application using Python Flask, Docker, Jenkins,
Terraform, Amazon ECR and Amazon EKS.

> Demo scope: product catalogue, browser-session cart and simulated checkout.
> No real payment processing, customer accounts, order persistence or production
> database is implemented. Do not collect real customer data with this demo.

## Architecture

GitHub → Jenkins → Pytest → Trivy → Docker → Amazon ECR → Amazon EKS.
Terraform provisions a VPC, EKS managed node group and ECR repository.

## Run locally

Requires Python 3.12.

```bash
python3 -m venv .venv
source .venv/bin/activate
# Windows: .venv\\Scripts\\activate
pip install -r requirements-dev.txt
pytest -q
python app.py
```

Open http://localhost:5000.

## Run with Docker

```bash
docker build -t cloudcart:local .
docker run --rm -p 5000:5000 -e SECRET_KEY='local-only-secret' cloudcart:local
```

## Provision AWS

Prerequisites: AWS CLI configured, Terraform >= 1.6, and permissions for VPC,
EKS, IAM and ECR. EKS nodes and NAT Gateway incur ongoing charges.

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
terraform init
terraform fmt
terraform validate
terraform plan
terraform apply
```

The default region is ap-south-1 and cluster name is cloudcart-eks.
Verify the configured Kubernetes version is available in that region before apply.

```bash
aws eks update-kubeconfig --region ap-south-1 --name cloudcart-eks
kubectl get nodes
```

## Create the application Secret

Do not commit real secrets or populated Kubernetes Secret manifests.

```bash
kubectl create namespace cloudcart
kubectl create secret generic cloudcart-secret --namespace cloudcart \
  --from-literal=secret-key="$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')"
```

## Jenkins prerequisites

Use an agent with Python 3, Docker, AWS CLI, kubectl and Trivy.
Attach an IAM role or approved credentials provider to the agent. The identity
needs ECR push permissions and EKS access/RBAC permissions to deploy in `cloudcart`.
Create a Jenkins Pipeline job pointing to this Git repository.

Update Jenkinsfile region, ECR repository and cluster name if you change Terraform
defaults. The pipeline expects the `cloudcart-secret` Kubernetes Secret to exist.

## Manual deploy alternative

Build and push an image to the ECR repository URL from Terraform output, then
replace `REPLACE_WITH_ECR_IMAGE` in `k8s/deployment.yaml` with the full image URI.

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl rollout status deployment/cloudcart -n cloudcart
kubectl get svc -n cloudcart
```

The LoadBalancer Service provisions an AWS load balancer. Wait for its external
hostname, then open it in a browser. This demo uses HTTP; add TLS before production.

## Cleanup

```bash
kubectl delete namespace cloudcart
cd terraform
terraform destroy
```

Verify separately created AWS resources are removed to avoid ongoing charges.
