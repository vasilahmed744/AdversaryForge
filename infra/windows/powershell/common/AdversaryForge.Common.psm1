Set-StrictMode -Version Latest

function Test-AfAdministrator {
    [CmdletBinding()]
    param()

    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        throw 'Run this script in an elevated PowerShell session on the dedicated AdversaryForge lab VM.'
    }
}

function Assert-AfHostname {
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$ExpectedHostname)

    if ($env:COMPUTERNAME -ne $ExpectedHostname) {
        throw "Refusing to continue: expected hostname $ExpectedHostname, found $env:COMPUTERNAME."
    }
}

function Assert-AfDomain {
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$ExpectedDomain)

    $domain = Get-ADDomain -ErrorAction Stop
    if ($domain.DNSRoot -ne $ExpectedDomain) {
        throw "Refusing to continue: expected domain $ExpectedDomain, found $($domain.DNSRoot)."
    }
}

function Write-AfProvisioningEvent {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$Event,
        [Parameter(Mandatory)][string]$Result,
        [hashtable]$Fields = @{}
    )

    $record = [ordered]@{
        timestamp = [DateTime]::UtcNow.ToString('o')
        component = 'adversaryforge-windows-provisioning'
        event = $Event
        result = $Result
    }
    foreach ($key in $Fields.Keys) { $record[$key] = $Fields[$key] }
    $record | ConvertTo-Json -Compress
}

Export-ModuleMember -Function Test-AfAdministrator, Assert-AfHostname, Assert-AfDomain, Write-AfProvisioningEvent
