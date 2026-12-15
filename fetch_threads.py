# Threaded fetch: splits accounts across threads (round-robin), start() and join()
import time
import threading
import sys
from azure.mgmt.storage import StorageManagementClient
from azure.mgmt.monitor import MonitorManagementClient
from azure_auth import get_credential
from resource_graph import discover_storage_accounts
from config import subscription_id
from checks import scan_account

credential = get_credential()
storage_client = StorageManagementClient(credential, subscription_id)
monitor_client = MonitorManagementClient(credential, subscription_id)

def fetch_details(account):
    resource_group_name = account.get("resourceGroup")
    account_name = account.get("name")
    account_id = account.get("id")
    containers = []
    for container in storage_client.blob_containers.list(resource_group_name, account_name):
        if container.public_access is None:
            public_access = "None"
        else:
            public_access = container.public_access.value
        containers.append({
            "name": container.name,
            "publicAccess": public_access
        })
    account["containers"] = containers

    settings = monitor_client.diagnostic_settings.list(resource_uri=account_id)
    settings_list = list(settings)
    if settings_list:
        account["hasDiagnosticSettings"] = True
    else:
        account["hasDiagnosticSettings"] = False

def worker(my_accounts):
    for account in my_accounts:
        fetch_details(account)

accounts = discover_storage_accounts(credential, subscription_id)
print(f"Discovered {len(accounts)} storage accounts.")
num_threads = int(sys.argv[1])
chunks = []
for i in range(num_threads):
    chunks.append([])

for i in range(len(accounts)):
    chunks[i % num_threads].append(accounts[i])
print([len(c) for c in chunks])
start_time = time.perf_counter()
threads = []
for chunk in chunks:
    t = threading.Thread(target=worker, args=(chunk,))
    t.start()
    threads.append(t)

for t in threads:
    t.join()

end_time = time.perf_counter()
for account in accounts:
    print(f"Account {account.get('name')} has {len(scan_account(account))} findings.")
print(f"Total time: {end_time - start_time:.2f} seconds.")