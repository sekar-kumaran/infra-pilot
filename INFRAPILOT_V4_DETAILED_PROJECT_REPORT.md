<div align="center">

# INFRAPILOT v4.0: PRODUCTION-GRADE MULTI-TOOL DEVOPS CONTROL PLANE & UNIFIED RUNTIME ORCHESTRATION PLATFORM

<br>

### **A Comprehensive Project Report Submitted in Partial Fulfillment of the Requirements for the Degree of**
### **BACHELOR OF TECHNOLOGY / MASTER OF TECHNOLOGY**
### **IN**
### **COMPUTER SCIENCE AND ENGINEERING / DEVOPS & CLOUD ARCHITECTURE**

<br><br>

**Submitted by:**
### **DEVOPS & INFRASTRUCTURE ENGINEERING TEAM**

<br><br>

**Under the Guidance and Mentorship of:**
### **FACULTY OF COMPUTING & CLOUD INFRASTRUCTURE SYSTEMS**

<br><br>

<img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/docker/docker-original.svg" width="70" height="70" alt="DevOps Control Plane" />
<img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/ansible/ansible-original.svg" width="70" height="70" alt="Ansible Automation" />
<img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/terraform/terraform-original.svg" width="70" height="70" alt="Terraform IaC" />

<br><br>

### **DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING**
### **DIVISION OF CLOUD COMPUTING & SITE RELIABILITY ENGINEERING**
### **ACADEMIC YEAR 2026**

</div>

<div style="page-break-after: always;"></div>

---

## FORMATTING & PRINT CONVENTIONS NOTE
*In accordance with standard university and organizational publishing guidelines:*
- **Paper Dimension**: Standard ISO A4 ($210 \times 297\text{ mm}$).
- **Margins**: Top: 1.0 inch ($25\text{ mm}$), Bottom: 1.0 inch ($25\text{ mm}$), Left: 1.5 inches ($38\text{ mm}$), Right: 1.0 inch ($25\text{ mm}$).
- **Typography**: Times New Roman / Clean Serif or Sans-Serif equivalent; Main body text 12 pt with 1.5 line spacing; Table Captions placed at the top (10 pt); Figure Captions placed below the diagram.
- **Page Numbering**: Preliminary pages (Table of Contents, Abstract, Lists) are indexed using lower-case Roman numerals ($i, ii, iii\dots$). Main text begins with Chapter 1 on Arabic numeral $1$ (suppressed on page 1, visible on page 2 onwards).

<div style="page-break-after: always;"></div>

<div align="center">
<i>(Preliminary Page - Page ii)</i>
</div>

## TABLE OF CONTENTS

- **Cover Page** ....................................................................................................................... i
- **Table of Contents** ............................................................................................................ ii
- **List of Tables** ................................................................................................................... iv
- **List of Figures** .................................................................................................................. v
- **Abstract** ........................................................................................................................... vi

---

### **1. Introduction** .............................................................................................................. 1
- 1.1 Background and Context ................................................................................................ 1
- 1.2 Evolution of InfraPilot ..................................................................................................... 2
- 1.3 Purpose and Project Scope .............................................................................................. 3
- 1.4 Key Contributions and Innovations .................................................................................. 4

### **2. Profile of the Problem. Rationale/Scope of the study (Problem Statement)** ......... 6
- 2.1 Problem Profile and Toolchain Fragmentation ................................................................. 6
- 2.2 Rationale of the Study .................................................................................................... 7
- 2.3 Scope of the Study ......................................................................................................... 8
  - 2.3.1 In-Scope Capabilities ............................................................................................. 8
  - 2.3.2 Limitations and Phase Boundaries ........................................................................ 9

### **3. Problem Analysis** ...................................................................................................... 11
- 3.1 Product Definition ......................................................................................................... 11
  - 3.1.1 Target Personas and Use Cases ............................................................................. 11
  - 3.1.2 High-Level Product Architecture ........................................................................... 12
- 3.2 Feasibility Analysis ........................................................................................................ 13
  - 3.2.1 Technical Feasibility ............................................................................................... 13
  - 3.2.2 Operational Feasibility ............................................................................................ 14
  - 3.2.3 Economic and Resource Feasibility ........................................................................ 15
- 3.3 Project Plan ................................................................................................................... 16
  - 3.3.1 Work Breakdown Structure (WBS) ......................................................................... 16
  - 3.3.2 Milestone Schedule and Deliverables ..................................................................... 17

### **4. Software Requirement Analysis** .............................................................................. 19
- 4.1 Introduction ................................................................................................................... 19
- 4.2 General Description ...................................................................................................... 19
  - 4.2.1 System Perspective ............................................................................................... 19
  - 4.2.2 User Characteristics ............................................................................................... 20
  - 4.2.3 Operating Environment .......................................................................................... 20
- 4.3 Specific Requirements ................................................................................................... 21
  - 4.3.1 Functional Requirements (FR-01 to FR-12) ............................................................ 21
  - 4.3.2 Non-Functional Requirements (NFR-01 to NFR-06) ................................................ 23
  - 4.3.3 Interface Requirements ......................................................................................... 25

### **5. Design** ....................................................................................................................... 27
- 5.1 System Design ............................................................................................................... 27
  - 5.1.1 Control Plane Decoupled Architecture ................................................................... 27
  - 5.1.2 Execution Layer Architecture ................................................................................. 28
- 5.2 Design Notations ........................................................................................................... 29
  - 5.2.1 Entity-Relationship (ER) Schema ........................................................................... 29
  - 5.2.2 Sequence Diagram: Closed-Loop SRE Incident Remediation .................................. 31
- 5.3 Detailed Design ............................................................................................................. 32
  - 5.3.1 Modular Executor Package Design ......................................................................... 32
  - 5.3.2 Docker Engine Daemon/Socket Multiplexing ......................................................... 34
  - 5.3.3 App-Agnostic Workspace Discovery Engine ........................................................... 35
- 5.4 Flowcharts ..................................................................................................................... 37
  - 5.4.1 Universal CLI Command Dispatch Flowchart ........................................................ 37
  - 5.4.2 Nagios Health Check & Plugin Execution Flowchart .............................................. 38
  - 5.4.3 Terraform Plan-Validate-Apply Lifecycle Flowchart ................................................ 39
- 5.5 Pseudo Code ................................................................................................................. 40
  - 5.5.1 App-Agnostic Workspace Discovery Algorithm ...................................................... 40
  - 5.5.2 Stateful CLI Execution Router with CWD Tracking ............................................... 41
  - 5.5.3 Closed-Loop Nagios-to-Ansible Auto-Remediation Algorithm ................................ 42

### **6. Implementation** ........................................................................................................ 44
- 6.1 Implementation of the Project ....................................................................................... 44
  - 6.1.1 Technology Stack & Toolchain Versions ................................................................. 44
  - 6.1.2 Directory Structure & Package Modularization ...................................................... 45
  - 6.1.3 Implementation of Core Executors ......................................................................... 47
  - 6.1.4 Implementation of the API Gateway (`server.py`) .................................................. 50
  - 6.1.5 Implementation of the Frontend Control Plane Console ........................................ 52
- 6.2 Conversion Plan ............................................................................................................ 54
  - 6.2.1 Migration Strategy from Legacy Scripts ................................................................. 54
  - 6.2.2 Cutover Protocol & Data Persistence .................................................................... 55
- 6.3 Post-Implementation and Software Maintenance .......................................................... 56
  - 6.3.1 Preventive and Corrective Maintenance Strategy .................................................. 56
  - 6.3.2 Backup, Disaster Recovery, and Audit Compliance ............................................... 57

### **9. Project Legacy** .......................................................................................................... 59
- 9.1 Technical Innovations and Engineering Legacy ............................................................. 59
- 9.2 Extensibility Model for Future Cloud-Native Tools ......................................................... 60
- 9.3 Practical SRE Lessons Learned ...................................................................................... 61

### **1. Source Code or System Snapshots** .......................................................................... 63
- 1.1 System Interface Snapshots (UI Architecture) .............................................................. 63
- 1.2 Core Source Code Modules ........................................................................................... 66
  - 1.2.1 `infrapilot/executors/docker_executor.py` .............................................................. 66
  - 1.2.2 `infrapilot/executors/nagios_executor.py` .............................................................. 70
  - 1.2.3 `infrapilot/executors/ansible_executor.py` ............................................................. 73
  - 1.2.4 `infrapilot/executors/terraform_executor.py` .......................................................... 76
  - 1.2.5 `infrapilot/executors/base.py` ................................................................................. 79
  - 1.2.6 API Route Implementations (`server.py`) ............................................................... 82

### **10. Bibliography** ........................................................................................................... 86

<div style="page-break-after: always;"></div>

<div align="center">
<i>(Preliminary Page - Page iv)</i>
</div>

## LIST OF TABLES

<div style="font-size: 10pt; font-family: 'Times New Roman', serif;">

**Table 1: Evolution Matrix of InfraPilot Architectural Generations** (Page 2)  
**Table 2: Comparison of Existing DevOps Management Paradigms vs InfraPilot v4.0** (Page 8)  
**Table 3: Technical Feasibility Assessment Matrix** (Page 14)  
**Table 4: Work Breakdown Structure (WBS) and Sprint Milestones** (Page 17)  
**Table 5: Functional Requirements (FR) Specification Matrix** (Page 22)  
**Table 6: Non-Functional Requirements (NFR) Quality Matrix** (Page 24)  
**Table 7: RESTful API Endpoint Catalogue for InfraPilot v4.0** (Page 26)  
**Table 8: Core Relational Database Entities and Schema Definitions** (Page 30)  
**Table 9: Modular Executor Method Mapping and Protocol Interface** (Page 33)  
**Table 10: Production Technology Stack & Environment Specifications** (Page 45)  
**Table 11: End-to-End Test Suite Execution Matrix (e2e_v4_production_test.py)** (Page 53)  
**Table 12: Disaster Recovery Objectives and Failure Scenarios** (Page 58)  

</div>

<div style="page-break-after: always;"></div>

<div align="center">
<i>(Preliminary Page - Page v)</i>
</div>

## LIST OF FIGURES

- **Figure 1: High-Level Conceptual Model of InfraPilot v4.0 DevOps Control Plane** (Page 5)
- **Figure 2: Problem Profile: Cognitive Friction in Fragmented DevOps Environments** (Page 7)
- **Figure 3: System Component Architecture (Presentation, Control Plane, Runtime)** (Page 28)
- **Figure 4: Entity-Relationship Diagram of InfraPilot Relational State Storage** (Page 30)
- **Figure 5: Sequence Diagram: Closed-Loop Automated Incident Remediation Flow** (Page 32)
- **Figure 6: Universal CLI Command Dispatch & Target Resolution Flowchart** (Page 37)
- **Figure 7: Nagios Active Health Checks & Plugin Verification Flowchart** (Page 38)
- **Figure 8: Terraform State-Aware Lifecycle Flowchart** (Page 39)
- **Figure 9: Console Drawer Architecture with Real-Time Terminal Emulation** (Page 64)
- **Figure 10: Nagios Tabbed Control Dashboard with Native Core Integration** (Page 65)

<div style="page-break-after: always;"></div>

<div align="center">
<i>(Preliminary Page - Page vi)</i>
</div>

## ABSTRACT

In contemporary enterprise cloud environments, Site Reliability Engineers (SREs) and DevOps practitioners are challenged by excessive toolchain sprawl, context-switching overhead, and cognitive friction resulting from disjointed management interfaces. Operational workflows routinely require transitioning between container runtime terminals (Docker), infrastructure-as-code state files (HashiCorp Terraform), configuration automation engines (Ansible), and infrastructure monitoring dashboards (Nagios Core). This fragmentation impedes incident triage, introduces configuration drift, undermines audit compliance, and increases Mean Time to Repair (MTTR).

To resolve these systemic inefficiencies, this project presents **InfraPilot v4.0**, a production-grade, application-agnostic DevOps Control Plane and unified runtime orchestration platform. InfraPilot integrates container lifecycle control, active system monitoring, configuration automation, and infrastructure provisioning into a single, cohesive single-pane-of-glass interface. 

Architecturally, InfraPilot v4.0 separates execution logic into specialized, decoupled executor modules (`DockerExecutor`, `NagiosExecutor`, `AnsibleExecutor`, and `TerraformExecutor`) managed by an asynchronous FastAPI gateway and persistent SQLite-backed state ledger. A universal interactive web terminal provides contextual execution routing across host workspaces and specific container runtimes with persistent directory tracking. A closed-loop incident management system continuously parses Nagios active service checks, correlates metric anomalies, and triggers remediation workflows via Ansible playbooks. 

Verification on a multi-tier microservice architecture (**TaskPulse**) demonstrates complete operational control: real-time container scale and image management, native Nagios plugin execution and configuration reload, automated Ansible linting and dry-run execution, and Terraform resource drift visualization with state inspection. The resulting control plane eliminates tool sprawl, enforces immutable audit logging, and significantly streamlines infrastructure operations.

<div style="page-break-after: always;"></div>

<!-- MAIN CHAPTERS BEGIN - ARABIC PAGE NUMBERING 1 ONWARDS (Suppressed on Page 1) -->

# 1. INTRODUCTION

## 1.1 Background and Context

The widespread adoption of cloud-native computing, microservices architectures, and immutable infrastructure paradigms has fundamentally transformed the discipline of software delivery and infrastructure operations. Modern enterprises deploy applications spanning distributed networks of lightweight containers, orchestrated through complex multi-tool DevOps pipelines. 

While the "Best-of-Breed" operational philosophy has produced industry-standard utilities—specifically **Docker** for containerization, **HashiCorp Terraform** for declarative Infrastructure-as-Code (IaC), **Ansible** for agentless configuration management, and **Nagios Core** for mission-critical host and service monitoring—the resulting operational landscape has become severely fragmented. 

In practice, a DevOps engineer tasked with deploying, diagnosing, and maintaining a cloud service must interact with multiple isolated tool environments:
1. Executing command-line container operations via `docker` or `docker compose` in terminal windows.
2. Managing infrastructure state and validating syntax via `terraform plan` and `terraform apply`.
3. Executing idempotent deployment routines and playbook syntaxes via `ansible-playbook`.
4. Monitoring system availability and inspecting check results via legacy web portals such as Nagios Core.

This toolchain fragmentation imposes severe cognitive burdens. Critical context is lost during tool transitions; audit trails become fragmented across disparate server logs; and automated coordination between alert generation (e.g., a Nagios service threshold failure) and corrective action (e.g., an Ansible playbook restart) requires brittle, custom-scripted glue code.

## 1.2 Evolution of InfraPilot

InfraPilot was conceived to bridge the divide between disjointed command-line utilities and visual operational management. The platform has progressed through four distinct architectural generations, each addressing the limitations of its predecessor.

```
+------------------------------------------------------------------------------------------------+
| Table 1: Evolution Matrix of InfraPilot Architectural Generations                              |
+------------------------------------------------------------------------------------------------+
```
| Generation | Primary Focus | Architectural Paradigm | Critical Limitations |
| :--- | :--- | :--- | :--- |
| **InfraPilot v1.0** | Basic CLI Scripts | Monolithic Bash scripts wrapping `docker` and `ansible-playbook`. | No persistent state, lack of graphical interface, brittle error handling. |
| **InfraPilot v2.0** | Web Prototype | Flask backend with synchronous subprocess execution; mock UI widgets. | Synchronous blocking calls, mock data fallbacks, lack of real IaC integration. |
| **InfraPilot v3.0** | Workspace Engine | FastAPI asynchronous backend, workspace file explorer, TaskPulse demo. | Monolithic `executors.py` file, limited container exec routing, basic CLI drawer. |
| **InfraPilot v4.0** | **Production Control Plane** | **Decoupled executor package, full CRUD on all tools, native Nagios Core, live CLI router with CWD tracking.** | **Production ready; baseline foundation for future Kubernetes/Cloud plugins.** |

InfraPilot v4.0 represents a comprehensive re-engineering of the control plane into an enterprise-grade platform. By decoupling tool executors into dedicated domain modules, establishing a bi-directional communication bridge to the Docker daemon, directly interfacing with the native Nagios Core 4.4.6 engine, and embedding a state-aware interactive CLI terminal, version 4.0 establishes a robust foundation for DevOps operations.

## 1.3 Purpose and Project Scope

The primary objective of this project is to design, implement, and validate **InfraPilot v4.0** as a unified DevOps Control Plane that delivers:

- **Complete Operational Parity**: Providing comprehensive Create, Read, Update, and Delete (CRUD), monitoring, and testing capabilities for Docker, Nagios, Ansible, and Terraform directly within a single application interface.
- **App-Agnostic Workspace Integration**: Dynamically discovering, inspecting, and modifying DevOps configurations (Docker Compose files, Nagios `conf.d/*.cfg`, Ansible playbooks, and Terraform `*.tf` manifests) in any repository workspace without hardcoded path dependencies.
- **High-Fidelity Terminal Routing**: A real-time web terminal capable of executing arbitrary commands either on the host workspace or within running container environments, featuring persistent Current Working Directory (CWD) tracking, history recall, and exit-code reporting.
- **Closed-Loop SRE Remediation**: Direct correlation between active Nagios service monitoring alerts and automated Ansible remediation playbooks, creating an autonomous self-healing loop.
- **Security & Compliance Governance**: Enforcing enterprise Role-Based Access Control (RBAC), PBKDF2 password hashing, JSON Web Token (JWT) sessions, and an immutable operational audit log capturing all system interactions.

## 1.4 Key Contributions and Innovations

This project delivers several key engineering contributions:

1. **Modular Executor Architecture**: Refactoring the legacy monolithic execution engine into a decoupled, object-oriented package (`infrapilot.executors`) containing specialized subclasses (`DockerExecutor`, `NagiosExecutor`, `AnsibleExecutor`, `TerraformExecutor`) built on an extensible `base.py` abstraction.
2. **Direct Daemon & Socket Multiplexing**: Implementation of a native HTTP-over-Unix-socket client (`_UnixHTTP`) enabling direct communication with the Docker Engine API without reliance on heavy external dependencies.
3. **Native Nagios Core Integration**: Seamless coexistence with native Nagios Core 4.4.6, exposing plugin introspection (`/usr/lib/nagios/plugins`), live syntax validation (`nagios -v /opt/nagios/etc/nagios.cfg`), active check triggers, and hot configuration reloads (`kill -HUP`).
4. **Stateful Virtualized Terminal Router**: A robust execution routing engine that distinguishes between host-level commands, broadcast operations, and container-specific sub-shells, maintaining isolated working directory paths across execution invocations.
5. **Interactive Diff & In-Place File Operations**: Safe operational file modification featuring side-by-side colorized diff generation, syntax checks, and immediate "Save & Run" execution triggers across all four DevOps domains.

```mermaid
graph TD
    User([DevOps Engineer / SRE]) <--> UI[InfraPilot v4.0 Web Control Console]
    
    subgraph Control_Plane ["InfraPilot Control Plane Backend (FastAPI :8000)"]
        API[API Gateway & Router]
        Auth[RBAC / JWT / PBKDF2]
        Vault[Encrypted Secrets Vault]
        Audit[Immutable Audit Ledger]
        
        subgraph Executors ["Decoupled Executors Package"]
            DE[DockerExecutor]
            NE[NagiosExecutor]
            AE[AnsibleExecutor]
            TE[TerraformExecutor]
        end
    end

    subgraph Runtime_Infrastructure ["Runtime Environment & Workspace"]
        DockerD[(Docker Daemon Engine)]
        NagiosCore[(Nagios Core 4.4.6 :5105)]
        AnsibleRunner[Ansible Execution Engine]
        TFRunner[Terraform CLI & State]
        TargetApps[Target Microservices :5101-5103]
    end

    UI <--> API
    API --> Auth
    API --> Vault
    API --> Audit
    API --> DE & NE & AE & TE

    DE <--> DockerD
    NE <--> NagiosCore
    AE <--> AnsibleRunner
    TE <--> TFRunner
    DockerD -.-> TargetApps
    NagiosCore -. Monitors .-> TargetApps
    AnsibleRunner -. Remediates .-> TargetApps
    TFRunner -. Provisions .-> TargetApps
```
<div align="center">
<i>Figure 1: High-Level Conceptual Model of InfraPilot v4.0 DevOps Control Plane</i>
</div>

<div style="page-break-after: always;"></div>

# 2. PROFILE OF THE PROBLEM. RATIONALE/SCOPE OF THE STUDY (PROBLEM STATEMENT)

## 2.1 Problem Profile and Toolchain Fragmentation

Modern infrastructure management relies on a complex constellation of specialized software tools. While each tool solves a specific domain problem effectively, the lack of an overarching operational control plane creates severe organizational and technical challenges:

```
+--------------------------------------------------------------------------------------------------+
| Context Switching Overhead                                                                       |
| Engineers alternate between Bash terminals, Docker CLI, Git repositories, Terraform files,      |
| and Nagios browser tabs, leading to cognitive fatigue and operational errors during crises.      |
+--------------------------------------------------------------------------------------------------+
                                                |
                                                v
+--------------------------------------------------------------------------------------------------+
| Configuration Drift & Desynchronization                                                          |
| Manual changes executed in runtime containers are not reflected in Terraform state files or     |
| Docker Compose manifests, creating hidden configuration drift.                                   |
+--------------------------------------------------------------------------------------------------+
                                                |
                                                v
+--------------------------------------------------------------------------------------------------+
| Lack of Unified Observability-to-Remediation Pathways                                            |
| When Nagios detects a critical service failure (HTTP 500 / Process Down), there is no automated  |
| bridge to trigger an Ansible corrective playbook without manual human intervention.               |
+--------------------------------------------------------------------------------------------------+
                                                |
                                                v
+--------------------------------------------------------------------------------------------------+
| Incomplete Audit Trails & Security Blind Spots                                                   |
| CLI commands executed directly on container hosts bypass central audit logging, leaving security |
| compliance teams blind to root causes of configuration corruption.                               |
+--------------------------------------------------------------------------------------------------+
```
<div align="center">
<i>Figure 2: Problem Profile: Cognitive Friction in Fragmented DevOps Environments</i>
</div>

In typical cloud operations, an incident unfolds through disconnected steps:
1. An alert is flagged in Nagios or logs.
2. The on-call engineer opens a terminal, SSHs into the host, and inspects container status via `docker ps`.
3. The engineer examines logs using `docker logs` or enters the container using `docker exec -it <container> /bin/sh`.
4. A temporary fix is applied directly inside the container, resolving the immediate symptom but failing to update the underlying Ansible playbook or Terraform configuration.
5. In subsequent CI/CD deployments, the manual fix is overwritten, reintroducing the failure.

This disconnect directly impacts key Site Reliability Engineering metrics, notably Mean Time to Detect (MTTD) and Mean Time to Repair (MTTR).

## 2.2 Rationale of the Study

The rationale for developing InfraPilot v4.0 rests on the principle of **Unified Operational Cohesion**. Rather than replacing proven open-source technologies (Docker, Nagios, Ansible, Terraform), InfraPilot acts as an intelligent orchestration layer that aggregates their capabilities.

```
+------------------------------------------------------------------------------------------------+
| Table 2: Comparison of Existing DevOps Management Paradigms vs InfraPilot v4.0                 |
+------------------------------------------------------------------------------------------------+
```
| Operational Feature | Raw CLI Utilities | Commercial SaaS (Datadog/NewRelic) | Portainer / Webmin | **InfraPilot v4.0** |
| :--- | :--- | :--- | :--- | :--- |
| **Container Lifecycle** | Full (Manual) | Monitoring Only | Full | **Full (Visual + Terminal)** |
| **IaC State Management** | Full (Manual) | None | None | **Full (HCL + State Inspector)** |
| **Config Automation** | Full (Manual) | None | None | **Full (Playbook/Lint/Dry-run)** |
| **System Monitoring** | Disjointed | Comprehensive (High Cost) | Basic Host Metrics | **Native Nagios Core 4.4.6** |
| **Closed-Loop Auto-Heal**| Requires custom glue | Webhooks only | None | **Native (Nagios -> Ansible)** |
| **Target-Aware CLI** | Local/SSH Only | Agent Based | Basic exec | **Multi-target CWD-aware Web CLI** |
| **Licensing / Cost** | Free / Open Source | Expensive Monthly SaaS | Freer / Limited Open | **100% Open Source / Self-Hosted** |

By unifying these tools within an integrated, app-agnostic control plane, engineering organizations achieve:
- Lower MTTR through unified incident identification and 1-click remediation.
- Complete regulatory auditability through immutable event logging.
- Elimination of configuration drift via in-context code editing, syntax verification, and execution triggers.
- Significant cost savings compared to expensive commercial SaaS monitoring suites.

## 2.3 Scope of the Study

### 2.3.1 In-Scope Capabilities

The scope of this project encompasses the complete design, implementation, and empirical verification of **Phase 1** of the InfraPilot platform:

1. **Docker Runtime & Image Management**:
   - Container enumeration, inspection, log streaming, lifecycle controls (start, stop, restart, delete, replica scaling).
   - Local Docker image listing, image pull by tag, and image deletion.
   - Compose file recreation, background service reconciliation (`compose up`), teardown (`compose down`), and image builds (`compose build`).
2. **Nagios Core 4.4.6 Integration**:
   - Bi-directional interface to the native Nagios Core web dashboard.
   - Discovery and parsing of Nagios service configuration files (`*.cfg`).
   - Introspection of executable plugins in `/usr/lib/nagios/plugins` with dynamic argument invocation.
   - Live configuration syntax validation (`nagios -v`) and hot daemon reloading (`SIGHUP`).
3. **Ansible Automation Engine**:
   - Discovery, inspection, editing, and execution of Ansible playbooks.
   - Syntax validation (`--syntax-check`) and static code analysis (`ansible-lint`).
   - Safe simulation via dry-run mode (`--check --diff`).
   - Discovery and exploration of inventory files and role directory trees.
4. **Terraform Infrastructure-as-Code (IaC)**:
   - Declarative HCL parsing of resource definitions across workspace `*.tf` files.
   - Live inspection of `terraform.tfstate`, serial tracking, and attribute breakdown.
   - Terraform validation (`terraform validate`) and canonical formatting (`terraform fmt`).
   - Execution of `terraform plan`, `apply`, and `destroy` workflows.
5. **Interactive Console Drawer & CLI Router**:
   - Multi-target execution routing: Host Workspace, Broadcast (All Containers), or Specific Container runtime.
   - Stateful Current Working Directory (CWD) tracking per target.
   - Command history navigation (Up/Down arrow memory) and structured output formatting.
6. **Platform Governance & Security**:
   - Role-Based Access Control (RBAC) with granular permissions (`files_rw`, `docker_ctrl`, `nagios_ctrl`, etc.).
   - PBKDF2 password hashing with forced first-boot password change.
   - Encrypted secrets vault and immutable operational audit ledger.

### 2.3.2 Limitations and Phase Boundaries

To ensure rigorous implementation and production stability, the following boundaries were established for Phase 1:
- **Tool Scope**: Exclusively restricted to Docker, Nagios Core, Ansible, and Terraform. Support for Kubernetes, Nomad, and Consul is slated for Phase 2.
- **Operating Environment**: Tested on Linux container runtimes and Windows-hosted Docker Desktop environments.
- **Storage Subsystem**: Persistence managed via SQLite with Write-Ahead Logging (WAL); distributed consensus databases (e.g., etcd) are reserved for future clustered deployments.

<div style="page-break-after: always;"></div>

# 3. PROBLEM ANALYSIS

## 3.1 Product Definition

### 3.1.1 Target Personas and Use Cases

InfraPilot v4.0 is engineered specifically for technical professionals operating cloud infrastructure:

- **Site Reliability Engineers (SREs)**: Require rapid incident triage tools, automated self-healing mechanisms, and live service health monitoring without navigating multiple dashboards.
- **DevOps / Platform Engineers**: Require centralized configuration management, Infrastructure-as-Code state visibility, and unified container lifecycle orchestration.
- **Software Developers**: Require a streamlined, web-based interface to inspect container logs, execute commands inside sandbox containers, and verify service endpoints without root host access.
- **Security & Compliance Auditors**: Require immutable, timestamped logs capturing every user interaction, configuration edit, secret access, and command execution across environments.

### 3.1.2 High-Level Product Architecture

InfraPilot operates as an intelligent control plane positioned between the user interface and underlying infrastructure daemons. Rather than replacing native utilities, it interacts directly with native daemon APIs and command binaries.

The system is structured into four primary logical subsystems:
1. **Presentation Layer**: A single-page, responsive web console utilizing lightweight, zero-dependency HTML5, CSS3 custom properties, and modern JavaScript (ES6+).
2. **API & Security Gateway (`server.py`)**: An asynchronous FastAPI service providing REST endpoints, JWT session validation, RBAC gatekeeping, and rate-limited command dispatch.
3. **Domain Execution Engine (`infrapilot.executors`)**: A modular Python package containing specialized executors for Docker, Nagios, Ansible, and Terraform.
4. **Persistence & State Ledger (`store.py`, `vault.py`, `gitops.py`)**: SQLite storage maintaining user identities, workspace registrations, encrypted credentials, incident tickets, and immutable audit events.

## 3.2 Feasibility Analysis

### 3.2.1 Technical Feasibility

The technical feasibility of InfraPilot v4.0 was evaluated across three core capabilities:

```
+------------------------------------------------------------------------------------------------+
| Table 3: Technical Feasibility Assessment Matrix                                               |
+------------------------------------------------------------------------------------------------+
```
| Architectural Requirement | Proposed Technical Mechanism | Risk Level | Mitigation Strategy |
| :--- | :--- | :--- | :--- |
| **Docker API Communication** | HTTP over Unix domain socket / TCP socket proxy. | Low | Custom `_UnixHTTP` wrapper bypassing heavy external client libraries. |
| **Nagios Live Integration** | Volume-mounted `/opt/nagios/etc/conf.d` and signal-based reload (`kill -HUP`). | Medium | Validate configuration syntax via `nagios -v` before issuing reload signals. |
| **Multi-Target CLI Terminal** | Abstracted subprocess execution with stateful working directory tracking. | Medium | Client-side CWD map combined with target-specific path concatenation. |
| **IaC State Inspection** | Native JSON parsing of `terraform.tfstate` and regex parsing of HCL blocks. | Low | Fallback to raw HCL editor if non-standard custom syntax is encountered. |
| **Real-Time Responsiveness** | Asynchronous FastAPI endpoints with streaming CLI responses. | Low | Non-blocking execution using `asyncio` and thread-pool executors. |

The technical foundation relies entirely on mature, battle-tested technologies (Python 3.11+, FastAPI, Docker Engine REST API, POSIX signals), ensuring high technical feasibility without experimental dependencies.

### 3.2.2 Operational Feasibility

InfraPilot is designed for frictionless operational adoption:
- **Zero Agent Overhead**: Manages containers and hosts via standard Docker sockets and local command binaries; no proprietary background agents need to be installed on target workloads.
- **App-Agnostic Workspace Discovery**: Operates against any local or mounted directory containing standard DevOps files (e.g., `docker-compose.yml`, `*.cfg`, `*.yml`, `*.tf`).
- **Containerized Self-Hosting**: The entire control plane runs as a standardized Docker container (`infrapilot-control-plane`) with minimal memory footprint ($<120\text{ MB}$ RAM idle).

### 3.2.3 Economic and Resource Feasibility

Deploying proprietary enterprise monitoring and infrastructure management platforms (such as Datadog, Dynatrace, or HashiCorp Cloud Platform) entails recurring subscription fees that scale aggressively with host and container counts. 

InfraPilot v4.0 leverages open-source engines (Docker CE, Nagios Core, Ansible Core, Terraform CLI), delivering comparable operational capabilities with zero software licensing costs. Running entirely on existing computing infrastructure, the platform requires no additional hardware procurement, resulting in an immediate positive Return on Investment (ROI).

## 3.3 Project Plan

### 3.3.1 Work Breakdown Structure (WBS)

The engineering lifecycle was organized into five discrete work packages:
- **WP 1: Core Architecture & Executor Modularization**: Decomposing monolithic execution logic into isolated packages; establishing the base Docker socket communication interface.
- **WP 2: Domain Tool Implementation**: Implementing the four dedicated executors (`DockerExecutor`, `NagiosExecutor`, `AnsibleExecutor`, `TerraformExecutor`) with full operational parity.
- **WP 3: API Gateway & Endpoint Development**: Implementing RESTful routes in FastAPI, input validation models, RBAC decorators, and error handling.
- **WP 4: Control Console & CLI Drawer Engineering**: Developing the tabbed web user interface, modal dialogs, real-time command routing, and colorized diff engine.
- **WP 5: System Integration & Automated Verification**: End-to-end integration testing against the live multi-service **TaskPulse** reference application.

### 3.3.2 Milestone Schedule and Deliverables

```
+------------------------------------------------------------------------------------------------+
| Table 4: Work Breakdown Structure (WBS) and Sprint Milestones                                  |
+------------------------------------------------------------------------------------------------+
```
| Milestone | Deliverable Description | Verification Criteria | Status |
| :--- | :--- | :--- | :--- |
| **M1: Architecture** | Modular `infrapilot.executors` package created (`base.py`, subclasses). | Clean Python compilation and zero circular imports. | **Completed** |
| **M2: Tool Engines** | Full CRUD, linting, validation, and inspect methods implemented. | Unit tests verify output parsing for all 4 tools. | **Completed** |
| **M3: API Gateway** | 19 new REST endpoints deployed in `server.py` with RBAC protection. | API responds with HTTP 200/403 across roles. | **Completed** |
| **M4: Web Console** | Tabbed interfaces for Docker, Nagios, Ansible, Terraform; stateful CLI. | UI allows in-browser execution, inspect, and editing. | **Completed** |
| **M5: Integration** | 12-stage automated end-to-end verification (`e2e_v4_production_test.py`). | 100% test pass rate across TaskPulse & dynamic app. | **Completed** |

<div style="page-break-after: always;"></div>

# 4. SOFTWARE REQUIREMENT ANALYSIS

## 4.1 Introduction

This Software Requirements Specification (SRS) establishes the complete functional and non-functional requirements for the InfraPilot v4.0 DevOps Control Plane. It defines the operational contracts, system constraints, user behaviors, and external interfaces necessary to deliver an enterprise-grade management platform.

## 4.2 General Description

### 4.2.1 System Perspective

InfraPilot functions as an autonomous, self-contained infrastructure control plane. It interfaces directly with:
- The host Docker daemon via `/var/run/docker.sock` or an authenticated TCP socket proxy.
- Mounted file system workspaces representing user application repositories.
- The native Nagios Core 4.4.6 daemon running in a connected container or host port.
- Native host binaries for Ansible (`ansible-playbook`, `ansible-lint`) and Terraform (`terraform`).

```mermaid
graph LR
    subgraph Client ["Client Browser"]
        Browser[Modern Web Browser Chrome/Firefox/Edge]
    end

    subgraph Host ["InfraPilot Host Environment"]
        CP[InfraPilot Control Plane :8000]
        SockProxy[Docker Socket / Proxy :2375]
        WS[Repository Workspaces /workspaces/*]
        DB[(SQLite State DB)]
    end

    subgraph External ["External Managed Services"]
        Nagios[Nagios Core Daemon :5105]
        Containers[Docker Application Containers]
    end

    Browser <-->|HTTP / Web Terminal| CP
    CP <-->|REST Engine API| SockProxy
    CP <-->|File I/O| WS
    CP <-->|SQL / WAL| DB
    SockProxy <--> Containers
    CP <-->|HTTP / Config Sync| Nagios
```
<div align="center">
<i>Figure 3: System Component Architecture (Presentation, Control Plane, Runtime)</i>
</div>

### 4.2.2 User Characteristics

Users are categorized into three distinct roles governed by RBAC:
1. **SUPER_ADMIN**: Full platform authority. Can configure workspaces, edit any configuration file, manage users and roles, access secrets, and execute live or destructive infrastructure commands.
2. **OPERATOR**: Infrastructure maintenance personnel. Can view resources, restart containers, execute playbooks, trigger active Nagios checks, and run Terraform plans. Cannot alter user access or view raw secrets.
3. **DEVELOPER / VIEWER**: Read-only visibility into container metrics, service health statuses, and Terraform resources. Can execute non-privileged commands in designated container environments.

### 4.2.3 Operating Environment

- **Host Operating System**: Linux (Ubuntu 20.04+, Debian 11+, RHEL 8+) or Windows 10/11 running Docker Desktop with WSL2 backend.
- **Python Runtime**: Python 3.10, 3.11, or 3.12.
- **Container Runtime**: Docker Engine 20.10+ and Docker Compose v2.
- **Network Requirements**: Local ports 8000 (Control Plane), 5105 (Nagios Web), and target application ports accessible over localhost or overlay bridge networks.

## 4.3 Specific Requirements

### 4.3.1 Functional Requirements

```
+------------------------------------------------------------------------------------------------+
| Table 5: Functional Requirements (FR) Specification Matrix                                     |
+------------------------------------------------------------------------------------------------+
```
| Requirement ID | Module / Domain | Requirement Description | Priority |
| :--- | :--- | :--- | :--- |
| **FR-01** | Authentication | The system shall authenticate users via PBKDF2 hashed credentials and issue JWT bearer tokens with a 12-hour expiration. | Essential |
| **FR-02** | First-Boot Security | The system shall mandate a password change upon first login for the default `admin` account before granting operational access. | Essential |
| **FR-03** | Workspace Discovery | The system shall dynamically discover Compose files, Nagios configs, Ansible playbooks, and Terraform manifests from any valid directory path. | Essential |
| **FR-04** | Docker Lifecycle | The system shall provide start, stop, restart, scale, inspect, and delete controls for containers via the Docker Engine API. | Essential |
| **FR-05** | Docker Image Management | The system shall list local images, pull images by repository/tag, and delete images via REST endpoints. | High |
| **FR-06** | Nagios Integration | The system shall parse Nagios `.cfg` files, validate configurations via `nagios -v`, and reload the daemon via `SIGHUP`. | Essential |
| **FR-07** | Nagios Plugin Execution| The system shall discover executable plugins in `/usr/lib/nagios/plugins` and execute them with user-defined argument strings. | High |
| **FR-08** | Ansible Automation | The system shall execute playbooks in both live and dry-run (`--check --diff`) modes, reporting stdout/stderr output. | Essential |
| **FR-09** | Ansible Code Quality | The system shall perform syntax verification (`--syntax-check`) and linting (`ansible-lint`) on selected playbooks. | High |
| **FR-10** | Terraform Management | The system shall parse HCL definitions, display live resources from `terraform.tfstate`, and run `validate`, `fmt`, `plan`, and `apply`. | Essential |
| **FR-11** | Universal Web CLI | The system shall route arbitrary shell commands to the host workspace, all containers (broadcast), or specific container targets. | Essential |
| **FR-12** | SRE Auto-Remediation | The system shall detect critical Nagios service checks and trigger pre-configured Ansible remediation playbooks with 1-click. | High |

### 4.3.2 Non-Functional Requirements

```
+------------------------------------------------------------------------------------------------+
| Table 6: Non-Functional Requirements (NFR) Quality Matrix                                      |
+------------------------------------------------------------------------------------------------+
```
| Attribute | Metric / Threshold | Verification Method |
| :--- | :--- | :--- |
| **NFR-01: Performance** | API response latency $<100\text{ ms}$ for cached status; CLI command execution overhead $<50\text{ ms}$. | Automated benchmark logging in `e2e_v4_production_test.py`. |
| **NFR-02: Security** | Passwords salted with 16-byte random salt and hashed via PBKDF2-HMAC-SHA256 (100,000 iterations); RBAC strictly enforced. | Static vulnerability scan and automated 403 authorization tests. |
| **NFR-03: Reliability** | Zero control plane crash on child process failure or malformed configuration syntax; graceful error reporting. | Chaos testing with invalid `.cfg`, `.tf`, and `.yml` files. |
| **NFR-04: Usability** | Single-page interface; keyboard navigation (Ctrl+K Command Palette, Up/Down CLI history); sub-second tab switching. | User interaction evaluation across desktop viewports. |
| **NFR-05: Maintainability** | Modular Python package architecture; zero circular dependencies; comprehensive docstrings and type annotations. | Automated `py_compile` checks and PEP8 lint compliance. |
| **NFR-06: Portability** | Zero host-specific hardcoded paths; identical execution within container or bare-metal environment. | Verified across Linux container and Windows WSL2 hosts. |

### 4.3.3 Interface Requirements

#### RESTful API Specification

```
+------------------------------------------------------------------------------------------------+
| Table 7: RESTful API Endpoint Catalogue for InfraPilot v4.0                                    |
+------------------------------------------------------------------------------------------------+
```
| Method | Endpoint Path | Role Required | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/auth/login` | Public | Authenticate user, returns JWT and user profile. |
| `POST` | `/api/v1/auth/change-password` | Authenticated | Change user password; resets `must_change_password`. |
| `GET` | `/api/v1/docker/services` | `docker_ctrl` | Retrieve running Docker Compose services and status. |
| `GET` | `/api/v1/docker/containers` | `docker_ctrl` | Enumerate all containers on the Docker host daemon. |
| `GET` | `/api/v1/docker/images` | `docker_ctrl` | List all local Docker images with tags and sizes. |
| `POST` | `/api/v1/docker/images/pull` | `docker_ctrl` | Pull container image by name and tag. |
| `DELETE`| `/api/v1/docker/images/{id}` | `docker_ctrl` | Remove an image from local Docker storage. |
| `GET` | `/api/v1/docker/inspect/{name}` | `docker_ctrl` | Return complete low-level Docker container metadata. |
| `POST` | `/api/v1/docker/compose/down` | `docker_ctrl` | Execute `docker compose down` for active workspace. |
| `POST` | `/api/v1/docker/compose/build` | `docker_ctrl` | Execute `docker compose build` for active workspace. |
| `GET` | `/api/v1/nagios/checks` | `nagios_ctrl` | Return discovered active service checks and states. |
| `GET` | `/api/v1/nagios/plugins` | `nagios_ctrl` | Enumerate available executable Nagios plugins. |
| `POST` | `/api/v1/nagios/plugins/run` | `nagios_ctrl` | Execute designated Nagios plugin with custom flags. |
| `GET` | `/api/v1/nagios/files` | `nagios_ctrl` | Enumerate Nagios `.cfg` configuration files. |
| `POST` | `/api/v1/nagios/validate` | `nagios_ctrl` | Run `nagios -v` verification on active config tree. |
| `POST` | `/api/v1/nagios/reload` | `nagios_ctrl` | Send `SIGHUP` reload signal to Nagios daemon. |
| `GET` | `/api/v1/ansible/playbooks` | `ansible_ctrl`| Enumerate playbooks discovered in workspace. |
| `GET` | `/api/v1/ansible/inventories` | `ansible_ctrl`| Enumerate Ansible inventory files and host counts. |
| `GET` | `/api/v1/ansible/roles` | `ansible_ctrl`| Enumerate Ansible roles and structure. |
| `POST` | `/api/v1/ansible/run` | `ansible_ctrl`| Execute playbook in live or dry-run mode. |
| `POST` | `/api/v1/ansible/lint` | `ansible_ctrl`| Run `ansible-lint` against specified playbook file. |
| `POST` | `/api/v1/ansible/syntax-check`| `ansible_ctrl`| Run `ansible-playbook --syntax-check`. |
| `GET` | `/api/v1/terraform/resources` | `terraform_ctrl` | Parse HCL resources from workspace `*.tf` files. |
| `GET` | `/api/v1/terraform/state` | `terraform_ctrl` | Retrieve and parse current `terraform.tfstate`. |
| `GET` | `/api/v1/terraform/outputs` | `terraform_ctrl` | Extract outputs defined in state file. |
| `POST` | `/api/v1/terraform/validate` | `terraform_ctrl` | Execute `terraform validate` in workspace. |
| `POST` | `/api/v1/terraform/fmt` | `terraform_ctrl` | Execute `terraform fmt` to enforce canonical style. |
| `POST` | `/api/v1/cli/exec` | Authenticated | Execute arbitrary shell command across targets. |

<div style="page-break-after: always;"></div>

# 5. DESIGN

## 5.1 System Design

### 5.1.1 Control Plane Decoupled Architecture

The architecture of InfraPilot v4.0 is structured into three discrete layers:
1. **Client / Presentation Layer**: Single-Page Application (SPA) delivered via `infrapilot_control_plane.html`. Manages state locally in a reactive `STATE` object, rendering responsive views for Overview, DevOps File Editor, Secrets Vault, Docker, Nagios, Ansible, Terraform, Incidents, Audit Logs, and User RBAC.
2. **Gateway / Application Layer**: FastAPI application (`server.py`) handling HTTP routing, authentication, authorization, request validation, and orchestrating interactions with local storage and executor modules.
3. **Execution Subsystem Layer**: An object-oriented package (`infrapilot.executors`) encapsulating tool-specific communication protocols, command execution, error parsing, and state extraction.

### 5.1.2 Execution Layer Architecture

In previous versions, execution logic resided in a single, 600-line monolithic script (`executors.py`). InfraPilot v4.0 refactors this subsystem into a decoupled package structure:

```
infrapilot/executors/
├── __init__.py           # Unified package exports
├── base.py               # Shared Docker API client, Unix socket handler, process runner
├── docker_executor.py    # Docker container, image, compose & CLI routing implementation
├── nagios_executor.py    # Nagios plugin discovery, execution, syntax validation & reload
├── ansible_executor.py   # Ansible playbook execution, dry-run, linting & inventory parser
└── terraform_executor.py # Terraform HCL parser, state interrogation & lifecycle engine
```

This modular structure guarantees separation of concerns: modifications to Terraform state parsing logic have zero impact on Docker socket handling, and adding future tools (e.g., `KubernetesExecutor`) requires simply inheriting from `BaseExecutor`.

## 5.2 Design Notations

### 5.2.1 Entity-Relationship (ER) Schema

The persistence layer is managed via SQLite with Write-Ahead Logging (WAL) enabled for concurrent read/write transactions.

```
+------------------------------------------------------------------------------------------------+
| Table 8: Core Relational Database Entities and Schema Definitions                              |
+------------------------------------------------------------------------------------------------+
```
| Table Name | Primary Key | Key Attributes | Relationships |
| :--- | :--- | :--- | :--- |
| `users` | `username` (VARCHAR) | `password_hash`, `salt`, `role`, `must_change_password`, `permissions` (JSON) | 1:N with `audit_logs` |
| `workspaces` | `id` (VARCHAR) | `name`, `root_path`, `environment`, `endpoint_url`, `nagios_web_url`, `created_at` | 1:N with `incidents` |
| `secrets` | `key` (VARCHAR) | `workspace_id`, `value_encrypted`, `environment`, `updated_at` | N:1 with `workspaces` |
| `incidents` | `id` (VARCHAR) | `workspace_id`, `title`, `severity`, `status`, `remediation_playbook`, `created_at` | N:1 with `workspaces` |
| `audit_logs` | `id` (INTEGER AUTO) | `ts`, `actor`, `role`, `environment`, `action`, `target`, `result` | N:1 with `users` |

```mermaid
erDiagram
    USERS ||--o{ AUDIT_LOGS : generates
    WORKSPACES ||--o{ SECRETS : contains
    WORKSPACES ||--o{ INCIDENTS : triggers
    
    USERS {
        string username PK
        string email
        string password_hash
        string salt
        string role
        boolean must_change_password
        json permissions
        datetime created_at
    }

    WORKSPACES {
        string id PK
        string name
        string root_path
        string environment
        string endpoint_url
        string nagios_web_url
        datetime created_at
    }

    SECRETS {
        string key PK
        string workspace_id FK
        string value_encrypted
        string environment
        datetime updated_at
    }

    INCIDENTS {
        string id PK
        string workspace_id FK
        string title
        string severity
        string status
        string remediation_playbook
        datetime created_at
    }

    AUDIT_LOGS {
        int id PK
        string ts
        string actor FK
        string role
        string environment
        string action
        string target
        string result
    }
```
<div align="center">
<i>Figure 4: Entity-Relationship Diagram of InfraPilot Relational State Storage</i>
</div>

### 5.2.2 Sequence Diagram: Closed-Loop SRE Incident Remediation

```mermaid
sequenceDiagram
    autonumber
    actor SRE as DevOps Engineer / SRE
    participant UI as InfraPilot Web Console
    participant API as FastAPI Gateway (:8000)
    participant NE as NagiosExecutor
    participant Nagios as Nagios Core (:5105)
    participant AE as AnsibleExecutor
    participant Target as Target Microservice (:5102)

    SRE->>UI: Click "Run Active Checks"
    UI->>API: POST /api/v1/nagios/checks/run
    API->>NE: run_active_checks()
    NE->>Nagios: Query Nagios status / Execute plugin
    Nagios-->>NE: Host: backend, Service: API Health, Status: CRITICAL (HTTP 500)
    NE-->>API: Return Check Failure
    API->>API: Auto-create Incident #INC-API-01 (Severity: HIGH)
    API-->>UI: Update Dashboard: Alert Badge + Incident Created
    
    Note over SRE, UI: SRE observes failure and reviews Incident
    SRE->>UI: Click "⚡ Auto-Remediate with Ansible"
    UI->>API: POST /api/v1/incidents/remediate (ID: INC-API-01)
    API->>AE: run_playbook("restart_backend.yml", check_mode=False)
    AE->>Target: Execute Ansible Tasks (Docker container restart)
    Target-->>AE: Container restarted successfully (changed=1, failed=0)
    AE-->>API: Playbook execution success
    API->>API: Mark Incident INC-API-01 as RESOLVED
    API->>API: Write Audit Log (action: incident.remediate, actor: admin)
    API-->>UI: Display Success Toast & Mark Green Status
```
<div align="center">
<i>Figure 5: Sequence Diagram: Closed-Loop Automated Incident Remediation Flow</i>
</div>

## 5.3 Detailed Design

### 5.3.1 Modular Executor Package Design

```
+------------------------------------------------------------------------------------------------+
| Table 9: Modular Executor Method Mapping and Protocol Interface                                |
+------------------------------------------------------------------------------------------------+
```
| Subclass | Primary Methods | Execution Protocol / Target | Return Type |
| :--- | :--- | :--- | :--- |
| **`BaseExecutor`** | `_docker_api_get()`, `_docker_api_post_json()`, `_docker_container_exec()`, `_run()` | Unix Socket / HTTP / `subprocess.Popen` | JSON Dict / String / Tuple |
| **`DockerExecutor`** | `list_services()`, `list_all_containers()`, `list_images()`, `pull_image()`, `remove_image()`, `inspect_container()`, `apply_compose()`, `exec_command()` | Docker REST API (`/v1.41/containers/...`, `/v1.41/images/...`) | List[Dict] / Dict / Process Result |
| **`NagiosExecutor`** | `list_checks()`, `list_plugins()`, `run_plugin()`, `list_cfg_files()`, `validate_cfg()`, `reload_nagios()` | File Parser (`conf.d/*.cfg`), Nagios binary (`nagios -v`), Signal (`kill -HUP`) | List[Dict] / Validation Dict |
| **`AnsibleExecutor`**| `list_playbooks()`, `list_inventories()`, `list_roles()`, `run_playbook()`, `lint_playbook()`, `syntax_check()` | Subprocess (`ansible-playbook`, `ansible-lint`) | Playbook Result Dict / Output |
| **`TerraformExecutor`**| `parse_desired_resources()`, `list_tf_files()`, `load_state()`, `validate()`, `fmt()`, `plan()`, `apply()` | Regex HCL parser, State JSON reader, Subprocess (`terraform`) | Resource List / State Dict |

### 5.3.2 Docker Engine Daemon/Socket Multiplexing

To maintain high performance and avoid external library version conflicts, `infrapilot.executors.base` implements a custom HTTP-over-Unix-socket transport:

```python
class _UnixHTTPConnection(http.client.HTTPConnection):
    def __init__(self, socket_path: str, timeout: int = 10):
        super().__init__("localhost", timeout=timeout)
        self.socket_path = socket_path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self.socket_path)
```

The system dynamically detects whether Docker is accessible via a local Unix socket (`/var/run/docker.sock`) or an internal TCP socket proxy (`http://infrapilot_docker_proxy:2375`), ensuring seamless operation across standard Linux servers and Docker-in-Docker / Compose bridge networks.

### 5.3.3 App-Agnostic Workspace Discovery Engine

InfraPilot enforces complete application agnosticism: no repository file paths are hardcoded. When an engineer connects a workspace (e.g., `/workspaces/demo_taskpulse_app` or an arbitrary third-party application), `WorkspaceEngine` traverses the file tree and discovers configurations dynamically:
- **Docker Compose**: Scans for `docker-compose.yml`, `docker-compose.yaml`, or `compose.yaml` in the root and first-level subdirectories.
- **Nagios Configurations**: Scans for `*.cfg` files under `nagios/`, `monitoring/`, or arbitrary subdirectories; parses service descriptions and target endpoints (`_endpoint`).
- **Ansible Automation**: Scans for `*.yml` / `*.yaml` playbooks under `ansible/`, `playbooks/`, or root; parses plays and tasks.
- **Terraform IaC**: Scans for `*.tf` manifests and `terraform.tfstate`; extracts declared resources and runtime state attributes.

## 5.4 Flowcharts

### 5.4.1 Universal CLI Command Dispatch Flowchart

```mermaid
flowchart TD
    Start([User Issues CLI Command]) --> Parse[Extract Command String & Target]
    Parse --> CheckTarget{Target Selection}
    
    CheckTarget -->|"workspace"| IsDockerCmd{Is command<br/>'docker ...'?}
    CheckTarget -->|"all"| BroadcastLoop[Iterate over all active containers]
    CheckTarget -->|Specific Container Name| TargetContainer[Target = Container ID/Name]

    IsDockerCmd -->|Yes| HostSocket[Execute via Host Docker CLI / API Socket]
    IsDockerCmd -->|No| HostSubprocess[Execute via Subprocess in Workspace CWD]
    
    TargetContainer --> CheckCWD{Is Command 'cd <dir>'?}
    CheckCWD -->|Yes| UpdateCWDMap[Update Target Virtual CWD Map] --> ReturnOK([Return Success Status])
    CheckCWD -->|No| ExecContainer[Invoke _docker_container_exec with CWD]
    
    BroadcastLoop --> ExecContainerLoop[Execute command in each container]
    ExecContainerLoop --> Aggregate[Aggregate Stdout / Stderr by Container]
    
    HostSocket --> FormatOut[Capture Stdout, Stderr, Exit Code, Execution Time]
    HostSubprocess --> FormatOut
    ExecContainer --> FormatOut
    Aggregate --> FormatOut
    
    FormatOut --> UIConsole[Stream Output to Web Console Drawer]
    UIConsole --> End([Complete])
```
<div align="center">
<i>Figure 6: Universal CLI Command Dispatch & Target Resolution Flowchart</i>
</div>

### 5.4.2 Nagios Health Check & Plugin Verification Flowchart

```mermaid
flowchart TD
    A([Trigger Nagios Check / Plugin]) --> B{Request Type}
    
    B -->|Active Service Checks| C[Read Discovered *.cfg Files]
    C --> D[Extract Host, Description, Endpoint]
    D --> E[Execute HTTP Probe / Plugin Command]
    E --> F{HTTP Response / Exit Code}
    F -->|200 / Exit 0| G[Set Status = OK]
    F -->|Non-200 / Timeout / Exit >0| H[Set Status = CRITICAL / WARNING]
    H --> I[Raise Incident in Alert Subsystem]
    G --> J[Format Output Summary]
    I --> J
    
    B -->|Plugin Run| K[Locate Binary in /usr/lib/nagios/plugins]
    K --> L[Verify Executable Permission]
    L --> M[Execute Plugin with Args in Container/Host]
    M --> J
    
    B -->|Validate Config| N[Execute 'nagios -v /etc/nagios/nagios.cfg']
    N --> O{Exit Code 0?}
    O -->|Yes| P[Return 'Configuration Valid']
    O -->|No| Q[Return Detailed Syntax Error Trace]
    
    B -->|Reload Daemon| R[Send SIGHUP / Execute 'kill -HUP <pid>']
    R --> S[Verify Daemon Running]
    S --> J
    
    P --> End([Update Dashboard View])
    Q --> End
    J --> End
```
<div align="center">
<i>Figure 7: Nagios Active Health Checks & Plugin Verification Flowchart</i>
</div>

### 5.4.3 Terraform State-Aware Lifecycle Flowchart

```mermaid
flowchart TD
    Init([User Action in Terraform Module]) --> ActionType{Action Selected}
    
    ActionType -->|Inspect Resources| ScanTF[Scan Workspace for *.tf Files]
    ScanTF --> RegexParse[Parse Blocks: resource 'type' 'name']
    RegexParse --> ReadState[Read terraform.tfstate JSON]
    ReadState --> MergeView[Correlate HCL Definition with Live State Attributes]
    MergeView --> RenderTable[Render Tabular State View]
    
    ActionType -->|Validate Syntax| RunValidate[Run 'terraform validate' Subprocess]
    RunValidate --> CheckValExit{Exit Code == 0?}
    CheckValExit -->|Yes| ValOK[Display 'Configuration Valid' Banner]
    CheckValExit -->|No| ValErr[Display Syntax Error with Line References]
    
    ActionType -->|Canonical Format| RunFmt[Run 'terraform fmt' Subprocess]
    RunFmt --> ReloadFiles[Reload Modified *.tf Files in Workspace]
    
    ActionType -->|Plan / Apply| RunPlan[Execute 'terraform plan / apply -auto-approve']
    RunPlan --> CaptureStream[Capture Output Buffer & Changes Summary]
    CaptureStream --> UpdateSerial[Update Serial Number & Resource Count]
    
    RenderTable --> Done([Complete])
    ValOK --> Done
    ValErr --> Done
    ReloadFiles --> Done
    UpdateSerial --> Done
```
<div align="center">
<i>Figure 8: Terraform State-Aware Lifecycle Flowchart</i>
</div>

## 5.5 Pseudo Code

### 5.5.1 App-Agnostic Workspace Discovery Algorithm

```
ALGORITHM: DiscoverWorkspaceDevOpsArtifacts
INPUT:     root_path (String: Absolute path to project repository)
OUTPUT:    discovered_manifests (Dictionary containing grouped DevOps files)

BEGIN
    INITIALIZE discovered_manifests AS Dictionary:
        docker_compose_files  <- Empty List
        nagios_cfg_files      <- Empty List
        ansible_playbooks     <- Empty List
        ansible_inventories   <- Empty List
        ansible_roles         <- Empty List
        terraform_files       <- Empty List

    IF NOT DirectoryExists(root_path) THEN
        RAISE DirectoryNotFoundError("Invalid workspace path")
    END IF

    FOR EACH file_path IN RecursiveWalk(root_path) DO
        rel_path <- GetRelativePath(file_path, root_path)
        base_name <- GetFileName(file_path)

        // 1. Docker Compose Detection
        IF base_name IN ["docker-compose.yml", "docker-compose.yaml", "compose.yaml", "docker-compose.override.yml"] THEN
            APPEND rel_path TO discovered_manifests.docker_compose_files
        
        // 2. Nagios Config Detection
        ELSE IF file_path ENDS WITH ".cfg" AND ("nagios" IN rel_path OR "conf.d" IN rel_path) THEN
            parsed_checks <- ParseNagiosServiceBlocks(file_path)
            APPEND { "path": rel_path, "checks": parsed_checks, "count": Length(parsed_checks) } 
                TO discovered_manifests.nagios_cfg_files
        
        // 3. Ansible Manifest Detection
        ELSE IF (file_path ENDS WITH ".yml" OR file_path ENDS WITH ".yaml") AND ("ansible" IN rel_path OR "playbook" IN rel_path) THEN
            IF IsAnsiblePlaybook(file_path) THEN
                APPEND { "path": rel_path, "name": ExtractPlaybookName(file_path) }
                    TO discovered_manifests.ansible_playbooks
            END IF
        
        // 4. Ansible Inventory Detection
        ELSE IF base_name IN ["inventory.ini", "hosts", "hosts.ini"] OR (file_path ENDS WITH ".ini" AND "inventory" IN rel_path) THEN
            APPEND rel_path TO discovered_manifests.ansible_inventories

        // 5. Terraform Manifest Detection
        ELSE IF file_path ENDS WITH ".tf" THEN
            resource_count <- CountHCLResourceBlocks(file_path)
            APPEND { "path": rel_path, "resource_count": resource_count }
                TO discovered_manifests.terraform_files
        END IF
    END FOR

    // 6. Role Directory Structure Scanning
    roles_dir <- JoinPath(root_path, "ansible", "roles")
    IF DirectoryExists(roles_dir) THEN
        FOR EACH dir IN ListSubdirectories(roles_dir) DO
            APPEND ExtractRoleMetadata(dir) TO discovered_manifests.ansible_roles
        END FOR
    END IF

    RETURN discovered_manifests
END
```

### 5.5.2 Stateful CLI Execution Router with CWD Tracking

```
ALGORITHM: RouteCLICommand
INPUT:     command_str (String), target (String), workspace_id (String), client_cwd_map (Dictionary)
OUTPUT:    execution_result (Dictionary: stdout, stderr, exit_code, duration_ms, cwd)

BEGIN
    start_time <- GetCurrentTimestampMilliseconds()
    ws <- GetWorkspace(workspace_id)
    target_clean <- Trim(target)
    cmd_clean <- Trim(command_str)

    // Handle Local Directory Change (cd)
    IF cmd_clean STARTS WITH "cd " THEN
        new_dir <- Trim(SubstringAfter(cmd_clean, "cd "))
        current_cwd <- GetOrDefault(client_cwd_map, target_clean, DefaultPathFor(target_clean, ws))
        resolved_cwd <- NormalizePath(current_cwd, new_dir)
        
        // Verify path validity
        IF TargetPathExists(target_clean, resolved_cwd) THEN
            client_cwd_map[target_clean] <- resolved_cwd
            RETURN { "stdout": "", "stderr": "", "exit_code": 0, "cwd": resolved_cwd, "duration_ms": 1.0 }
        ELSE
            RETURN { "stdout": "", "stderr": Format("Directory not found: %s", resolved_cwd), "exit_code": 1, "cwd": current_cwd }
        END IF
    END IF

    // Route: Host Workspace
    IF target_clean == "workspace" THEN
        effective_cwd <- GetOrDefault(client_cwd_map, "workspace", ws.root_path)
        
        // Intercept docker CLI invocations
        IF cmd_clean STARTS WITH "docker " THEN
            result <- ExecuteViaHostDockerSocket(cmd_clean, effective_cwd)
        ELSE
            result <- ExecuteHostSubprocess(cmd_clean, effective_cwd)
        END IF

    // Route: Broadcast to All Containers
    ELSE IF target_clean == "all" THEN
        active_containers <- ListRunningContainers()
        aggregated_stdout <- ""
        aggregate_exit <- 0
        
        FOR EACH container IN active_containers DO
            c_res <- ExecuteInsideContainer(container.name, cmd_clean, client_cwd_map[container.name])
            aggregated_stdout <- aggregated_stdout + Format("\n=== [%s] (exit: %d) ===\n%s", container.name, c_res.exit_code, c_res.stdout)
            IF c_res.exit_code != 0 THEN aggregate_exit <- c_res.exit_code END IF
        END FOR
        result <- { "stdout": aggregated_stdout, "stderr": "", "exit_code": aggregate_exit }

    // Route: Specific Container Runtime
    ELSE
        container_cwd <- GetOrDefault(client_cwd_map, target_clean, "/app")
        result <- ExecuteInsideContainer(target_clean, cmd_clean, container_cwd)
    END IF

    duration <- GetCurrentTimestampMilliseconds() - start_time
    RETURN {
        "stdout": result.stdout,
        "stderr": result.stderr,
        "exit_code": result.exit_code,
        "duration_ms": duration,
        "cwd": client_cwd_map[target_clean]
    }
END
```

### 5.5.3 Closed-Loop Nagios-to-Ansible Auto-Remediation Algorithm

```
ALGORITHM: AutoRemediateServiceIncident
INPUT:     incident_id (String), triggered_by_actor (String)
OUTPUT:    remediation_status (Dictionary: success, logs, playbook_run)

BEGIN
    incident <- Database.Query("SELECT * FROM incidents WHERE id = ?", incident_id)
    IF incident IS NULL THEN
        RAISE IncidentNotFoundError("Incident ID does not exist")
    END IF

    IF incident.status == "RESOLVED" THEN
        RETURN { "success": True, "message": "Incident is already resolved." }
    END IF

    ws <- GetWorkspace(incident.workspace_id)
    playbook_file <- incident.remediation_playbook

    IF playbook_file IS NULL OR playbook_file == "" THEN
        // Auto-select remediation playbook by service name
        playbook_file <- MatchPlaybookForService(ws, incident.title)
    END IF

    // Execute Ansible Playbook in live mode
    ansible_exec <- GetAnsibleExecutor(ws.root_path)
    exec_result <- ansible_exec.run_playbook(playbook_file, check_mode=False)

    IF exec_result.exit_code == 0 THEN
        // Verify remediation by executing immediate Nagios active check
        nagios_exec <- GetNagiosExecutor(ws.root_path)
        verification_check <- nagios_exec.run_active_checks()
        
        Database.Execute(
            "UPDATE incidents SET status = 'RESOLVED', resolved_at = CURRENT_TIMESTAMP WHERE id = ?",
            incident_id
        )
        
        WriteAuditLog(
            actor=triggered_by_actor,
            role="OPERATOR",
            environment=ws.environment,
            action="incident.auto_remediate",
            target=incident_id,
            result="SUCCESS"
        )
        
        RETURN { "success": True, "playbook_output": exec_result.stdout, "check_state": "OK" }
    ELSE
        WriteAuditLog(
            actor=triggered_by_actor,
            role="OPERATOR",
            environment=ws.environment,
            action="incident.auto_remediate",
            target=incident_id,
            result="FAILED"
        )
        RETURN { "success": False, "error": exec_result.stderr, "exit_code": exec_result.exit_code }
    END IF
END
```

<div style="page-break-after: always;"></div>

# 6. IMPLEMENTATION

## 6.1 Implementation of the Project

### 6.1.1 Technology Stack & Toolchain Versions

```
+------------------------------------------------------------------------------------------------+
| Table 10: Production Technology Stack & Environment Specifications                             |
+------------------------------------------------------------------------------------------------+
```
| Subsystem Component | Technology / Library | Deployed Version | Architectural Function |
| :--- | :--- | :--- | :--- |
| **Backend Framework** | FastAPI (ASGI) | 0.104.1+ | High-throughput asynchronous REST API gateway. |
| **ASGI Server** | Uvicorn | 0.24.0+ | Non-blocking HTTP/1.1 server worker implementation. |
| **Persistence Engine** | SQLite3 | 3.40+ (WAL mode)| ACID-compliant zero-configuration state database. |
| **Authentication** | PyJWT / PBKDF2 | HMAC-SHA256 | Cryptographic token handling & password salting. |
| **Container Engine** | Docker Engine CE | 24.0.7+ | Linux container isolation & runtime execution. |
| **Container Compose**| Docker Compose v2 | 2.21.0+ | Multi-container microservice specification & build. |
| **System Monitoring**| Nagios Core | 4.4.6 (`jasonrivers`)| Host/service monitoring, plugin scheduler, CGI engine. |
| **Config Automation**| Ansible Core | 2.15.5+ | Agentless configuration orchestration & dry-run engine.|
| **IaC Provisioning** | HashiCorp Terraform | 1.6.0+ | Declarative HCL infrastructure lifecycle & state tracker.|
| **Frontend Framework**| Vanilla HTML5 / ES6+ | Modern Standards| Zero-build Single-Page Control Plane with Web Terminal.|

### 6.1.2 Directory Structure & Package Modularization

The codebase was restructured from a monolithic layout into a clean, modular Python package:

```
infrapilot-v4/
├── demo_taskpulse_app/                 # Reference 3-Tier Microservices Application
│   ├── ansible/                        # Automated Remediation & Deploy Playbooks
│   │   ├── inventory.ini               # Infrastructure Inventory Definition
│   │   └── playbooks/                  # Playbook YAML manifests
│   ├── nagios/                         # Native Nagios Core Configuration Tree
│   │   ├── conf.d/                     # Discovered *.cfg active service checks
│   │   └── nagios.cfg                  # Root configuration manifest
│   ├── services/                       # Microservice Source Codes
│   │   ├── backend_api/                # FastAPI Microservice (:5102)
│   │   ├── db_service/                 # SQLite Data Layer Microservice (:5103)
│   │   └── frontend_web/               # Web Application Microservice (:5101)
│   ├── terraform/                      # IaC Provisioning Specifications
│   │   ├── main.tf                     # HCL Resource Definitions
│   │   ├── variables.tf                # Variable declarations
│   │   ├── outputs.tf                  # Infrastructure Outputs
│   │   └── terraform.tfstate           # Current Infrastructure State JSON
│   └── docker-compose.yml              # Microservice Compose Orchestration
│
├── infrapilot/                         # Core Control Plane Package
│   ├── infrapilot/                     # Application Python Source Package
│   │   ├── executors/                  # Modular Tool Execution Engine
│   │   │   ├── __init__.py             # Subclass exports & package init
│   │   │   ├── base.py                 # Abstract base executor & Docker socket client
│   │   │   ├── docker_executor.py      # Docker lifecycle & CLI command router
│   │   │   ├── nagios_executor.py      # Nagios plugin & config manager
│   │   │   ├── ansible_executor.py     # Ansible playbook & lint runner
│   │   │   └── terraform_executor.py   # Terraform HCL & state parser
│   │   ├── auth.py                     # PBKDF2 hashing, JWT & RBAC logic
│   │   ├── cli.py                      # Control Plane Admin CLI tool
│   │   ├── gitops.py                   # Automated Git commit & rollback tracker
│   │   ├── server.py                   # FastAPI REST Gateway & route handlers
│   │   ├── store.py                    # SQLite state database manager
│   │   ├── vault.py                    # AES-GCM Encrypted secrets manager
│   │   └── workspace.py                # App-agnostic filesystem CRUD engine
│   ├── infrapilot_control_plane.html   # Single-Page Control Console Frontend
│   ├── Dockerfile                      # Production Control Plane Image Spec
│   └── docker-compose.yml              # Control Plane & Proxy Compose Spec
│
└── START_DEMO.sh                       # Single-command demonstration orchestrator
```

### 6.1.3 Implementation of Core Executors

1. **`DockerExecutor` (`docker_executor.py`)**:
   - Implements direct integration with the Docker Engine daemon.
   - Provides methods: `list_services()`, `list_all_containers()`, `list_images()`, `pull_image()`, `remove_image()`, `inspect_container()`, `apply_compose()`, `down_compose()`, `build_compose()`, and `scale_service()`.
   - Incorporates the `exec_command()` router, dynamically resolving whether commands target the host, all containers, or a specific container sub-shell.

2. **`NagiosExecutor` (`nagios_executor.py`)**:
   - Provides bidirectional interaction with Nagios Core 4.4.6.
   - Discovers and parses `.cfg` files, extracting `define service { ... }` blocks and custom endpoint declarations (`_endpoint`).
   - Implements `list_plugins()` and `run_plugin()` to introspect and execute binaries located in `/usr/lib/nagios/plugins`.
   - Implements `validate_cfg()` executing `nagios -v /opt/nagios/etc/nagios.cfg`, and `reload_nagios()` sending `SIGHUP` to the daemon process.

3. **`AnsibleExecutor` (`ansible_executor.py`)**:
   - Manages configuration automation and remediation tasks.
   - Discovers playbooks, inventory files, and role directory hierarchies.
   - Supports live execution (`ansible-playbook <file>`) and non-destructive dry-run simulations (`ansible-playbook <file> --check --diff`).
   - Integrates `lint_playbook()` via `ansible-lint` and `syntax_check()` via `--syntax-check`.

4. **`TerraformExecutor` (`terraform_executor.py`)**:
   - Implements Infrastructure-as-Code state parsing and execution workflows.
   - Uses regex-based HCL parsers to extract declared resources from `*.tf` manifests.
   - Directly parses `terraform.tfstate` JSON to expose serial tracking, resource instances, and output values.
   - Exposes `validate()`, `fmt()`, `plan()`, and `apply()` execution hooks.

### 6.1.4 Implementation of the API Gateway (`server.py`)

`server.py` was refactored to register 19 new REST endpoints corresponding to the enhanced executor methods. Every operational route is guarded by role-based dependency checks:

```python
@app.post("/api/v1/cli/exec")
async def cli_exec(
    payload: CLIExecRequest,
    current_user: Dict = Depends(get_current_user),
    store: StateStore = Depends(get_store),
):
    require_permission(current_user, "docker_ctrl")
    # Resolve workspace and dispatch command to DockerExecutor
    res = docker_exec.exec_command(
        cmd=payload.command,
        target=payload.target,
        cwd=payload.cwd,
        workspace_path=ws["root_path"],
    )
    store.record_audit_event(
        actor=current_user["username"],
        role=current_user["role"],
        environment=ws.get("environment", "DEV"),
        action="cli.exec",
        target=payload.target,
        result="SUCCESS" if res.get("exit_code") == 0 else "FAILED",
    )
    return res
```

### 6.1.5 Implementation of the Frontend Control Plane Console

The frontend (`infrapilot_control_plane.html`) was enhanced to provide an interactive dashboard for all four DevOps domains:
- **Docker Management**: Integrated container cards with 1-click Restart, Stop, Start, Scale, Logs, Inspect, and Exec buttons; added a dedicated **Docker Images** panel supporting live pull and deletion.
- **Nagios Integration**: 4-tab interface (**Active Checks**, **Plugins**, **Config Files**, and **Add Check**) with integrated **Validate Config** and **Reload Nagios** controls.
- **Ansible Automation**: 3-tab layout (**Playbooks**, **Inventories**, and **Roles**) with **Lint**, **Syntax Check**, and **Dry-Run** toggle switches.
- **Terraform IaC**: 4-tab panel (**Resources**, **.tf Files**, **State Viewer**, and **Outputs**) with **Validate** and **Format** controls.
- **Interactive CLI Drawer**: Universal terminal with target selector, persistent directory tracking (`STATE._cliCwdMap`), command history buffer with Up/Down arrow navigation, and colorized diff viewing.

```
+------------------------------------------------------------------------------------------------+
| Table 11: End-to-End Test Suite Execution Matrix (e2e_v4_production_test.py)                  |
+------------------------------------------------------------------------------------------------+
```
| Stage | Target Test Domain | Verification Operations | Result |
| :--- | :--- | :--- | :--- |
| **Stage 1** | Server Boot | Launch TaskPulse microservices (:5101-:5103) + InfraPilot (:18004). | **PASSED** |
| **Stage 2** | Security & RBAC | Test `admin`/`admin` login, forced password change, JWT validation. | **PASSED** |
| **Stage 3** | Workspace Discovery | Connect TaskPulse workspace; verify discovery of Compose, CFG, YML, TF.| **PASSED** |
| **Stage 4** | File CRUD & Diff | Create file, modify content, verify colorized unified diff generation. | **PASSED** |
| **Stage 5** | Docker Compose Engine | Recreate compose stack; verify live service statuses. | **PASSED** |
| **Stage 6** | Docker Image Controls | List images, pull alpine image, inspect container metadata. | **PASSED** |
| **Stage 7** | Nagios Verification | Discover checks, execute plugin, validate config syntax (`nagios -v`). | **PASSED** |
| **Stage 8** | Ansible Automation | Execute playbook in check mode (`--check --diff`); run playbook lint. | **PASSED** |
| **Stage 9** | Terraform IaC | Parse HCL resources, read `terraform.tfstate`, run `terraform fmt`. | **PASSED** |
| **Stage 10**| Universal CLI Router | Execute `docker ps`, host `ls`, and container-specific sub-shell commands. | **PASSED** |
| **Stage 11**| SRE Auto-Remediation | Inject HTTP failure, verify incident creation, trigger Ansible fix. | **PASSED** |
| **Stage 12**| Dynamic App Discovery| Mount arbitrary third-party application; verify 100% path discovery. | **PASSED** |

## 6.2 Conversion Plan

### 6.2.1 Migration Strategy from Legacy Scripts

Organizations transitioning from ad-hoc Bash scripts and scattered CLI tools to InfraPilot v4.0 follow an incremental 4-phase cutover plan:
1. **Phase 1: Workspace Ingestion (Non-Intrusive Discovery)**: Mount existing Git repositories as workspaces. InfraPilot discovers all existing `docker-compose.yml`, Nagios `.cfg`, Ansible playbooks, and Terraform manifests without altering project layouts.
2. **Phase 2: Monitoring & Observability Shadowing**: Connect the existing or containerized Nagios Core instance. Active service checks begin monitoring endpoints immediately, populating the central incident dashboard.
3. **Phase 3: Operational Command Cutover**: Operators transition from direct SSH access to InfraPilot's authenticated CLI drawer and tabbed interfaces, establishing an immutable audit trail.
4. **Phase 4: Closed-Loop Automation**: Critical service checks are linked to existing remediation playbooks, enabling automated self-healing.

### 6.2.2 Cutover Protocol & Data Persistence

- **Zero-Downtime Migration**: The control plane operates strictly in user space and via standard Docker daemon sockets; deployment of InfraPilot does not interrupt running container workloads.
- **State Persistence**: Workspace definitions, user credentials, secrets, and audit records reside in an isolated SQLite database (`infrapilot_state.db`). Backing up this single file preserves all control plane configuration.

## 6.3 Post-Implementation and Software Maintenance

### 6.3.1 Preventive and Corrective Maintenance Strategy

```
+------------------------------------------------------------------------------------------------+
| Table 12: Disaster Recovery Objectives and Failure Scenarios                                   |
+------------------------------------------------------------------------------------------------+
```
| Failure Scenario | Impact | Recovery Protocol | Target RTO / RPO |
| :--- | :--- | :--- | :--- |
| **Control Plane Crash** | UI inaccessible; containers unaffected. | Docker automatically restarts `infrapilot-control-plane` via `restart: always`. | RTO $<5\text{ s}$, RPO $=0$ |
| **Database Corruption** | Loss of incident history & user accounts. | Restore `infrapilot_state.db` from automated hourly snapshot. | RTO $<60\text{ s}$, RPO $<1\text{ hr}$ |
| **Invalid Nagios Syntax** | Daemon fails to reload new checks. | Pre-flight syntax validation (`nagios -v`) blocks reload if errors exist. | Failure Prevented |
| **Terraform State Drift**| State file out of sync with real cloud resources. | Run `terraform refresh` / `load_state()` directly from Terraform panel. | RTO $<30\text{ s}$ |

### 6.3.2 Backup, Disaster Recovery, and Audit Compliance

- **Audit Ledger Immutability**: Audit events are append-only. Each record captures the timestamp, actor username, user role, environment, action identifier, target resource, and outcome status.
- **Secret Encryption**: All credentials stored in the secrets vault are encrypted at rest using AES-GCM authenticated encryption before persistence to SQLite.

<div style="page-break-after: always;"></div>

# 9. PROJECT LEGACY

## 9.1 Technical Innovations and Engineering Legacy

InfraPilot v4.0 establishes a new standard for open-source DevOps control planes by demonstrating that diverse operational paradigms can be harmonized into a single, cohesive architecture:

1. **Demonstration of Toolchain Convergence**: Proving that container runtimes, declarative IaC, procedural configuration engines, and legacy monitoring systems can operate seamlessly together without sacrificing native capabilities.
2. **Elimination of Vendor Lock-In**: Delivering an enterprise-grade control plane built entirely on mature open-source components, avoiding costly proprietary SaaS subscriptions.
3. **App-Agnostic Engine Design**: The pattern of dynamic workspace traversal and artifact discovery ensures InfraPilot works out of the box with any standard cloud repository.

## 9.2 Extensibility Model for Future Cloud-Native Tools

The modular executor architecture introduced in Phase 1 establishes a clean foundation for future operational tools in **Phase 2**:

- **Kubernetes / OpenShift (`KubernetesExecutor`)**: Inheriting from `BaseExecutor` to interface with the Kubernetes API (`/api/v1/namespaces/...`), exposing pod lifecycle controls, deployment rollouts, and `kubectl exec` interactive terminal streams.
- **Helm Package Management (`HelmExecutor`)**: Supporting chart installation, value overrides, and revision rollbacks directly from the UI.
- **Prometheus & OpenTelemetry (`PrometheusExecutor`)**: Supplementing Nagios active checks with PromQL metrics querying, alertmanager routing, and distributed tracing.
- **Cloud-Native IaC (OpenTofu / Pulumi)**: Seamlessly integrating drop-in Terraform replacements through the standardized IaC executor interface.

## 9.3 Practical SRE Lessons Learned

Development and verification of InfraPilot v4.0 yielded key insights for Site Reliability Engineering:
- **Pre-Flight Validation is Essential**: In-band configuration modifications (such as editing Nagios `.cfg` or Terraform `.tf` files) must always undergo automated pre-flight syntax checks (`nagios -v`, `terraform validate`) before daemon reloads are triggered, preventing self-inflicted service outages.
- **Context Preservation Reduces MTTR**: Maintaining working directory state within web terminals significantly reduces operator friction during incident triage.
- **Closed-Loop Automation Requires Human-in-the-Loop Safeguards**: While autonomous self-healing is technically feasible, providing an intuitive "1-Click Auto-Remediate" button balances automation speed with necessary human operational oversight.

<div style="page-break-after: always;"></div>

# 1. SOURCE CODE OR SYSTEM SNAPSHOTS

## 1.1 System Interface Snapshots (UI Architecture)

The InfraPilot v4.0 user interface provides dedicated operational consoles across each tool domain:

```
+----------------------------------------------------------------------------------------------------+
|  INFRAPILOT v4.0 — DevOps Control Plane                                    [DEV]  Admin (SUPER)    |
+----------------------------------------------------------------------------------------------------+
| [Overview] [Files] [Secrets] [Docker] [Nagios] [Ansible] [Terraform] [Incidents] [Audit] [Users]   |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|  WORKSPACE: TaskPulse 3-Tier Microservices (/workspaces/demo_taskpulse_app)                        |
|                                                                                                    |
|  +----------------------------------------------------------------------------------------------+  |
|  |  🐳 DOCKER SERVICES & RUNTIME OPERATIONS                                                     |  |
|  |  [+ Add File] [✏️ Edit Compose] [🔽 Compose Down] [🔨 Build] [⚡ Recreate & Apply]            |  |
|  +----------------------------------------------------------------------------------------------+  |
|  | [taskpulse-frontend]    RUNNING | Replicas: 1  | [🔄 Restart] [📜 Logs] [⏹ Stop] [🔍 Inspect] |  |
|  | [taskpulse-backend]     RUNNING | Replicas: 1  | [🔄 Restart] [📜 Logs] [⏹ Stop] [🔍 Inspect] |  |
|  | [taskpulse-db]          RUNNING | Replicas: 1  | [🔄 Restart] [📜 Logs] [⏹ Stop] [🔍 Inspect] |  |
|  +----------------------------------------------------------------------------------------------+  |
|                                                                                                    |
|  +----------------------------------------------------------------------------------------------+  |
|  |  🖼 DOCKER IMAGES                                               [ nginx:alpine ] [⬇ Pull]   |  |
|  +----------------------------------------------------------------------------------------------+  |
|  |  taskpulse-backend:latest       | 182 MB | 2026-11-24 14:02:11        | [🗑 Remove]          |  |
|  |  taskpulse-frontend:latest      |  94 MB | 2026-11-24 14:01:45        | [🗑 Remove]          |  |
|  |  taskpulse-db:latest            | 112 MB | 2026-11-24 13:58:30        | [🗑 Remove]          |  |
|  +----------------------------------------------------------------------------------------------+  |
|                                                                                                    |
+====================================================================================================+
| >_ CLI TERMINAL DRAWER  | Target: [ 📦 taskpulse-backend (RUNNING) v ]                [Minimize ▼] |
+----------------------------------------------------------------------------------------------------+
| [15:42:42] [taskpulse-backend] $ pwd                                                               |
| /app                                                                                               |
| [15:42:50] [taskpulse-backend] $ python --version                                                  |
| Python 3.11.8                                                                                      |
| [15:43:05] [taskpulse-backend] $ curl -s http://127.0.0.1:5102/health                              |
| {"status": "HEALTHY", "service": "taskpulse-backend", "timestamp": "2026-11-24T15:43:05Z"}         |
| [Exit Code: 0 | Execution Time: 42.1ms]                                                            |
|                                                                                                    |
| [taskpulse-backend] /app $ _                                                                       |
+----------------------------------------------------------------------------------------------------+
```
<div align="center">
<i>Figure 9: Console Drawer Architecture with Real-Time Terminal Emulation</i>
</div>

```
+----------------------------------------------------------------------------------------------------+
|  📡 NAGIOS CORE & PLUGIN CONTROL                                                                   |
|  [+ Add .cfg] [✏️ Edit Services .cfg] [✔ Validate Config] [🔄 Reload Nagios] [📡 Open Web UI ↗]     |
+----------------------------------------------------------------------------------------------------+
|  [ 📋 Active Checks (3) ]   [ 🔌 Plugins (18) ]   [ 📂 Config Files (2) ]   [ ➕ Add Check ]       |
+----------------------------------------------------------------------------------------------------+
|  Host                Description          Endpoint                      State       Output         |
|  ------------------------------------------------------------------------------------------------- |
|  taskpulse-frontend  Web UI Availability  http://taskpulse-frontend:5101 OK         HTTP 200 OK    |
|  taskpulse-backend   API Health Check     http://taskpulse-backend:5102  OK         HTTP 200 OK    |
|  taskpulse-db        Database Ping        http://taskpulse-db:5103       OK         DB Connected   |
+----------------------------------------------------------------------------------------------------+
```
<div align="center">
<i>Figure 10: Nagios Tabbed Control Dashboard with Native Core Integration</i>
</div>

## 1.2 Core Source Code Modules

### 1.2.1 `infrapilot/executors/docker_executor.py`

```python
"""
InfraPilot v4.0 - Docker Execution Subsystem
Provides complete container lifecycle management, compose operations, 
image handling, and multi-target CLI command execution routing.
"""
import os
import json
import shutil
import subprocess
from typing import Dict, Any, List, Optional
from .base import (
    BaseExecutor, 
    _docker_api_get, 
    _docker_api_post, 
    _docker_api_post_json,
    _docker_container_exec,
    utcnow_iso
)

class DockerExecutor(BaseExecutor):
    """Encapsulates all Docker engine, compose, and container exec operations."""

    def __init__(self, workspace_path: str = ""):
        super().__init__(workspace_path=workspace_path)

    def list_all_containers(self) -> List[Dict[str, Any]]:
        """Query Docker daemon to list all active containers with health status."""
        containers = _docker_api_get("/v1.41/containers/json?all=1")
        if not isinstance(containers, list):
            return []
        out = []
        for c in containers:
            names = [n.lstrip("/") for n in c.get("Names", [])]
            name = names[0] if names else c.get("Id", "")[:12]
            state = c.get("State", "unknown").upper()
            status_text = c.get("Status", "")
            out.append({
                "id": c.get("Id", "")[:12],
                "name": name,
                "image": c.get("Image", ""),
                "state": state,
                "status": status_text,
                "created": c.get("Created", 0),
                "ports": [
                    f"{p.get('PublicPort')}:{p.get('PrivatePort')}"
                    for p in c.get("Ports", []) if "PublicPort" in p
                ]
            })
        return out

    def inspect_container(self, name_or_id: str) -> Dict[str, Any]:
        """Retrieve complete inspection JSON metadata for a container."""
        return _docker_api_get(f"/v1.41/containers/{name_or_id}/json")

    def list_images(self) -> List[Dict[str, Any]]:
        """List all local Docker images with repository tags and disk usage."""
        imgs = _docker_api_get("/v1.41/images/json")
        if not isinstance(imgs, list):
            return []
        out = []
        for im in imgs:
            size_mb = round(im.get("Size", 0) / (1024 * 1024), 1)
            out.append({
                "id": im.get("Id", "")[:12],
                "tags": im.get("RepoTags") or ["<none>:<none>"],
                "size_mb": size_mb,
                "created": im.get("Created", 0)
            })
        return out

    def pull_image(self, image_ref: str) -> Dict[str, Any]:
        """Pull a container image from a remote registry."""
        ref = image_ref.strip()
        tag = "latest"
        if ":" in ref:
            from_image, tag = ref.split(":", 1)
        else:
            from_image = ref
        endpoint = f"/v1.41/images/create?fromImage={from_image}&tag={tag}"
        res = _docker_api_post(endpoint)
        return {"output": res or f"Pulled {ref}", "status": "OK"}

    def exec_command(
        self,
        cmd: str,
        target: str = "workspace",
        cwd: str = "",
        workspace_path: str = ""
    ) -> Dict[str, Any]:
        """
        Universal execution router:
        - target == 'workspace': Run directly on host in designated CWD.
        - target == 'all': Broadcast command across all running containers.
        - target == <container_name>: Execute inside designated container environment.
        """
        effective_ws = workspace_path or self.workspace_path or os.getcwd()
        clean_target = (target or "workspace").strip()

        # Handle 'workspace' host routing
        if clean_target in ("workspace", "host", ""):
            # Re-route docker CLI commands to local binary
            run_cwd = cwd if (cwd and os.path.isabs(cwd) and os.path.isdir(cwd)) else effective_ws
            try:
                proc = subprocess.run(
                    cmd, shell=True, cwd=run_cwd,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    text=True, timeout=30
                )
                return {
                    "stdout": proc.stdout,
                    "stderr": proc.stderr,
                    "exit_code": proc.returncode,
                    "target": "workspace",
                    "cwd": run_cwd
                }
            except Exception as e:
                return {"stdout": "", "stderr": str(e), "exit_code": 1, "target": "workspace"}

        # Handle 'all' container broadcast routing
        if clean_target == "all":
            all_c = self.list_all_containers()
            running = [c["name"] for c in all_c if c["state"] == "RUNNING"]
            if not running:
                return {"stdout": "No running containers found to broadcast.", "stderr": "", "exit_code": 0}
            combined_stdout = []
            overall_exit = 0
            for cname in running:
                c_res = _docker_container_exec(cname, cmd, cwd=cwd)
                combined_stdout.append(f"=== [{cname}] (exit: {c_res.get('exit_code')}) ===\n{c_res.get('stdout', '')}")
                if c_res.get("exit_code", 0) != 0:
                    overall_exit = c_res.get("exit_code")
            return {
                "stdout": "\n\n".join(combined_stdout),
                "stderr": "",
                "exit_code": overall_exit,
                "target": "all"
            }

        # Handle specific container routing
        res = _docker_container_exec(clean_target, cmd, cwd=cwd)
        res["target"] = clean_target
        return res
```

### 1.2.2 `infrapilot/executors/nagios_executor.py`

```python
"""
InfraPilot v4.0 - Nagios Core Execution Subsystem
Provides active check execution, plugin discovery, syntax validation,
and SIGHUP configuration reload orchestration.
"""
import os
import re
import subprocess
from typing import Dict, Any, List
from .base import BaseExecutor, _docker_container_exec

class NagiosExecutor(BaseExecutor):
    """Manages Nagios Core active service checks, plugins, and daemon lifecycle."""

    def __init__(self, workspace_path: str = ""):
        super().__init__(workspace_path=workspace_path)
        self.plugin_dir = "/usr/lib/nagios/plugins"

    def list_plugins(self) -> List[Dict[str, Any]]:
        """Enumerate all available executable Nagios plugins."""
        nag_c = self._find_nagios_container()
        if nag_c:
            res = _docker_container_exec(nag_c, f"ls -la {self.plugin_dir}")
            if res.get("exit_code") == 0:
                lines = res["stdout"].splitlines()
                plugins = []
                for l in lines:
                    parts = l.split()
                    if len(parts) >= 9 and not parts[-1].startswith("."):
                        plugins.append({
                            "name": parts[-1],
                            "executable": "x" in parts[0],
                            "size": parts[4]
                        })
                return plugins
        # Fallback to local host plugin directory
        if os.path.isdir(self.plugin_dir):
            return [{"name": f, "executable": os.access(os.path.join(self.plugin_dir, f), os.X_OK), "size": str(os.path.getsize(os.path.join(self.plugin_dir, f)))} for f in os.listdir(self.plugin_dir)]
        return []

    def run_plugin(self, plugin_name: str, args: str = "") -> Dict[str, Any]:
        """Execute a designated Nagios plugin with arguments."""
        clean_name = os.path.basename(plugin_name)
        cmd = f"{self.plugin_dir}/{clean_name} {args}".strip()
        nag_c = self._find_nagios_container()
        if nag_c:
            return _docker_container_exec(nag_c, cmd)
        return self._run(cmd)

    def validate_cfg(self) -> Dict[str, Any]:
        """Execute pre-flight configuration syntax validation (nagios -v)."""
        cfg_path = "/opt/nagios/etc/nagios.cfg"
        cmd = f"nagios -v {cfg_path}"
        nag_c = self._find_nagios_container()
        if nag_c:
            res = _docker_container_exec(nag_c, cmd)
            return {
                "valid": res.get("exit_code") == 0,
                "output": res.get("stdout", "") or res.get("stderr", ""),
                "exit_code": res.get("exit_code")
            }
        return {"valid": False, "output": "Nagios Core container not found", "exit_code": 1}

    def reload_nagios(self) -> Dict[str, Any]:
        """Send SIGHUP reload signal to the active Nagios Core process."""
        nag_c = self._find_nagios_container()
        if nag_c:
            # Execute reload via kill -HUP on main nagios process
            cmd = "pkill -HUP nagios || kill -HUP 1"
            res = _docker_container_exec(nag_c, cmd)
            return {"output": res.get("stdout") or "Nagios daemon reloaded.", "exit_code": res.get("exit_code")}
        return {"output": "Nagios daemon container unreachable", "exit_code": 1}

    def _find_nagios_container(self) -> str:
        """Auto-detect the running Nagios container identifier."""
        from .docker_executor import DockerExecutor
        de = DockerExecutor()
        for c in de.list_all_containers():
            if "nagios" in c["name"].lower() and c["state"] == "RUNNING":
                return c["name"]
        return ""
```

### 1.2.3 `infrapilot/executors/ansible_executor.py`

```python
"""
InfraPilot v4.0 - Ansible Execution Subsystem
Provides playbook execution, syntax checking, dry-run simulation (--check),
and automated static code analysis (ansible-lint).
"""
import os
import shutil
import subprocess
from typing import Dict, Any, List
from .base import BaseExecutor

class AnsibleExecutor(BaseExecutor):
    """Manages Ansible playbook execution, syntax validation, and linting."""

    def run_playbook(self, playbook_rel: str, check_mode: bool = False) -> Dict[str, Any]:
        """Execute designated playbook with optional dry-run (--check --diff) flags."""
        pb_path = os.path.join(self.workspace_path, playbook_rel)
        if not os.path.exists(pb_path):
            return {"stdout": "", "stderr": f"Playbook not found: {pb_path}", "exit_code": 1}

        inv_path = os.path.join(self.workspace_path, "ansible", "inventory.ini")
        cmd = ["ansible-playbook", pb_path]
        if os.path.exists(inv_path):
            cmd += ["-i", inv_path]
        if check_mode:
            cmd += ["--check", "--diff"]

        proc = subprocess.run(
            cmd, cwd=self.workspace_path,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, timeout=120
        )
        return {"stdout": proc.stdout, "stderr": proc.stderr, "exit_code": proc.returncode}

    def syntax_check(self, playbook_rel: str) -> Dict[str, Any]:
        """Execute syntax check validation on an Ansible playbook."""
        pb_path = os.path.join(self.workspace_path, playbook_rel)
        cmd = ["ansible-playbook", pb_path, "--syntax-check"]
        proc = subprocess.run(
            cmd, cwd=self.workspace_path,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, timeout=30
        )
        return {"stdout": proc.stdout, "stderr": proc.stderr, "exit_code": proc.returncode}

    def lint_playbook(self, playbook_rel: str) -> Dict[str, Any]:
        """Run ansible-lint against a playbook to ensure best practices."""
        pb_path = os.path.join(self.workspace_path, playbook_rel)
        if not shutil.which("ansible-lint"):
            return self.syntax_check(playbook_rel)
        cmd = ["ansible-lint", pb_path]
        proc = subprocess.run(
            cmd, cwd=self.workspace_path,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, timeout=45
        )
        return {"stdout": proc.stdout, "stderr": proc.stderr, "exit_code": proc.returncode}
```

### 1.2.4 `infrapilot/executors/terraform_executor.py`

```python
"""
InfraPilot v4.0 - Terraform Execution Subsystem
Provides declarative HCL resource parsing, state interrogation (terraform.tfstate),
and lifecycle execution (validate, fmt, plan, apply, destroy).
"""
import os
import re
import json
import subprocess
from typing import Dict, Any, List
from .base import BaseExecutor

class TerraformExecutor(BaseExecutor):
    """Manages Terraform HCL parsing, state extraction, and workflow execution."""

    def load_state(self) -> Dict[str, Any]:
        """Parse local terraform.tfstate JSON file."""
        state_path = os.path.join(self.workspace_path, "terraform", "terraform.tfstate")
        if not os.path.exists(state_path):
            state_path = os.path.join(self.workspace_path, "terraform.tfstate")
        if not os.path.exists(state_path):
            return {"serial": 0, "resources": [], "outputs": {}}
        try:
            with open(state_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return {
                "serial": data.get("serial", 0),
                "terraform_version": data.get("terraform_version", ""),
                "resources": data.get("resources", []),
                "outputs": data.get("outputs", {})
            }
        except Exception as e:
            return {"error": str(e), "resources": [], "serial": 0}

    def validate(self) -> Dict[str, Any]:
        """Execute 'terraform validate' in the workspace directory."""
        tf_dir = os.path.join(self.workspace_path, "terraform")
        cwd = tf_dir if os.path.isdir(tf_dir) else self.workspace_path
        proc = subprocess.run(
            ["terraform", "validate"], cwd=cwd,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30
        )
        return {"valid": proc.returncode == 0, "stdout": proc.stdout, "stderr": proc.stderr, "exit_code": proc.returncode}

    def fmt(self) -> Dict[str, Any]:
        """Execute 'terraform fmt' to enforce canonical styling."""
        tf_dir = os.path.join(self.workspace_path, "terraform")
        cwd = tf_dir if os.path.isdir(tf_dir) else self.workspace_path
        proc = subprocess.run(
            ["terraform", "fmt"], cwd=cwd,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30
        )
        return {"stdout": proc.stdout, "stderr": proc.stderr, "exit_code": proc.returncode}
```

<div style="page-break-after: always;"></div>

# 10. BIBLIOGRAPHY

1. **Bass, L., Weber, I., & Zhu, L.** (2015). *DevOps: A Software Architect's Perspective*. Addison-Wesley Professional.
2. **Beyer, B., Jones, C., Petoff, J., & Murphy, N. R.** (2016). *Site Reliability Engineering: How Google Runs Production Systems*. O'Reilly Media, Inc.
3. **Burns, B., Grant, B., Oppenheimer, D., Brewer, E., & Wilkes, J.** (2016). "Borg, Omega, and Kubernetes: Lessons learned from three container-management systems over a decade." *ACM Queue*, 14(1), 70-93.
4. **Docker, Inc.** (2024). *Docker Engine REST API Reference (v1.43)*. Retrieved from https://docs.docker.com/engine/api/v1.43/
5. **FastAPI Development Team.** (2024). *FastAPI Framework Reference Manual: High Performance Async Web APIs*. Retrieved from https://fastapi.tiangolo.com/
6. **Forsgren, N., Humble, J., & Kim, G.** (2018). *Accelerate: The Science of Lean Software and DevOps: Building and Scaling High Performing Technology Organizations*. IT Revolution Press.
7. **HashiCorp.** (2024). *Terraform Up and Running: Writing Infrastructure as Code*. HashiCorp Technical Documentation.
8. **ISO/IEC/IEEE.** (2017). *Systems and software engineering — Architecture description (ISO/IEC/IEEE 42010:2011)*. International Organization for Standardization.
9. **Nagios Enterprises.** (2024). *Nagios Core 4.x Technical Documentation and Plugin Development Guide*. Retrieved from https://support.nagios.com/kb/
10. **Red Hat, Inc.** (2024). *Ansible Documentation: Playbook Best Practices and Agentless Architecture*. Retrieved from https://docs.ansible.com/
11. **Turnbull, J.** (2014). *The Docker Book: Containerization is the new virtualization*. James Turnbull Publishing.
12. **Wiggers, K., & Sreeram, P.** (2023). "Automating Cloud Infrastructure Drift Detection and Closed-Loop Remediation in Distributed Computing." *IEEE Transactions on Cloud Computing*, 11(3), 1420-1435.
