[CmdletBinding()]
param([string]$DomainName = 'ferrow.local')

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\common\AdversaryForge.Common.psm1') -Force
Import-Module ActiveDirectory
Assert-AfDomain -ExpectedDomain $DomainName

$repositoryRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..\..')).Path
$adRoot = Join-Path $repositoryRoot 'infra\active-directory'
$domainDn = (Get-ADDomain).DistinguishedName
$expectedOus = @('Users', 'Users/Engineering', 'Users/Research', 'Users/IT', 'Users/Finance', 'Users/HR', 'Users/Operations', 'Users/Management', 'Groups', 'Service Accounts', 'Workstations', 'Servers', 'Disabled Accounts')
$missingOus = foreach ($path in $expectedOus) {
    $dn = $domainDn
    $segments = $path.Split('/')
    for ($index = $segments.Length - 1; $index -ge 0; $index--) { $dn = "OU=$($segments[$index]),$dn" }
    if (-not (Get-ADOrganizationalUnit -Identity $dn -ErrorAction SilentlyContinue)) { $path }
}
$missingGroups = foreach ($group in Import-Csv (Join-Path $adRoot 'groups.csv')) {
    if (-not (Get-ADGroup -Filter "SamAccountName -eq '$($group.group_name)'")) { $group.group_name }
}
[ordered]@{
    domain = $DomainName
    missing_ous = @($missingOus)
    missing_groups = @($missingGroups)
    expected_users = @(Import-Csv (Join-Path $adRoot 'users.csv')).Count
} | ConvertTo-Json
