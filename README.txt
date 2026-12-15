PARALLEL AZURE STORAGE EXPOSURE SCANNER
=======================================

OVERVIEW
--------
This project scans Azure Storage accounts for six security
misconfigurations:

  1. Blob public access allowed at the account level
  2. Public network access not disabled
  3. Minimum TLS version below 1.2
  4. No private endpoint connections
  5. Blob containers with public access (Blob or Container)
  6. Missing diagnostic settings

The scanner has two stages, and each stage uses the parallel
technology that fits its kind of work.

  Stage: Fetch
    Kind of work: I/O-bound (waiting on the Azure API)
    Technology:   Python threading (pthreads on Linux)
    Why:          Threads release the GIL while waiting on the
                  network, so many requests can wait at once

  Stage: Check
    Kind of work: CPU-bound (running the 6 checks)
    Technology:   MPI (mpi4py)
    Why:          Separate processes each have their own
                  interpreter and GIL, so the checks really run
                  in parallel


FILES
-----
  checks.py             The 6 security checks and scan_account()
  test_checks.py        Correctness test: a bad account (6 findings)
                        and a good account (0 findings)
  generate.py           Generates synthetic storage accounts (1 to 200
                        containers each) for scaling experiments
  split.py              Splits a generated file into one part file
                        per MPI process
  scan_sequential.py    Sequential baseline for the check stage
  scan_mpi_scatter.py   MPI design A: rank 0 loads and scatters the
                        data (kept for comparison)
  scan_mpi_local.py     MPI design B: each rank loads its own part
                        file, results combined with reduce
                        (final design)
  fetch.py              Sequential fetch from the real Azure API
                        (baseline)
  fetch_threads.py      Threaded fetch from the real Azure API, with a
                        round-robin split of accounts across threads
  config.py             Reads AZURE_SUBSCRIPTION_ID
  azure_auth.py         Azure sign-in with DefaultAzureCredential
  resource_graph.py     Discovers storage accounts with Azure
                        Resource Graph


REQUIREMENTS
------------
  - Linux (tested on Ubuntu in WSL 2)
  - Python 3 with venv
  - Open MPI (tested with 4.1.6)
  - Azure CLI (only for the fetch stage)


SETUP
-----
  sudo apt install -y python3-venv python3-pip openmpi-bin libopenmpi-dev
  python3 -m venv venv
  source venv/bin/activate
  pip install -r requirements.txt

If you run as root, Open MPI also needs:

  export OMPI_ALLOW_RUN_AS_ROOT=1
  export OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1


HOW TO RUN
----------
Correctness test:

  python3 test_checks.py

  Expected output: 6 then 0.

Check stage (generated data):

  python3 generate.py 20000
  python3 split.py accounts_20000.json 4
  python3 scan_sequential.py accounts_20000.json
  mpiexec -n 4 python3 scan_mpi_local.py accounts_20000.json

  - The number given to split.py must match the number after -n.
  - For more processes than physical cores, add --use-hwthread-cpus
    to mpiexec.
  - Every version must report the same total number of findings.
    This is how correctness is verified.

Fetch stage (real Azure):

  az login --use-device-code
  export AZURE_SUBSCRIPTION_ID=$(az account show --query id -o tsv)
  python3 fetch.py
  python3 fetch_threads.py 8

  The number after fetch_threads.py is the number of threads. Keep it
  no larger than the number of storage accounts.


RESULTS SUMMARY
---------------
Test machine: Intel Core i7-1365U (2 performance cores + 8 efficiency
cores, 12 hardware threads).

Check stage, MPI design B, 20,000 accounts (load + scan, median of 5 runs):

  Processes        Time (s)    Speedup
  --------------   --------    -------
  1 (sequential)   2.1163      1.00x
  2                0.6595      3.21x
  4                0.5053      4.19x
  6                0.3984      5.31x
  8                0.4562      4.64x
  12               0.6864      3.08x

  All runs reported the same 1,391,055 findings.

Fetch stage, real Azure, 21 storage accounts (round-robin, median of 3 runs):

  Threads   Time (s)   Speedup
  -------   --------   -------
  1         9.04       1.00x
  2         5.94       1.52x
  4         4.58       1.97x
  8         3.28       2.76x
  16        3.93       2.30x
  21        4.29       2.11x