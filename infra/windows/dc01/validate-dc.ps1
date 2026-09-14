[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\powershell\common\AdversaryForge.Common.psm1') -Force
Import-Module ActiveDirectory, DnsServer
Assert-AfHostname -ExpectedHostname 'DC01'
Assert-AfDomain -ExpectedDomain 'ferrow.local'

$result = [ordered]@{
    domain = (Get-ADDomain).DNSRoot
    forest = (Get-ADForest).Name
    dns_dc01 = (Resolve-DnsName 'dc01.ferrow.local' -Type A -ErrorAction Stop).IPAddress -contains '10.10.20.10'
    ad_ds_service = (Get-Service NTDS).Status -eq 'Running'
    dns_service = (Get-Service DNS).Status -eq 'Running'
}
$result | ConvertTo-Json
