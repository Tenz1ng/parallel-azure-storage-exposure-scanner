# Reads the Azure subscription ID from the AZURE_SUBSCRIPTION_ID environment variable

import os 

subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")