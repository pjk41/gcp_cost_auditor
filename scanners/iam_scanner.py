# scanners/iam_scanner.py
from googleapiclient.discovery import build

class IamScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        try:
            self.crm = build("cloudresourcemanager", "v3", cache_discovery=False)
            self.iam = build("iam", "v1", cache_discovery=False)
            self.init_error = None
        except Exception as e:
            self.crm = None
            self.iam = None
            self.init_error = str(e)

    def scan(self):
        if self.crm is None or self.iam is None:
            return [{
                "service": "IAM",
                "resource": "client_init",
                "issue": "client_initialization_failed",
                "details": self.init_error,
                "severity": "critical",
            }]

        results = []

        # IAM Policy
        try:
            policy = self.crm.projects().getIamPolicy(
                resource=f"projects/{self.project_id}", body={}
            ).execute()

            for binding in policy.get("bindings", []):
                role = binding.get("role")
                for m in binding.get("members", []):
                    results.append({
                        "service": "IAM",
                        "resource": m,
                        "issue": "role_binding_found",
                        "details": role,
                        "severity": "ok",
                    })
        except Exception as e:
            results.append({
                "service": "IAM",
                "resource": "policy",
                "issue": "policy_fetch_failed",
                "details": str(e),
                "severity": "critical",
            })

        # Service Accounts
        try:
            sa_resp = self.iam.projects().serviceAccounts().list(
                name=f"projects/{self.project_id}"
            ).execute()

            for sa in sa_resp.get("accounts", []):
                results.append({
                    "service": "IAM",
                    "resource": sa.get("email"),
                    "issue": "service_account_found",
                    "details": sa.get("displayName"),
                    "severity": "ok",
                })
        except Exception as e:
            results.append({
                "service": "IAM",
                "resource": "service_accounts",
                "issue": "list_failed",
                "details": str(e),
                "severity": "critical",
            })

        return results
