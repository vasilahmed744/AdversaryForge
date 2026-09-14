[CmdletBinding()]
param([string]$RuntimeProfilePath = (Join-Path $PSScriptRoot '..\config\lab-runtime.psd1'))

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\powershell\common\AdversaryForge.Common.psm1') -Force
Import-Module ActiveDirectory, DnsServer

$profile = Import-AfRuntimeProfile -Path $RuntimeProfilePath
Assert-AfHostname -ExpectedHostname $profile.DC01.Hostname
Assert-AfDomain -ExpectedDomain $profile.DomainName
Assert-AfIPv4Configuration -ExpectedIPv4 $profile.DC01.IPv4Address -ExpectedPrefixLength $profile.DC01.PrefixLength -ExpectedDnsServer $profile.DC01.DnsServer -ExpectedGateway $profile.DC01.DefaultGateway

$domain = Get-ADDomain
$forest = Get-ADForest
$domainController = Get-ADDomainController -Identity $profile.DC01.Hostname
$dnsAnswer = Resolve-DnsName "dc01.$($profile.DomainName)" -Server $profile.DC01.DnsServer -Type A -ErrorAction Stop
$result = [ordered]@{
    hostname = $env:COMPUTERNAME
    domain = $domain.DNSRoot
    netbios = $domain.NetBIOSName
    forest = $forest.Name
    domain_controller = $domainController.HostName
    is_domain_controller = $null -ne $domainController
    ad_ds_service = (Get-Service NTDS).Status -eq 'Running'
    dns_service = (Get-Service DNS).Status -eq 'Running'
    dns_dc01 = $dnsAnswer.IPAddress -contains $profile.DC01.IPv4Address
}
if ($result.domain -ne $profile.DomainName -or $result.netbios -ne $profile.NetBiosName -or -not $result.ad_ds_service -or -not $result.dns_service -or -not $result.dns_dc01) {
    throw "DC01 validation failed: $($result | ConvertTo-Json -Compress)"
}
$result | ConvertTo-Json
