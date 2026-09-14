[CmdletBinding()]
param(
    [switch]$CreateUsers,
    [switch]$CreateServiceAccounts,
    [securestring]$InitialUserPassword,
    [securestring]$ServiceAccountPassword
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\powershell\common\AdversaryForge.Common.psm1') -Force
Import-Module ActiveDirectory

Test-AfAdministrator
Assert-AfHostname -ExpectedHostname 'DC01'
Assert-AfDomain -ExpectedDomain 'ferrow.local'
$repositoryRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
$adRoot = Join-Path $repositoryRoot 'infra\active-directory'
$domainDn = (Get-ADDomain).DistinguishedName

$ouPaths = @('Users', 'Users/Engineering', 'Users/Research', 'Users/IT', 'Users/Finance', 'Users/HR', 'Users/Operations', 'Users/Management', 'Groups', 'Service Accounts', 'Workstations', 'Servers', 'Disabled Accounts')
foreach ($path in $ouPaths) {
    $parentDn = $domainDn
    $segments = $path.Split('/')
    for ($index = $segments.Length - 1; $index -ge 0; $index--) { $parentDn = "OU=$($segments[$index]),$parentDn" }
    if (-not (Get-ADOrganizationalUnit -Identity $parentDn -ErrorAction SilentlyContinue)) {
        $leaf = $segments[-1]
        if ($segments.Length -eq 1) {
            $parentPath = $domainDn
        }
        else {
            $parentParts = $segments[0..($segments.Length - 2)] | ForEach-Object { "OU=$_" }
            $parentPath = "$(($parentParts -join ',')),$domainDn"
        }
        New-ADOrganizationalUnit -Name $leaf -Path $parentPath -ProtectedFromAccidentalDeletion $true | Out-Null
    }
}

$groupsPath = "OU=Groups,$domainDn"
foreach ($group in Import-Csv (Join-Path $adRoot 'groups.csv')) {
    if (-not (Get-ADGroup -Filter "SamAccountName -eq '$($group.group_name)'")) {
        New-ADGroup -Name $group.group_name -SamAccountName $group.group_name -GroupScope $group.scope -GroupCategory $group.category -Path $groupsPath -Description $group.description | Out-Null
    }
}

if ($CreateUsers) {
    if (-not $InitialUserPassword) { throw 'Provide -InitialUserPassword securely when -CreateUsers is selected.' }
    foreach ($user in Import-Csv (Join-Path $adRoot 'users.csv')) {
        if (-not (Get-ADUser -Filter "SamAccountName -eq '$($user.username)'")) {
            $path = "OU=$($user.ou_path.Split('/')[-1]),OU=Users,$domainDn"
            New-ADUser -Name $user.display_name -SamAccountName $user.username -UserPrincipalName $user.email -GivenName $user.given_name -Surname $user.surname -Department $user.department -Title $user.title -Path $path -AccountPassword $InitialUserPassword -ChangePasswordAtLogon $true -Enabled ([bool]::Parse($user.enabled)) | Out-Null
        }
    }
    foreach ($group in Import-Csv (Join-Path $adRoot 'groups.csv')) {
        $owner = Get-ADUser -Filter "SamAccountName -eq '$($group.managed_by)'"
        if ($owner) { Set-ADGroup -Identity $group.group_name -ManagedBy $owner.DistinguishedName }
    }
    foreach ($membership in Import-Csv (Join-Path $adRoot 'group-memberships.csv')) {
        $memberExists = Get-ADGroupMember -Identity $membership.group_name | Where-Object { $_.SamAccountName -eq $membership.username }
        if (-not $memberExists) { Add-ADGroupMember -Identity $membership.group_name -Members $membership.username }
    }
}

if ($CreateServiceAccounts) {
    if (-not $ServiceAccountPassword) { throw 'Provide -ServiceAccountPassword securely when -CreateServiceAccounts is selected.' }
    foreach ($account in Import-Csv (Join-Path $adRoot 'service-accounts.csv')) {
        if (-not (Get-ADUser -Filter "SamAccountName -eq '$($account.sam_account_name)'")) {
            New-ADUser -Name $account.display_name -SamAccountName $account.sam_account_name -Path "OU=Service Accounts,$domainDn" -AccountPassword $ServiceAccountPassword -Enabled $true -ChangePasswordAtLogon $false -PasswordNeverExpires $false -Description $account.host_or_service | Out-Null
        }
    }
}
Write-AfProvisioningEvent -Event 'directory_provisioning_completed' -Result 'success' -Fields @{ create_users = [bool]$CreateUsers; create_service_accounts = [bool]$CreateServiceAccounts }
