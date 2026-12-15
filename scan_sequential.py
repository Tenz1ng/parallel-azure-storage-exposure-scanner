#Sequential baseline: loads and checks all accounts in one process

import json
import sys
import time
from checks import scan_account

filename = sys.argv[1]
start_time = time.perf_counter()
with open(filename, 'r') as f:
    accounts = json.load(f)
total_findings = 0
for account in accounts:
    findings = scan_account(account)
    total_findings += len(findings)
end_time = time.perf_counter()
print(f"Scanned {len(accounts)} accounts in {end_time - start_time:.4f} seconds. Total findings: {total_findings}.")