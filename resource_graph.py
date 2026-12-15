# Finds all storage accounts in the subscription with one Azure Resource Graph query

from azure.mgmt.resourcegraph import ResourceGraphClient
from azure.mgmt.resourcegraph.models import QueryRequest
from config import subscription_id

def discover_storage_accounts(credential, subscription_id):
    client = ResourceGraphClient(credential)
    query = QueryRequest(
        subscriptions =[subscription_id],
        query="Resources | where type =~ 'microsoft.storage/storageaccounts'"
    )
    result = client.resources(query)
    return result.data