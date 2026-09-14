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

function Import-AfRuntimeProfile {
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$Path)

    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        throw "Runtime profile was not found: $Path"
    }
    $profile = Import-PowerShellDataFile -Path $Path
    foreach ($field in 'DomainName', 'NetBiosName', 'DC01') {
        if (-not $profile.ContainsKey($field)) { throw "Runtime profile is missing $field." }
    }
    foreach ($field in 'Hostname', 'IPv4Address', 'PrefixLength', 'DnsServer', 'DefaultGateway') {
        if (-not $profile.DC01.ContainsKey($field)) { throw "Runtime profile DC01 section is missing $field." }
    }
    return $profile
}

function Assert-AfIPv4Configuration {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$ExpectedIPv4,
        [Parameter(Mandatory)][int]$ExpectedPrefixLength,
        [Parameter(Mandatory)][string]$ExpectedDnsServer,
        [AllowNull()][string]$ExpectedGateway
    )

    $address = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction Stop | Where-Object {
        $_.IPAddress -eq $ExpectedIPv4 -and $_.PrefixLength -eq $ExpectedPrefixLength
    }
    if (-not $address) {
        throw "Expected static IPv4 configuration $ExpectedIPv4/$ExpectedPrefixLength was not found."
    }
    $interfaceIndex = $address[0].InterfaceIndex
    $dnsServers = (Get-DnsClientServerAddress -InterfaceIndex $interfaceIndex -AddressFamily IPv4 -ErrorAction Stop).ServerAddresses
    if ($dnsServers -notcontains $ExpectedDnsServer) {
        throw "Expected DNS server $ExpectedDnsServer is not configured on the DC01 adapter."
    }
    $defaultRoutes = @(Get-NetRoute -InterfaceIndex $interfaceIndex -DestinationPrefix '0.0.0.0/0' -ErrorAction SilentlyContinue)
    if ([string]::IsNullOrWhiteSpace($ExpectedGateway) -and $defaultRoutes.Count -gt 0) {
        throw 'Unexpected default gateway route exists; this VMware host-only profile requires no gateway.'
    }
    if (-not [string]::IsNullOrWhiteSpace($ExpectedGateway) -and ($defaultRoutes.NextHop -notcontains $ExpectedGateway)) {
        throw "Expected default gateway $ExpectedGateway was not found."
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

Export-ModuleMember -Function Test-AfAdministrator, Assert-AfHostname, Assert-AfDomain, Import-AfRuntimeProfile, Assert-AfIPv4Configuration, Write-AfProvisioningEvent
