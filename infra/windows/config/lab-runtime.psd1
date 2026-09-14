@{
    # Non-secret current VMware host-only profile. The conceptual enterprise subnet remains 10.10.20.0/24.
    DomainName = 'ferrow.local'
    NetBiosName = 'FERROW'
    InternalSubnet = '192.168.210.0/24'
    DC01 = @{ Hostname = 'DC01'; IPv4Address = '192.168.210.133'; PrefixLength = 24; DnsServer = '192.168.210.133'; DefaultGateway = '' }
    WS01 = @{ Hostname = 'WS01'; PrefixLength = 24; DnsServer = '192.168.210.133' }
}
