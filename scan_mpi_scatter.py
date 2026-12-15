# MPI design A: rank 0 loads the data and scatters it, results combined with reduce

import json
import sys
from mpi4py import MPI
from checks import scan_account

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

if (rank == 0):
    filename = sys.argv[1]
    with open(filename, 'r') as f:
        accounts = json.load(f)

    chunk_size = len(accounts) // size
    chunks = []
    for i in range(size):
        start = i * chunk_size
        if i == size - 1:
            end = len(accounts)
        else:
            end = start + chunk_size
        chunks.append(accounts[start:end])
else:
    accounts = None
    chunks = None

comm.Barrier()
start_time = MPI.Wtime()
my_accounts = comm.scatter(chunks, root=0)
local_findings = 0
for account in my_accounts:
    findings = scan_account(account)
    local_findings += len(findings)
total_findings = comm.reduce(local_findings, op=MPI.SUM, root=0)
comm.Barrier()
end_time = MPI.Wtime()

if rank == 0:
    print(f"Scanned {len(accounts)} accounts in {end_time - start_time:.4f} seconds. Total findings: {total_findings}.")

