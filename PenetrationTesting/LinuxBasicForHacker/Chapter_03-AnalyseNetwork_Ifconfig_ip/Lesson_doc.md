# `ifconfig` vs. `ip`

[Watch the video](https://www.youtube.com/watch?v=9zNzlEYj0-8) | [Chapter 3](README.md)

Both tools show and change network settings. `ifconfig` is the old one, and many systems no longer install it. Learn `ip`, but recognise `ifconfig` when you meet it.

Replace `eth0` and the addresses below with your own.

## The old tool: `ifconfig`

```bash
ifconfig                 # Active interfaces
ifconfig -a              # All interfaces
sudo ifconfig eth0 up    # Turn an interface on
sudo ifconfig eth0 192.168.1.10 netmask 255.255.255.0
```

If it is missing, it comes from the `net-tools` package.

## The modern tool: `ip`

### Interfaces

```bash
ip link show
sudo ip link set eth0 up
```

### Addresses

```bash
ip addr show
sudo ip addr add 192.168.1.10/24 dev eth0
sudo ip addr del 192.168.1.10/24 dev eth0
```

### Routes

```bash
ip route show
ip route get 8.8.8.8                         # Which way would this go?
sudo ip route add default via 192.168.1.1    # Set the gateway
```

### Neighbours (ARP)

```bash
ip neigh show
sudo ip neigh flush dev eth0
```

## Old to new

| Old | New |
|---|---|
| `ifconfig` | `ip addr` |
| `ifconfig eth0 up` | `ip link set eth0 up` |
| `ifconfig eth0 192.168.1.10 netmask 255.255.255.0` | `ip addr add 192.168.1.10/24 dev eth0` |
| `route -n` or `netstat -r` | `ip route` |
| `arp -a` | `ip neigh` |
| `netstat -tulpn` | `ss -tulpn` |

One difference: `ifconfig` **replaces** the address, while `ip addr add` adds another one.

## Two more tools

- `ss` shows network connections.
- `ethtool` shows and changes network card settings, such as speed.

**Next:** [Advanced `ip` commands](README.md#advanced-networking-with-ip)
