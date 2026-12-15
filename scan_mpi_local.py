# MPI design B: each rank loads its own part file (no scatter), results combined with reduce

import json
import sys
from mpi4py import MPI
from checks import scan_account

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

comm.Barrier()
start_time = MPI.Wtime()
base = sys.argv[1].replace(".json", "")
my_file = f"{base}_p{size}_{rank}.json"
with open(my_file, 'r') as f:
    my_accounts = json.load(f)
local_findings = 0
for account in my_accounts:
    findings = scan_account(account)
    local_findings += len(findings)
total_findings = comm.reduce(local_findings, op=MPI.SUM, root=0)
total_accounts = comm.reduce(len(my_accounts), op=MPI.SUM, root=0)
comm.Barrier()
end_time = MPI.Wtime()

if rank == 0:
    print(f"Scanned {total_accounts} accounts in {end_time - start_time:.4f} seconds. Total findings: {total_findings}. Size of MPI world: {size}.")
