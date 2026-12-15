# Correctness test: a bad account should give 6 findings and a good account 0
from checks import scan_account
bad_account = {
    "name": "tgbadstorage01",
    "resourceGroup": "rg-detective-control-test",
    "id": "/subscriptions/test/tgbadstorage01",
    "properties": {
        "allowBlobPublicAccess": True,
        "publicNetworkAccess": "Enabled",
        "minimumTlsVersion": "TLS1_0",
        "privateEndpointConnections": []
    },
    "containers": [
        {"name": "public-files", "publicAccess": "Blob"}
    ],
    "hasDiagnosticSettings": False
}
good_account = {
    "name": "tggoodstorage02",
    "resourceGroup": "rg-detective-control-test",
    "id": "/subscriptions/test/tggoodstorage02",
    "properties": {
        "allowBlobPublicAccess": False,
        "publicNetworkAccess": "Disabled",
        "minimumTlsVersion": "TLS1_2",
        "privateEndpointConnections": [{"id": "/subscriptions/test/resourceGroups/rg-detective-control-test/providers/Microsoft.Network/privateEndpoints/pe-tggoodstorage02"}]
    },
    "containers": [
        {"name": "private-files", "publicAccess": "None"}
    ],
    "hasDiagnosticSettings": True
}
print(len(scan_account(bad_account)))
print(len(scan_account(good_account)))