# scanners/iam_scanner.py
from googleapiclient.discovery import build


class IamScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        self.crm = build("cloudresourcemanager", "v3", cache_discovery=False)
        self.iam = build("iam", "v1", cache_discovery=False)

    def scan(self):
        results = []

        # ---------------------------------------------------
        # 1. Fetch IAM Policy (Roles → Members bindings)
        # ---------------------------------------------------
        try:
            policy_request = self.crm.projects().getIamPolicy(
                resource=f"projects/{self.project_id}",
                body={}
            )
            policy = policy_request.execute()

            for binding in policy.get("bindings", []):
                role = binding.get("role")
                members = binding.get("members", [])

                for m in members:
                    results.append({
                        "service": "iam",
                        "type": "binding",
                        "role": role,
                        "member": m,
                        "issue": "iam_binding_found"
                    })

        except Exception as e:
            results.append({
                "service": "iam",
                "type": "binding_error",
                "error": str(e),
                "issue": "iam_policy_read_failed"
            })

        # ---------------------------------------------------
        # 2. List Service Accounts
        # ---------------------------------------------------
        try:
            sa_req = self.iam.projects().serviceAccounts().list(
                name=f"projects/{self.project_id}"
            )
            sa_resp = sa_req.execute()

            for sa in sa_resp.get("accounts", []):
                results.append({
                    "service": "iam",
                    "type": "service_account",
                    "name": sa.get("name"),
                    "email": sa.get("email"),
                    "displayName": sa.get("displayName"),
                    "issue": "service_account_found"
                })

        except Exception as e:
            results.append({
                "service": "iam",
                "type": "service_account_error",
                "error": str(e),
                "issue": "iam_service_accounts_read_failed"
            })

        return results
