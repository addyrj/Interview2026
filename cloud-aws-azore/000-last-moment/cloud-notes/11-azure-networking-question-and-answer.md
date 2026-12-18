# Azure Networking Q&A

## Important scenario Q&A

**Q. A private Azure endpoint resolves to a public address from the app. What do you inspect?**

**A.** Check DNS zone association, resolver path and network integration from the workload. Verify it reaches the correct private address.

## [205. Azure Virtual Network (VNet)](../../cloud-notes/11-azure-networking/205-azure-virtual-network-vnet.md)

**Q1. [Easy] What is a VNet?**

**A.** Azure's private, isolated network, like an AWS VPC.

**Q2. [Medium] Are VNets global?**

**A.** No, regional; connect regions via global VNet peering.

**Q3. [Hard] How do you design a hub-and-spoke?**

**A.** Hub VNet holds Firewall/VPN/DNS; spoke VNets peer to hub with UDRs sending traffic through the firewall.

## [206. Subnets in Azure](../../cloud-notes/11-azure-networking/206-subnets-in-azure.md)

**Q1. [Easy] What is a subnet?**

**A.** A range of IPs inside a VNet for placing resources.

**Q2. [Medium] How many IPs does Azure reserve per subnet?**

**A.** Five.

**Q3. [Hard] What is subnet delegation?**

**A.** Giving a service (e.g. Microsoft.Web/serverFarms) exclusive control to inject its resources into a subnet.

## [207. Network Security Groups (NSG)](../../cloud-notes/11-azure-networking/207-network-security-groups-nsg.md)

**Q1. [Easy] What is an NSG?**

**A.** A stateful allow/deny rule set for network traffic.

**Q2. [Medium] Subnet NSG and NIC NSG both exist, which applies?**

**A.** Both; inbound hits subnet NSG then NIC NSG, outbound the reverse; both must allow.

**Q3. [Hard] NSG vs Azure Firewall?**

**A.** NSG is free L3/L4 filtering per subnet/NIC; Firewall is a central L3-L7 service with FQDN filtering, threat intel and logging.

## [208. Azure Firewall](../../cloud-notes/11-azure-networking/208-azure-firewall.md)

**Q1. [Easy] What is Azure Firewall?**

**A.** A managed stateful firewall service in Azure.

**Q2. [Medium] Rule processing order?**

**A.** DNAT, then network rules, then application rules.

**Q3. [Hard] Hub-and-spoke egress design?**

**A.** Firewall in hub, UDRs in spokes, peering with "use remote gateway/forwarded traffic" settings, and diagnostic logs to Log Analytics.

## [209. Azure Load Balancer](../../cloud-notes/11-azure-networking/209-azure-load-balancer.md)

**Q1. [Easy] Which OSI layer does Azure LB work at?**

**A.** Layer 4.

**Q2. [Medium] Public vs internal LB?**

**A.** Public has a public frontend IP; internal uses a private IP inside a VNet for tier-to-tier traffic.

**Q3. [Hard] How do you get zone resilience?**

**A.** Standard SKU with zone-redundant frontend and backends spread across zones.

## [210. Azure Application Gateway](../../cloud-notes/11-azure-networking/210-azure-application-gateway.md)

**Q1. [Easy] Application Gateway vs Load Balancer?**

**A.** App Gateway is L7 (HTTP aware), LB is L4.

**Q2. [Medium] How do you route /api and /ml differently?**

**A.** URL path map with separate backend pools and HTTP settings.

**Q3. [Hard] Global multi-region web app?**

**A.** Put Front Door in front for global routing, with an App Gateway (WAF) per region.

## [211. Azure Front Door (CDN + LB)](../../cloud-notes/11-azure-networking/211-azure-front-door-cdn-lb.md)

**Q1. [Easy] What is Front Door?**

**A.** Global L7 CDN + load balancer + WAF.

**Q2. [Medium] Front Door vs Traffic Manager?**

**A.** Front Door proxies traffic at the edge (HTTP); Traffic Manager is DNS-based routing for any protocol.

**Q3. [Hard] How do you make origins private?**

**A.** Premium tier with Private Link origins, or lock origin to the Front Door service tag plus FDID header check.

## [212. Azure DNS](../../cloud-notes/11-azure-networking/212-azure-dns.md)

**Q1. [Easy] What is Azure DNS?**

**A.** Hosting for DNS zones on Azure, like Route 53 zones.

**Q2. [Medium] What are alias records?**

**A.** Records that reference an Azure resource directly and update with it.

**Q3. [Hard] How does private DNS work with private endpoints?**

**A.** A `privatelink.*` private zone is linked to the VNet so the service FQDN resolves to the private IP.

## [213. VNet Peering](../../cloud-notes/11-azure-networking/213-vnet-peering.md)

**Q1. [Easy] What is VNet peering?**

**A.** Private connectivity between two VNets.

**Q2. [Medium] Is it transitive?**

**A.** No; route via a hub firewall/NVA or use Virtual WAN.

**Q3. [Hard] How do spokes use the hub's VPN gateway?**

**A.** Enable "allow gateway transit" on the hub side and "use remote gateways" on spokes.

## [214. Azure VPN Gateway](../../cloud-notes/11-azure-networking/214-azure-vpn-gateway.md)

**Q1. [Easy] What is VPN Gateway?**

**A.** Managed gateway for IPsec VPNs to Azure.

**Q2. [Medium] VPN vs ExpressRoute?**

**A.** VPN runs over the public internet encrypted; ExpressRoute is a private dedicated circuit.

**Q3. [Hard] How to get HA?**

**A.** Active-active gateway with zone-redundant SKUs (AZ), two on-prem devices and BGP.

## [215. Azure ExpressRoute](../../cloud-notes/11-azure-networking/215-azure-expressroute.md)

**Q1. [Easy] What is ExpressRoute?**

**A.** Private dedicated link to Azure, like Direct Connect.

**Q2. [Medium] ExpressRoute vs VPN?**

**A.** Private, higher bandwidth, steadier latency vs cheap, quick, internet-based.

**Q3. [Hard] How to design resilient hybrid?**

**A.** Two circuits in different peering locations, zone-redundant gateway, VPN as backup via BGP.

## [216. Private Endpoints](../../cloud-notes/11-azure-networking/216-private-endpoints.md)

**Q1. [Easy] What is a Private Endpoint?**

**A.** A private IP in your VNet for a PaaS resource.

**Q2. [Medium] Private vs Service Endpoint?**

**A.** Private Endpoint gives a private IP per resource and is reachable from on-prem; Service Endpoint keeps the public IP but restricts access to your subnet.

**Q3. [Hard] On-prem DNS resolution?**

**A.** Forward the privatelink zone to Azure DNS Private Resolver or a DNS forwarder in the VNet (168.63.129.16 is only reachable inside Azure).

## [217. Service Endpoints](../../cloud-notes/11-azure-networking/217-service-endpoints.md)

**Q1. [Easy] What is a service endpoint?**

**A.** A subnet-level feature to reach PaaS over the backbone and restrict access to the subnet.

**Q2. [Medium] Does the service get a private IP?**

**A.** No, it keeps its public IP.

**Q3. [Hard] When prefer Private Endpoint?**

**A.** When you need on-prem reachability, per-resource granularity, or to fully disable public access (exfiltration protection).

## [218. Azure DDoS Protection](../../cloud-notes/11-azure-networking/218-azure-ddos-protection.md)

**Q1. [Easy] AWS equivalent?**

**A.** AWS Shield.

**Q2. [Medium] Is any protection free?**

**A.** Yes, platform-level infrastructure protection applies to all Azure public IPs.

**Q3. [Hard] Full-stack design?**

**A.** Front Door + WAF at the edge, DDoS Protection on VNet public IPs, autoscaling, alerts on DDoS metrics.
