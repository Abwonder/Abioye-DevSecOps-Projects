# Chapter 3: Linux Networking

[All lessons](../README.md)

| Lesson | Video | Notes |
|---|---|---|
| `ifconfig` vs. `ip` | [Watch](https://www.youtube.com/watch?v=9zNzlEYj0-8) | [Basics](Lesson_doc.md), then the advanced commands below |
| IP and MAC spoofing | [Watch](https://www.youtube.com/watch?v=rR4VIGYjEmE) | [Python simulator](Ipdoc-YouTube.md) |
| DNS | [Watch](https://www.youtube.com/watch?v=ekiTRT8xwNs) | [Tutorial](dns_tutorial.md), [lab](dns_labSetUp.md), [deep dive](dns_TeachingMaterial.md) |

---

# Advanced networking with `ip`

`ip` replaces `ifconfig`, `route` and `arp`. Start with the [basics](Lesson_doc.md) if it is new to you.

**Before you begin**

- Use a virtual machine. Some of these commands can cut your network connection.
- Replace `eth0` and the addresses with your own. Run `ip addr` to see them.
- Changes made with `ip` disappear after a restart.
- Use them only on networks you own or have permission to test.

## 1. Interfaces

### See traffic and errors

```bash
ip -s link show eth0
```

`-s` adds statistics: bytes, packets, errors and dropped packets.

### Change the MAC address for now

```bash
sudo ip link set dev eth0 down
sudo ip link set dev eth0 address 02:11:22:33:44:55
sudo ip link set dev eth0 up
```

An address starting with `02` is marked as locally set, so it doesn't pretend to belong to a hardware maker. Some virtual machine networks block a changed address.

### Change the MTU

```bash
sudo ip link set dev eth0 mtu 1400
```

MTU is the largest packet the interface sends. The usual value is 1500. VPNs often need less. "Jumbo frames" use 9000, but only work if every device on the path supports them.

## 2. Extra addresses and VLANs

### Add a second address

```bash
sudo ip addr add 192.168.1.20/24 dev eth0
```

### Create a VLAN interface

```bash
sudo ip link add link eth0 name eth0.100 type vlan id 100
sudo ip addr add 192.168.100.1/24 dev eth0.100
sudo ip link set eth0.100 up
```

## 3. Routing

### Send one address through its own routing table

```bash
sudo ip route add 10.0.0.0/24 via 192.168.1.1 table 100
sudo ip rule add from 192.168.1.10 table 100
ip route show table 100
```

### Share traffic between two gateways

This needs two working connections. It fails if you already have a default route, so check with `ip route` first.

```bash
sudo ip route add default \
  nexthop via 192.168.1.1 dev eth0 weight 1 \
  nexthop via 192.168.2.1 dev eth1 weight 1
```

## 4. Network namespaces

A namespace is a separate network inside one machine. Containers use them too.

```bash
sudo ip netns add ns1
ip netns list
sudo ip link set eth1 netns ns1
sudo ip netns exec ns1 ip addr show
```

`eth1` disappears from your main network while it is in `ns1`. Delete the namespace to finish:

```bash
sudo ip netns del ns1
```

## 5. Neighbours (ARP)

The neighbour table matches IP addresses to MAC addresses.

```bash
ip neigh show
sudo ip neigh replace 192.168.1.100 lladdr 02:11:22:33:44:66 dev eth0 nud permanent
```

A permanent entry can't be changed by a fake ARP reply, so it is one defence against ARP spoofing.

Clear the temporary entries:

```bash
sudo ip neigh flush dev eth0
```

## 6. Traffic control

```bash
tc qdisc show dev eth0
sudo tc qdisc add dev eth0 root tbf rate 1mbit burst 32kbit latency 400ms
```

The second command limits `eth0` to about 1 Mbit per second. Remove the limit:

```bash
sudo tc qdisc del dev eth0 root
```

## 7. Bridges

A bridge joins interfaces like a network switch.

```bash
sudo ip link add name br0 type bridge
sudo ip link set eth1 master br0
sudo ip link set br0 up
```

Use a spare interface. Adding the one you are connected through will cut you off.

## 8. Connections with `ss`

`ss` replaces `netstat`.

```bash
sudo ss -tulpn                 # Listening ports and their programs
ss -t state established        # Active TCP connections
```

Without `sudo`, you only see program names for your own processes.

## 9. More examples

### Look for dropped packets

```bash
ip -s link show eth0 | grep -A1 dropped
```

### Add an IPv6 address

```bash
sudo ip -6 addr add 2001:db8::1/64 dev eth0
```

### Create a GRE tunnel

Both ends need a matching setup. GRE does not encrypt traffic.

```bash
sudo ip tunnel add gre1 mode gre remote 203.0.113.5 local 198.51.100.10 ttl 255
sudo ip link set gre1 up
sudo ip addr add 10.0.0.1/30 dev gre1
```

## 10. Output for scripts

```bash
ip -j addr show eth0 | jq .
```

`-j` prints JSON. Install `jq` with `sudo apt install jq`.

## Remember

| Command | Works with |
|---|---|
| `ip link` | Interfaces |
| `ip addr` | Addresses |
| `ip route` | Routes |
| `ip neigh` | Neighbours (ARP) |
| `ss` | Connections |
| `tc` | Traffic limits |

More detail: [iproute2 guide](https://baturin.org/docs/iproute2/)

**Next:** [Chapter 4: managing software](../Chapter_04-Handling-Packages-in-Linux/README.md)
