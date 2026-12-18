"""Non-mutating planning catalogue. No cloud command is executed by the runner."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "samsitconcepts-studio-analytics"
GITOPS = ROOT / "samsitconcepts-studio-analytics-gitops"
INFRA = ROOT / "samsitconcepts-studio-analytics-infra"
SPECS = [
 ("Architecture and Foundation","Foundation",1,4,"1–2 h","Synthetic UI/API; architecture/ownership inventory and access request","aws.png","cicd.png"),
 ("Repository and Source Control","Source_Control",5,8,"1–2 h","Three independent local Git repositories; PR and immutable release metadata","cicd.png",None),
 ("Containerization and Amazon ECR","Docker_ECR",9,11,"2–3 h","Independent UI/API builds and immutable ECR candidate policy","m03-containers.png","m03-ecr.png"),
 ("Continuous Integration and DevSecOps","CI_DevSecOps",12,15,"3–4 h","CI/OIDC, source and supply-chain gates; no Kubernetes credentials","module04-ci.png","module04-identity.png"),
 ("Kubernetes Deployment and Configuration Management","Kubernetes",16,20,"3–4 h","Same digest pair across environment overlays; private backend and readiness","m05-kubernetes.png","m05-promotion.png"),
 ("Argo CD and GitOps Continuous Deployment","ArgoCD",21,24,"2–3 h","Trusted CMP and Argo reconciliation/promotion; staged deployment","m06-argocd.png","m06-waves.png"),
 ("Workload Identity, Secrets and Application Security","Security",25,28,"3–4 h","Scoped workload identity, secrets, Aurora IAM and secure DEV","module07-identity.png","module07-security.png"),
 ("Database Migrations and Application Integrations","Integrations",29,32,"3–4 h","Forward-only migration and bounded AWS/Databricks synthetic integrations","module08-migration.png","module08-integrations.png"),
 ("Testing, Release Management and Production Readiness","Release_Management",33,36,"2–3 h","25 validation cases, release approval, deployment and recovery governance","module09-testing.png","module09-recovery.png"),
 ("Observability, Incident Management, Agile Delivery and Operational Handover","Operations",37,40,"3–4 h","Telemetry, 40 incident drills, Jira/KPI mapping, protected Terraform and handover","module10-observability.png","module10-delivery.png"),
]
STAGES = ("preflight","setup","implement","validate","evidence","cleanup")
def spec(n):
    title,slug,lo,hi,duration,outcome,diagram,diagram2=SPECS[n-1]
    return dict(module=n,title=title,slug=f"Project_{n:02d}_{slug}",labs=list(range(lo,hi+1)),duration=duration,outcome=outcome,diagrams=[d for d in (diagram,diagram2) if d])
def project(n): return ROOT/"projects"/spec(n)["slug"]
