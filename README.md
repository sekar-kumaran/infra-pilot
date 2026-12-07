# InfraPilot v3.0.0 — DevOps Control Plane + TaskPulse 3-Microservice Demo App

## Architecture
- **InfraPilot Control Plane (`infrapilot/`)**: Production FastAPI backend with PBKDF2 + JWT auth (`admin` / `admin` requiring first-boot password change), Super Admin RBAC, real DevOps File System CRUD Engine (`workspace.py`), and real executors for **Docker**, **Nagios**, **Ansible**, and **Terraform**.
- **TaskPulse Demo Application (`demo_taskpulse_app/`)**: Separate **Frontend (`:5101`)**, **Backend API (`:5102`)**, and **Database (`:5103`)** microservices with `docker-compose.yml`, 3 `Dockerfile`s, `nagios/conf.d/*.cfg`, `ansible/playbooks/*.yml`, and native Docker-provider Terraform configuration.

## TaskPulse Terraform Deployment

The Terraform configuration builds the three service images locally, stores the SQLite database in a Docker volume, and binds service ports to loopback. From `demo_taskpulse_app/terraform/`:

```bash
terraform init
terraform validate
terraform plan
# Review the plan before applying.
terraform apply
```

The legacy InfraPilot simulator state is archived as `terraform.tfstate.legacy.json`; native Terraform starts with a fresh state. If these Docker resources already exist, import or otherwise reconcile them before applying. Terraform state and its working directory are ignored to avoid committing deployment state.

## Quick Start for College Project Demo
1. Install dependencies:
   ```bash
   pip install -e ./infrapilot
   ```
2. Run the 10-stage automated live verification suite:
   ```bash
   python3 infrapilot/scripts/e2e_college_demo_test.py
   ```
3. Launch all 3 TaskPulse microservices + InfraPilot Control Plane together:
   ```bash
   ./START_DEMO.sh
   ```
4. Open **http://127.0.0.1:8000/** (InfraPilot Control Plane — login `admin` / `admin`, set a new password, and connect `./demo_taskpulse_app`) and **http://127.0.0.1:5101/** (TaskPulse Todo & Meeting App).
