# Docker Networking Q&A

## Important scenario Q&A

**Q. An app container can't connect to localhost for its database. What is localhost here?**

**A.** It refers to the app container. Verify service name, internal port and network membership, then check database readiness.

## [166. Docker Networking — Complete Guide](../../devops-notes/08-docker-networking/166-docker-networking-complete-guide.md)

**Q. Tricky interview question**

**Q:** Two containers are on the default bridge. `ping 172.17.0.3` works but `ping db` fails. Why, and what is the minimal fix?

**A.** The default `bridge` network does not provide automatic DNS-based name resolution (only legacy `--link`). IP connectivity works because both sit on the same bridge. Fix: create a user-defined bridge (`docker network create appnet`) and attach both containers to it; the embedded DNS at 127.0.0.11 then resolves names. Compose does this by default.

**Q1. What network drivers does Docker have?**

**A.** bridge (default, single host), host, none, overlay (multi-host/Swarm), macvlan (container gets a LAN MAC/IP), and ipvlan.

**Q2. How do containers on one network find each other?**

**A.** Embedded DNS server at 127.0.0.11 on user-defined networks resolves container names and network aliases.

**Q3. What does `-p 8080:80` do?**

**A.** Publishes container port 80 on host port 8080 using an iptables DNAT rule.

**Q4. What is `internal: true`?**

**A.** A network with no route to the outside; containers can talk to each other but not the internet.

**Q5. Difference between EXPOSE and -p?**

**A.** `EXPOSE` is documentation only; `-p` actually publishes the port.

## [167. Bridge Network (default)](../../devops-notes/08-docker-networking/167-bridge-network-default.md)

**Q. Tricky interview question**

**Q:** Containers A and B are on different user-defined bridges on the same host. Can A reach B by IP?

**A.** No by default. Docker installs iptables isolation rules between different bridge networks, so traffic is dropped. To allow it, attach one container to both networks (`docker network connect`), or put them on one network. This is exactly how you isolate tenants on one machine.

**Q1. Default bridge vs user-defined bridge?**

**A.** User-defined adds automatic DNS by container name, better isolation, on-the-fly attach/detach, and configurable options. Default bridge has none of these.

**Q2. What is docker0?**

**A.** The Linux bridge interface for the default bridge network, usually 172.17.0.1/16.

**Q3. How does a container reach the internet?**

**A.** Through the bridge gateway; iptables MASQUERADE NATs the source IP to the host's.

**Q4. How do you reach a host service from a container?**

**A.** Use `host.docker.internal` (Docker Desktop; on Linux add `extra_hosts: ["host.docker.internal:host-gateway"]`) or the bridge gateway IP.

**Q5. What is ICC?**

**A.** Inter-container communication; if disabled on a bridge, containers cannot talk to each other.

## [168. Host Network](../../devops-notes/08-docker-networking/168-host-network.md)

**Q. Tricky interview question**

**Q:** You switched your Node.js container to `network_mode: host` for speed. Now `docker compose up` shows your `db` service unreachable at `db:5432`. Why?

**A.** A host-mode container is outside Docker's user-defined networks, so Docker's embedded DNS (127.0.0.11) does not resolve service names for it. It must reach the DB through the host: either publish the DB on `127.0.0.1:5432` and connect to `localhost:5432`, or move everything back to a bridge network. Mixed setups are a common source of confusion.

**Q1. What is host networking?**

**A.** The container shares the host's network namespace; same IP, interfaces and ports; no NAT.

**Q2. Main benefits?**

**A.** Lower latency/overhead, no port mapping, access to real host interfaces, huge port ranges.

**Q3. Main risks?**

**A.** No network isolation, port conflicts, any listening port is directly exposed, bigger blast radius if compromised.

**Q4. Does `-p` work with host mode?**

**A.** No; it is ignored with a warning.

**Q5. Does host mode work on Docker Desktop?**

**A.** Historically no (runs inside a VM); recent versions have optional support. Always verify on Linux servers.

## [169. None Network](../../devops-notes/08-docker-networking/169-none-network.md)

**Q. Tricky interview question**

**Q:** A container runs with `--network none`. Can two such containers talk to each other through `localhost`?

**A.** No. Each container has its own network namespace, so each `lo` is private. Two `none` containers are completely separate. They can share data only through a shared volume or by sharing a namespace explicitly (`--network container:<name>`). Also, a process inside can still use Unix domain sockets on a shared volume, so a mounted `docker.sock` would be a serious escape path; never mount it into sandboxes.

**Q1. What does `--network none` provide?**

**A.** Only loopback; no external interfaces.

**Q2. When would you use it?**

**A.** Untrusted code execution, offline batch processing, security-sensitive transforms.

**Q3. How does a `none` container exchange data?**

**A.** Via volumes, stdin/stdout, or `docker cp`.

**Q4. Is it enough to secure untrusted code?**

**A.** No; combine with dropped capabilities, seccomp/AppArmor, read-only FS, resource limits, non-root.

**Q5. Can you attach a `none` container to another network later?**

**A.** `none` is meant to be exclusive and Docker restricts mixing it with other networks; the clean approach is to recreate the container with the network you want.

## [170. Overlay Network](../../devops-notes/08-docker-networking/170-overlay-network.md)

**Q. Tricky interview question**

Two containers are on the same overlay network on different nodes. Ping by name works, but TCP connections to a big payload hang while small requests succeed. Why?

**A.** VXLAN adds ~50 bytes of header, so the effective MTU drops (1500 to about 1450). If the underlying network (cloud, VPN) has a smaller MTU or blocks ICMP fragmentation-needed, large packets are dropped silently while small ones pass. Fix: set the overlay MTU (`--opt com.docker.network.driver.mtu=1400`), allow ICMP, and check that UDP 4789 is not rate limited.

**Q1. What is an overlay network?**

**A.** A multi-host virtual network created with the overlay driver. Containers on different Docker hosts communicate privately using VXLAN encapsulation; requires swarm mode.

**Q2. Which ports must be open for Swarm overlay?**

**A.** 2377/tcp (management), 7946/tcp and udp (gossip), 4789/udp (VXLAN data).

**Q3. How is DNS handled on overlay?**

**A.** Docker's embedded DNS (127.0.0.11) resolves service name to a virtual IP (default `vip` mode) or, with `endpoint_mode: dnsrr`, to all task IPs; `tasks.<service>` always returns task IPs.

**Q4. Overlay vs bridge?**

**A.** Bridge = one host, simple, fast. Overlay = many hosts, VXLAN overhead, needs Swarm. Both give name-based discovery on user-defined networks.

**Q5. What is the ingress network?**

**A.** A special overlay created by Swarm for the routing mesh; published ports on any node are load-balanced to service tasks on any node.

## [171. Macvlan Network](../../devops-notes/08-docker-networking/171-macvlan-network.md)

**Q. Tricky interview question**

Your container on macvlan can ping the router and other LAN PCs, but `ping` from the Docker host to the container fails. Is the container broken?

**A.** No. The Linux kernel does not allow a parent interface to talk to its own macvlan sub-interfaces, by design (traffic is isolated at L2). Fix by creating a macvlan shim interface on the host in bridge mode with a route to the container range, or run the test from another machine. Alternatively use **ipvlan L3** or a bridge if host-to-container access is required.

**Q1. What is macvlan?**

**A.** A Docker network driver that assigns each container a unique MAC and an IP on the physical network, making it a first-class LAN citizen without NAT.

**Q2. Macvlan vs ipvlan?**

**A.** Macvlan gives each container a distinct MAC. Ipvlan shares the parent's MAC and differentiates by IP, which helps when switches or clouds limit MAC counts. Ipvlan also has an L3 mode.

**Q3. Why can't the host reach macvlan containers?**

**A.** Kernel isolation between the parent NIC and its macvlan children. Use a shim interface.

**Q4. How do you use VLANs with macvlan?**

**A.** Set `parent=eth0.20` (802.1q sub-interface); containers then sit on VLAN 20.

**Q5. Drawbacks?**

**A.** Needs promiscuous mode/MAC allowance, can exhaust switch MAC tables, no port publishing, no built-in isolation from LAN, and usually unsupported on public clouds.

## [172. Custom Bridge Network](../../devops-notes/08-docker-networking/172-custom-bridge-network.md)

**Q. Tricky interview question**

`api` and `db` are both attached to `app-net`, yet `curl http://db:5432` from the host machine says "could not resolve host". Why?

**A.** Container names are resolved by Docker's embedded DNS (127.0.0.11), which is only available **inside containers** on user-defined networks. The host uses its own resolver. From the host you need the container IP (`docker inspect`) or a published port on localhost. For testing use `docker run --rm --network app-net ...` or `docker exec`.

**Q1. Default bridge vs custom bridge?**

**A.** Custom bridge has automatic DNS by name, better isolation, configurable subnet, live connect/disconnect. Default bridge has IP-only access and legacy `--link`.

**Q2. Can a container be on multiple bridges?**

**A.** Yes, with `docker network connect` or multiple entries under `networks:`; it gets one interface and IP per network.

**Q3. How do containers reach the internet?**

**A.** Via the bridge gateway and iptables MASQUERADE NAT on the host; `internal: true` removes that route.

**Q4. How do you avoid IP range conflicts?**

**A.** Set `--subnet`, or define `"default-address-pools"` in `/etc/docker/daemon.json`.

**Q5. What does enable_icc=false do?**

**A.** Blocks container-to-container traffic on that bridge unless explicit rules/links allow it, hardening lateral movement.

## [173. Container DNS Resolution](../../devops-notes/08-docker-networking/173-container-dns-resolution.md)

**Q. Tricky interview question**

You scale `worker` to 3 replicas and `nslookup worker` shows 3 IPs in changing order, but your Node client always hits the same one. Why?

**A.** Compose/bridge DNS uses **DNS round-robin**: it returns all IPs with order rotated, but clients typically use the first or cache the result (Node HTTP agents keep-alive sockets, libc caches in-process). Load balancing is therefore uneven. Use a real load balancer (Nginx, Traefik), Swarm VIP (`endpoint_mode: vip`), or disable keep-alive/re-resolve per request.

**Q1. What is 127.0.0.11?**

**A.** The address of Docker's embedded DNS server inside containers on user-defined networks.

**Q2. Why doesn't the default bridge resolve names?**

**A.** It doesn't use the embedded DNS; it copies the host's resolv.conf. Only `--link` (deprecated) added names.

**Q3. How do you give a container custom DNS servers?**

**A.** `docker run --dns 1.1.1.1`, Compose `dns:`, or `daemon.json`.

**Q4. How can containers have multiple names?**

**A.** Network aliases, service names, and container names all resolve.

**Q5. How does DNS differ in Swarm?**

**A.** A service name resolves to a VIP by default; `tasks.<service>` returns task IPs; `endpoint_mode: dnsrr` returns task IPs directly.

## [174. Network Aliases](../../devops-notes/08-docker-networking/174-network-aliases.md)

**Q. Tricky interview question**

Two containers both have alias `cache` on the same network. A client resolves `cache` 100 times and gets 50/50 results. Is this a load balancer?

**A.** Not really. It is DNS round-robin: order is rotated but there is no health checking, no weights, and clients that cache the result or hold keep-alive connections stick to one IP. If one container dies, DNS stops returning it only after Docker deregisters it, but clients with cached IPs still fail. Use a proxy (Nginx/HAProxy) or Swarm VIP for real balancing.

**Q1. What is a network alias?**

**A.** An additional DNS name for a container, scoped to one network, set via `--network-alias` or Compose `aliases`.

**Q2. How is it different from container name?**

**A.** Container name is unique per host and is also a DNS name; aliases are optional, can be many, can repeat across containers and are per network.

**Q3. Can aliases be added to a running container?**

**A.** Yes: `docker network connect --alias X net container` (disconnect first if already connected to that network).

**Q4. How do aliases help migrations?**

**A.** Move the alias to the new container so clients keep the same hostname.

**Q5. How does Compose service name relate?**

**A.** The service name is automatically an alias on every network the service joins.

## [175. Exposing Ports](../../devops-notes/08-docker-networking/175-exposing-ports.md)

**Q. Tricky interview question**

You wrote `ufw deny 5432` on your VPS but `docker run -p 5432:5432 postgres` is still reachable from the internet. Why?

**A.** Docker inserts its own DNAT/forwarding rules in the iptables `nat` and `FORWARD` chains, which are processed before UFW's INPUT-chain rules, so UFW never sees the traffic. Fix: don't publish the port, bind to `127.0.0.1`, put rules in the `DOCKER-USER` chain, or use the cloud firewall.

**Q1. EXPOSE vs -p?**

**A.** EXPOSE is metadata documenting a port; `-p host:container` actually publishes it.

**Q2. What does -P do?**

**A.** Publishes all EXPOSEd ports to random ephemeral host ports.

**Q3. Do containers on the same network need EXPOSE or -p to talk?**

**A.** No. On a user-defined network any listening port is reachable by name.

**Q4. How to publish only on localhost?**

**A.** `-p 127.0.0.1:8080:3000`.

**Q5. Compose `expose` vs `ports`?**

**A.** `expose` makes ports available to linked services only (metadata-like); `ports` binds to the host.

## [176. Port Mapping Strategies](../../devops-notes/08-docker-networking/176-port-mapping-strategies.md)

**Q. Tricky interview question**

`docker compose up` fails with "bind: address already in use" for port 80, but `docker ps` shows nothing on 80. What do you check?

**A.** Something outside Docker holds the port: host Nginx/Apache, another compose project that is stopped but a `docker-proxy` remains, or systemd socket activation. Run `sudo ss -tlnp | grep :80` or `lsof -i :80`, stop/disable the other service, or change the mapping. Also check IPv6 (`[::]:80`) since the conflict can be on the v6 listener.

**Q1. Syntax of port mapping?**

**A.** `-p [hostIP:]hostPort:containerPort[/proto]`.

**Q2. Why bind to 127.0.0.1?**

**A.** Keeps the port off the public interface; only local processes (host reverse proxy) can connect.

**Q3. How do you run many apps that use port 3000?**

**A.** Same container port, different host ports (or no host port with a containerised proxy on a shared network).

**Q4. Host mode vs ingress mode (Swarm)?**

**A.** Ingress uses routing mesh on all nodes; host mode binds only on the node running the task.

**Q5. How to find a random port?**

**A.** `docker port <container>` or `docker inspect`.

## [177. Network Security](../../devops-notes/08-docker-networking/177-network-security.md)

**Q. Tricky interview question**

You put the DB on an `internal: true` network and the API on both networks. Can a compromised API still exfiltrate data to the internet?

**A.** Yes. The API is also on the non-internal `frontend` network which has egress, so it can send data out. `internal` only protects the DB container itself. To restrict, limit the API's egress with an egress proxy/allow-list, DOCKER-USER rules, VPC security-group egress rules or network policies, and monitor outbound traffic.

**Q1. How do you secure container networking?**

**A.** Minimal published ports, segmented user-defined networks, internal networks for data tier, TLS, egress control, least-privilege containers, firewall at cloud and host level.

**Q2. Why is `docker.sock` dangerous?**

**A.** Whoever can use it can start a privileged container mounting `/`, so it equals root on the host.

**Q3. Why doesn't UFW protect published ports?**

**A.** Docker's iptables rules in `nat`/`FORWARD` run before UFW's filter rules. Use `DOCKER-USER`.

**Q4. What is ICC?**

**A.** Inter-container communication on a bridge; disable with `com.docker.network.bridge.enable_icc=false` and allow explicitly.

**Q. How should Docker services be connected securely?**

**A.** Use separate networks for workloads with distinct trust requirements. Publish only intended host ports and enforce application authorization independently of container reachability.

## [178. Network Isolation](../../devops-notes/08-docker-networking/178-network-isolation.md)

**Q. Tricky interview question**

**Q:** You put the DB on an `internal: true` network and attach the API to both `edge` and that network. A user finds the app can still call out to the internet from the API. Is isolation broken?

**A.** No. `internal` only affects containers whose ONLY (or relevant) path is that network. The API is also on `edge` (non-internal), so it has a default route and internet access via that network. Isolation is about reachability of the DB, not about the API's egress. If you want the API restricted too, remove it from egress networks and use a proxy or firewall rules in the `DOCKER-USER` chain.

**Q1. How does Docker isolate networks?**

**A.** Each user-defined bridge has its own subnet and iptables rules that drop forwarding between different bridges.

**Q2. What does `internal: true` do?**

**A.** Removes the gateway/NAT, so the network has no external or host access.

**Q3. How can one container be in two networks?**

**A.** List both under `networks:` in Compose or use `docker network connect`.

**Q4. How do you restrict outbound traffic of a container?**

**A.** Use an internal network plus an egress proxy, or iptables rules in `DOCKER-USER`.

**Q5. Is Docker network isolation enough for multi-tenant hosting of untrusted code?**

**A.** No; containers share a kernel. Use VMs (Firecracker/gVisor) for hostile tenants.

## [179. Docker Network Commands](../../devops-notes/08-docker-networking/179-docker-network-commands.md)

**Q. Tricky interview question**

**Q:** `docker network inspect` shows both containers on the same network, and `getent hosts db` resolves, yet `nc -zv db 5432` times out. What do you check next?

**A.** DNS and network membership are fine, so the problem is at the service level: Postgres may still be starting or crashed (check `docker logs`), it may listen only on `127.0.0.1` inside its container (check `listen_addresses`), the port may differ, or a host firewall rule in `DOCKER-USER` blocks it. Network membership does not guarantee that the process accepts connections; healthchecks and `depends_on: condition: service_healthy` solve the startup race.

**Q1. How do you list the containers on a network?**

**A.** `docker network inspect <net>`; look at the `Containers` section.

**Q2. Can you connect a running container to a network?**

**A.** Yes, `docker network connect <net> <container>`; no restart is needed.

**Q3. What does `docker network prune` do?**

**A.** Deletes all networks with no containers attached (asks for confirmation unless `-f`).

**Q4. How do you give a container a network alias?**

**A.** `docker network connect --alias backend <net> <ctr>` or `--network-alias` at `docker run`.

**Q5. How to find a container's IP?**

**A.** `docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' <ctr>`.

## [180. Service Discovery in Docker](../../devops-notes/08-docker-networking/180-service-discovery-in-docker.md)

**Q. Tricky interview question**

**Q:** After `docker compose up --scale api=3`, `curl api:3000` from a worker container always seems to hit the same replica. Is Docker DNS round-robin broken?

**A.** Not broken: DNS returns all three IPs, but many clients (and libc resolvers) pick the first address and reuse a keep-alive connection, or cache the answer. Round-robin DNS is a coarse load-balancing method, not a real load balancer. For fair balancing use Nginx/HAProxy/Traefik with health checks, or a client library with its own balancing. In Swarm, VIP-based routing gives real balancing per connection.

**Q1. What is Docker's embedded DNS address?**

**A.** 127.0.0.11 inside containers on user-defined networks.

**Q2. What names resolve?**

**A.** Container names, Compose service names, and network aliases within a shared network.

**Q3. Why doesn't service-name DNS work on the default bridge?**

**A.** The default bridge uses legacy linking and has no embedded DNS for names.

**Q4. How can several containers share one name?**

**A.** Give them the same network alias or scale one service; DNS returns multiple A records.

**Q5. What replaces this in Kubernetes?**

**A.** CoreDNS with Service objects (`svc.namespace.svc.cluster.local`).
