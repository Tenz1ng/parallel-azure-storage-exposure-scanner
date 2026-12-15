# Generates fake storage accounts (1 to 200 containers each) for scaling tests

import random
import json
import sys

def make_account(i):
    name = "storageaccount" + str(i)
    allow_blob_public_access = random.choice([True, False])
    public_network_access = random.choice(["Enabled", "Disabled"])
    minimum_tls_version = random.choice(["TLS1_0", "TLS1_1", "TLS1_2"])
    has_diagnostic_settings = random.choice([True, False])
    has_private_endpoint_connections = random.choice([True, False])
    if has_private_endpoint_connections:
        private_endpoint_connections = [{"id": f"/subscriptions/test/resourceGroups/rg-detective-control-test/providers/Microsoft.Network/privateEndpoints/pe-{name}"}]
    else:
        private_endpoint_connections = []
    num_containers = random.randint(1, 200)
    containers = []
    for j in range(num_containers):
        container_public_access = random.choice(["Blob", "Container", "None"])
        containers.append({"name": f"container-{j}", "publicAccess": container_public_access})
    return {
        "name": name,
        "resourceGroup": "rg-detective-control-test",
        "id": f"/subscriptions/test/{name}",
        "properties": {
            "allowBlobPublicAccess": allow_blob_public_access,
            "publicNetworkAccess": public_network_access,
            "minimumTlsVersion": minimum_tls_version,
            "privateEndpointConnections": private_endpoint_connections
        },
        "containers": containers,
        "hasDiagnosticSettings": has_diagnostic_settings
    }

def make_accounts(count):
    accounts = []
    for i in range(count):
        accounts.append(make_account(i))
    return accounts

count = int(sys.argv[1])
accounts = make_accounts(count)
with open(f"accounts_{count}.json", 'w') as f:
    json.dump(accounts, f)