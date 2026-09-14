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
$missingUsers = foreach ($user in Import-Csv (Join-Path $adRoot 'users.csv')) {
    if (-not (Get-ADUser -Filter "SamAccountName -eq '$($user.username)'")) { $user.username }
}
$missingServiceAccounts = foreach ($account in Import-Csv (Join-Path $adRoot 'service-accounts.csv')) {
    if (-not (Get-ADUser -Filter "SamAccountName -eq '$($account.sam_account_name)'")) { $account.sam_account_name }
}
$missingMemberships = foreach ($membership in Import-Csv (Join-Path $adRoot 'group-memberships.csv')) {
    $member = Get-ADGroupMember -Identity $membership.group_name | Where-Object { $_.SamAccountName -eq $membership.username }
    if (-not $member) { "$($membership.group_name):$($membership.username)" }
}
$result = [ordered]@{
    domain = $DomainName
    missing_ous = @($missingOus)
    missing_groups = @($missingGroups)
    missing_users = @($missingUsers)
    missing_service_accounts = @($missingServiceAccounts)
    missing_group_memberships = @($missingMemberships)
}
if ($result.missing_ous.Count -gt 0 -or $result.missing_groups.Count -gt 0 -or $result.missing_users.Count -gt 0 -or $result.missing_service_accounts.Count -gt 0 -or $result.missing_group_memberships.Count -gt 0) {
    throw "Directory validation failed: $($result | ConvertTo-Json -Compress)"
}
$result | ConvertTo-Json
