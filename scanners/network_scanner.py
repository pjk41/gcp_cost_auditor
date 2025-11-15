# scanners/network_scanner.py

from googleapiclient.discovery import build

class NetworkScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        self.compute = build("compute", "v1", cache_discovery=False)

    def scan(self):
        results = []

        # 1. Networks
        networks = self.compute.networks().list(project=self.project_id).execute()
        for net in networks.get("items", []):
            results.append({
                "resource": net["name"],
                "type": "vpc_network",
                "auto_create_subnetworks": net.get("autoCreateSubnetworks"),
                "subnet_count": len(net.get("subnetworks", [])),
                "is_default": (net["name"] == "default"),
            })

        # 2. Subnets
        subnets = self.compute.subnetworks().aggregatedList(project=self.project_id).execute()
        for region, data in subnets.get("items", {}).items():
            for sub in data.get("subnetworks", []):
                results.append({
                    "resource": sub["name"],
                    "type": "subnetwork",
                    "region": sub["region"].split("/")[-1],
                    "ip_cidr_range": sub["ipCidrRange"],
                })

        # 3. Firewall rules
        fw_rules = self.compute.firewalls().list(project=self.project_id).execute()
        for fw in fw_rules.get("items", []):
            open_to_world = any("0.0.0.0/0" in src for src in fw.get("sourceRanges", []))
            results.append({
                "resource": fw["name"],
                "type": "firewall_rule",
                "direction": fw.get("direction"),
                "allowed": fw.get("allowed", []),
                "source_ranges": fw.get("sourceRanges", []),
                "open_to_world": open_to_world,
            })

        # 4. External IPs (unused)
        addresses = self.compute.addresses().aggregatedList(project=self.project_id).execute()
        for region, data in addresses.get("items", {}).items():
            for addr in data.get("addresses", []):
                if addr.get("status") == "RESERVED" and not addr.get("users"):
                    results.append({
                        "resource": addr["name"],
                        "type": "address",
                        "address": addr["address"],
                        "region": addr.get("region", "global").split("/")[-1],
                        "unused": True
                    })

        return results
