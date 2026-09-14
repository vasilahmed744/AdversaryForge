@{
    # Current non-secret VMware host-only runtime profile. Change locally for another isolated lab.
    DomainName = 'ferrow.local'
    NetBiosName = 'FERROW'
    DC01 = @{
        Hostname = 'DC01'
        IPv4Address = '192.168.210.133'
        PrefixLength = 24
        DnsServer = '192.168.210.133'
        DefaultGateway = ''
    }
}
