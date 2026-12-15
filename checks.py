# The six security checks and scan_account(), which runs all of them on one account

def check_public_blob_access(account):
    if account.get('properties', {}).get('allowBlobPublicAccess') is True:
        return {
            "finding": "Storage account allows blob public access",
            "remediation": "Disable anonymous blob access at the storage account level and review container ACLs."
            }
    else:
        return None
    
def check_public_network_access(account):
    if account.get('properties', {}).get('publicNetworkAccess') != "Disabled":
        return {
            "finding": "Storage account allows public network access",
            "remediation": "Disable public network access where possible and use private endpoints."
            }
    else:
        return None
    
def check_minimum_tls_version(account):
    if account.get('properties', {}).get('minimumTlsVersion') != "TLS1_2":
        return {
            "finding": "Storage account does not enforce minimum TLS version 1.2",
            "remediation": "Set the minimum TLS version to TLS1_2 to enforce modern encryption standards."
            }
    else:
        return None
    
def check_private_endpoints(account):
    if not account.get('properties', {}).get('privateEndpointConnections'):
        return {
            "finding": "Storage account has no private endpoint connections",
            "remediation": "Configure a private endpoint to restrict access to the storage account over a private network path."
            }
    else:
        return None
    
def check_blob_container_public_access(account):
    containers_list = account.get('containers', [])
    findings = []
    for container in containers_list:
        if container.get('publicAccess') in ("Blob", "Container"):
            findings.append({
                "finding": f"Blob container '{container.get('name')}' has public access set to '{container.get('publicAccess')}'.",
                "remediation": "Set container public access level to 'Private (no anonymous access)'.",
            })
    return findings

def check_diagnostic_settings(account):
    if not account.get('hasDiagnosticSettings'):
        return {
            "finding": "Storage account is missing diagnostic settings.",
            "remediation": "Configure diagnostic settings to send logs and metrics to a Log Analytics workspace, storage account, or event hub.",
        }
    else:
        return None

def scan_account(account):
    findings = []
    
    # Check for public blob access
    public_blob_access_finding = check_public_blob_access(account)
    if public_blob_access_finding:
        findings.append(public_blob_access_finding)
    
    # Check for public network access
    public_network_access_finding = check_public_network_access(account)
    if public_network_access_finding:
        findings.append(public_network_access_finding)
    
    # Check for minimum TLS version
    minimum_tls_version_finding = check_minimum_tls_version(account)
    if minimum_tls_version_finding:
        findings.append(minimum_tls_version_finding)
    
    # Check for private endpoints
    private_endpoints_finding = check_private_endpoints(account)
    if private_endpoints_finding:
        findings.append(private_endpoints_finding)
    
    # Check for blob container public access
    blob_container_findings = check_blob_container_public_access(account)
    findings.extend(blob_container_findings)
    
    # Check for diagnostic settings
    diagnostic_settings_finding = check_diagnostic_settings(account)
    if diagnostic_settings_finding:
        findings.append(diagnostic_settings_finding)
    
    return findings