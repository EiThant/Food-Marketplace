from pathlib import Path

# Main project directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Functionality A
WORKER_A_DIR = PROJECT_ROOT / "worker-a"

# Functionality B
WORKER_B_DIR = PROJECT_ROOT / "workers" / "functionality_b"

# Shared SQLite database
DATABASE_PATH = PROJECT_ROOT / "workers" / "products.db"

# Integration test process
PROCESS_ID = "BRFN_Group32_WorkerB_IntegrationTest"

# Customer order confirmation message
ORDER_MESSAGE = "BRFNGroup32TestCustomerOrderConfirmed"