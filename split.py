# Splits an accounts file into one part file per MPI process

import json
import sys

filename = sys.argv[1]
parts = int(sys.argv[2])
base = filename.replace(".json", "")

with open(filename, 'r') as f:
    accounts = json.load(f)

chunk_size = len(accounts) // parts
chunks = []
for i in range(parts):
    start = i * chunk_size
    if i == parts - 1:
        end = len(accounts)
    else:
        end = start + chunk_size
    chunks.append(accounts[start:end])

for i in range(parts):
    with open(f"{base}_p{parts}_{i}.json", 'w') as f:
        json.dump(chunks[i], f)