# Week 03 - Networking

| Day | What I Practiced |
| - | - |
| **1** | Introduction to Networking, Networking Concepts, IP Addressing |
| **2** | AWS Cloud Networking, IP Subnetting |
| **3** | Lab: IP Troubleshooting Commands, Lab: Creating VPC Resources |
| **4** | Troubleshooting a Network Issue, Lab: Building a VPC with a Web Server from Scratch |
| **5** | _coming soon_ |

---

## Day 1: Networking Concepts and IP Addresses

Today was a refresher on networking basics: what a network is, what a router does, and what an IP address is.

### What is a network?

A **network** is two or more devices connected so they can share data. Examples are your phone, laptop, and printer on home Wi-Fi, or EC2 instances inside a VPC.

| Type | Covers | Example |
| - | - | - |
| **LAN** (Local Area Network) | One place | Home Wi-Fi, an office floor |
| **WAN** (Wide Area Network) | Connects LANs across distances | A company linking its branch offices, and the internet itself |

### Router vs switch

| | Switch | Router |
| - | - | - |
| Job | Connects devices **inside** the same network | Connects **different** networks together (e.g. my home network ↔ the internet) |
| Uses | MAC addresses (the hardware ID of each network card) | IP addresses |
| Analogy | The hallways inside a building | The roads between buildings |

A home "router" is really several devices in one box: a router, a switch, a Wi-Fi access point, a DHCP server (hands out IPs), and NAT (shares one public IP).

### What is an IP address?

An **IP address** is a device's address on a network, so data knows where to go. It's like a mailing address for a house.

### IPv4 vs IPv6

| | IPv4 | IPv6 |
| - | - | - |
| Example | `192.168.1.10` | `2001:db8::1` |
| Size | 32 bits, written as 4 numbers (0–255) separated by dots | 128 bits, written as 8 groups of hex digits separated by colons |
| How many | ~4.3 billion addresses, which **ran out** | ~340 undecillion (3.4 × 10³⁸), effectively unlimited |
| Shortcut | none | `::` replaces one run of all-zero groups |

IPv6 exists because the world ran out of IPv4 addresses. Most networks, AWS included, run both side by side.

### Public vs private IP

| | Private IP | Public IP |
| - | - | - |
| Reachable from | Only **inside** its own network | **Anywhere** on the internet |
| Unique? | Only within its network. Millions of homes use `192.168.1.1` | Globally unique |
| Assigned by | My router (or the VPC in AWS) | My ISP (or AWS) |

The **private IPv4 ranges** (RFC 1918) are worth memorizing, because every VPC uses one:

| Range | CIDR | Typical use |
| - | - | - |
| `10.0.0.0` – `10.255.255.255` | `10.0.0.0/8` | Large networks, AWS VPCs (e.g. `10.0.0.0/16`) |
| `172.16.0.0` – `172.31.255.255` | `172.16.0.0/12` | AWS default VPC (`172.31.0.0/16`) |
| `192.168.0.0` – `192.168.255.255` | `192.168.0.0/16` | Home routers |

Special addresses: `127.0.0.1` is **localhost** (the machine itself). `169.254.x.x` is link-local, and AWS uses `169.254.169.254` for EC2 instance metadata.

**How private devices reach the internet:** the router uses **NAT** (Network Address Translation). It swaps each device's private IP for the router's one public IP on the way out, and swaps it back for the replies.

### Static vs dynamic IP

| | Dynamic | Static |
| - | - | - |
| How it's set | Assigned automatically by **DHCP**, and can change | Set once and **never changes** |
| Good for | Laptops, phones: devices that come and go | Servers, printers, anything others need to find at the same address |

**In AWS:** an EC2 instance's public IPv4 address **changes every time it's stopped and started**. To keep the same public IP, attach an **Elastic IP**, which is AWS's static public IP.

### Try it on my Mac

```bash
ipconfig getifaddr en0                 # my private IP on Wi-Fi (usually 192.168.x.x)
curl https://checkip.amazonaws.com     # my public IP, as the internet sees it
ping -c 4 8.8.8.8                      # can I reach the internet? (-c 4 = stop after 4)
```

The two IPs are different. That difference is NAT at work.

---

### Still fuzzy: the OSI model

The **OSI model** splits "sending data over a network" into **7 layers**. Each layer has one job and only talks to the layers directly above and below it. It's a way to **think about** networking and troubleshoot it, not a piece of software.

**Analogy: mailing a package.** You write the letter (Application), put it in a box with an address (Network), the courier picks a truck (Data Link), and the truck drives on the road (Physical). On the other end, it's all unpacked in reverse.

| # | Layer | Job (plain English) | Examples | Data is called |
| - | - | - | - | - |
| 7 | **Application** | The app-facing protocols | HTTP/HTTPS, DNS, SSH, FTP | Data |
| 6 | **Presentation** | Format, encrypt, compress | TLS encryption, JPEG, UTF-8 | Data |
| 5 | **Session** | Open, manage, close a conversation | Session setup and teardown | Data |
| 4 | **Transport** | Deliver to the right **app** using **ports**, reliably (TCP) or fast (UDP) | TCP, UDP, port 443 | Segment |
| 3 | **Network** | Deliver to the right **machine** using **IP addresses**, across networks | IP, **routers**, ICMP (`ping`) | Packet |
| 2 | **Data Link** | Deliver to the next device on the **same local network** using **MAC addresses** | Ethernet, Wi-Fi frames, **switches** | Frame |
| 1 | **Physical** | Move raw 1s and 0s | Cables, fiber, Wi-Fi radio signals | Bits |

**Mnemonic (layer 1 → 7):** **P**lease **D**o **N**ot **T**hrow **S**ausage **P**izza **A**way = Physical, Data Link, Network, Transport, Session, Presentation, Application.

**The three layers to really know:** Layer 3 (IP addresses, routers), Layer 4 (ports, TCP/UDP), and Layer 7 (HTTP, DNS). Most AWS networking lives there:

| AWS feature | Layer | Why |
| - | - | - |
| Security groups / NACLs | 3 and 4 | Rules are written in IPs and ports (e.g. allow TCP 22 from my IP) |
| Network Load Balancer | 4 | Routes by IP and port |
| Application Load Balancer | 7 | Routes by HTTP details like the URL path |

**Troubleshooting bottom-up:** Is it plugged in or connected (1–2)? Can I `ping` the IP (3)? Is the port open (4)? Does the app respond, e.g. with `curl` (7)?

**TCP/IP model:** the model the internet actually uses. It squeezes the 7 layers into 4:

| TCP/IP layer | OSI layers it covers |
| - | - |
| Application | 7, 6, 5 |
| Transport | 4 |
| Internet | 3 |
| Network Access | 2, 1 |

### Still fuzzy: subnets and CIDR

A **subnet** is a smaller network carved out of a bigger one. Think of a building (the network) split into floors (subnets) so you can keep groups apart. In AWS, that's how you separate public servers from private databases.

**CIDR notation** (`10.0.1.0/24`) is the IP plus a slash number. The slash number is **how many bits are locked** as the network part. Whatever's left over is for devices.

- An IPv4 address has 32 bits, so `/24` locks 24 bits and leaves **8 bits** for devices
- **Addresses = 2^(32 − slash number)**, so `/24` = 2⁸ = **256** addresses
- **Bigger slash number = smaller network**

| CIDR | Addresses | What changes | Example range |
| - | - | - | - |
| `/16` | 65,536 | Last **two** numbers | `10.0.0.0` – `10.0.255.255` |
| `/24` | 256 | Last **one** number | `10.0.1.0` – `10.0.1.255` |
| `/28` | 16 | Part of the last number | `10.0.1.0` – `10.0.1.15` |
| `/32` | 1 | Nothing: exactly one IP | `203.0.113.5/32` (used in security groups for "only my IP") |

**In AWS:** a VPC can be anywhere from `/16` to `/28`. AWS **reserves 5 addresses in every subnet** (the first four and the last one), so a `/24` subnet gives **251** usable IPs, not 256.

Typical layout: a VPC `10.0.0.0/16` split into `10.0.1.0/24` (public subnet) and `10.0.2.0/24` (private subnet). Both fit inside the VPC and don't overlap.

### Still fuzzy: reading network diagrams

A network diagram is a map: **boxes are networks or devices, lines are connections**, and boxes *inside* boxes mean "is part of". Read it by following the path data takes.

My home network:

```text
[Laptop 192.168.1.10]  [Phone 192.168.1.11]      private IPs (LAN)
          \                  /
        [Wi-Fi / switch inside router]
                   |
     [Router: DHCP + NAT, public IP 203.0.113.7]  ← private ↔ public happens here
                   |
               [ISP] → Internet
```

The same idea in AWS (what most AWS diagrams look like):

```text
Internet
   |
[Internet Gateway]                      ← the VPC's door to the internet
   |
┌─ VPC 10.0.0.0/16 ─────────────────────────────────────────────────────┐
│  ┌─ Public subnet 10.0.1.0/24 ─┐    ┌─ Private subnet 10.0.2.0/24 ─┐  │
│  │      [EC2 web server]       │ →  │          [Database]          │  │
│  └─────────────────────────────┘    └──────────────────────────────┘  │
└───────────────────────────────────────────────────────────────────────┘
```

How to read it: the outer box is the VPC (the whole network, `/16`). The inner boxes are subnets (`/24` slices of it). Only the public subnet has a path to the Internet Gateway. The database sits in the private subnet, so it can't be reached directly from the internet.

### Day 1 self-quiz

<details>
<summary>1. Is <code>172.20.5.4</code> a public or private IP?</summary>

Private: it's inside `172.16.0.0` – `172.31.255.255`.
</details>

<details>
<summary>2. My EC2 instance's public IP changed after I stopped and started it. Why, and how do I prevent it?</summary>

Regular EC2 public IPv4 addresses are dynamic and are released on stop. Attach an **Elastic IP** for a static one.
</details>

<details>
<summary>3. How many addresses are in a <code>/26</code>? How many can I use in an AWS subnet?</summary>

2^(32−26) = 2⁶ = **64**. AWS reserves 5, so **59** usable.
</details>

<details>
<summary>4. A switch or a router: which one connects my home network to the internet?</summary>

The **router**. It connects different networks. A switch connects devices within the same network.
</details>

<details>
<summary>5. A security group rule allows TCP port 22. Which OSI layers is it working at?</summary>

Layer 4 (TCP and the port number) and layer 3 (the source IP the rule allows).
</details>

<details>
<summary>6. Why can my laptop and my neighbor's laptop both be <code>192.168.1.10</code>?</summary>

Private IPs only need to be unique inside their own network. Each router uses NAT to put them behind its own public IP.
</details>

---

## Day 2: AWS Cloud Networking and IP Subnetting

### The AWS networking building blocks

| Resource | What it is | Analogy |
| - | - | - |
| **VPC** | My own private network inside an AWS Region. I choose its CIDR (e.g. `10.0.0.0/16`) | A gated neighborhood |
| **Subnet** | A slice of the VPC's CIDR. Each subnet lives in exactly **one** Availability Zone | A street in the neighborhood |
| **Route table** | Rules for where traffic goes. Every subnet is associated with one | Street signs |
| **Internet Gateway (IGW)** | Connects the VPC to the internet. One per VPC | The neighborhood's main gate |
| **NAT gateway** | Lets instances in a private subnet reach **out** (e.g. for updates) while the internet can't reach **in** | A one-way exit door |
| **Security group** | A firewall around **an instance** | The lock on each house's door |
| **Network ACL** | A firewall around **a subnet** | A checkpoint at the entrance to the street |

### What makes a subnet "public"?

**Only one thing:** its route table has a route sending `0.0.0.0/0` to the Internet Gateway. `0.0.0.0/0` means "every IP address", in other words "anywhere that isn't covered by a more specific route".

**Public subnet's route table:**

| Destination | Target |
| - | - |
| `10.0.0.0/16` | `local` |
| `0.0.0.0/0` | `igw-…` (Internet Gateway) |

**Private subnet's route table:**

| Destination | Target |
| - | - |
| `10.0.0.0/16` | `local` |
| `0.0.0.0/0` | `nat-…` (NAT gateway, optional) |

The `local` route is added automatically and can't be removed. It's why every subnet in the VPC can talk to every other subnet.

### Security group vs network ACL

| | Security group | Network ACL |
| - | - | - |
| Protects | An instance | A whole subnet |
| Rules | **Allow** only | **Allow and deny** |
| Rule order | All rules are checked together | Checked by rule number, lowest first. The first match wins |
| Stateful? | **Yes**: if a request is allowed in, the reply is automatically allowed out | **No**: the reply must be allowed separately |
| Default | Custom SG: no inbound, all outbound | Default NACL: allows everything. Custom NACL: denies everything |

**Why "stateless" matters:** replies to a web request go back out to a random high port on the visitor's machine (an **ephemeral port**, 1024–65535). With a custom NACL, allowing inbound port 80 isn't enough. You also need an **outbound** rule for ports 1024–65535, or the replies are dropped.

### IP subnetting (deeper than Day 1)

**Subnet masks** are the older way of writing the same thing as the CIDR slash number:

| CIDR | Subnet mask | Addresses |
| - | - | - |
| `/8` | `255.0.0.0` | 16,777,216 |
| `/16` | `255.255.0.0` | 65,536 |
| `/24` | `255.255.255.0` | 256 |
| `/25` | `255.255.255.128` | 128 |
| `/26` | `255.255.255.192` | 64 |
| `/27` | `255.255.255.224` | 32 |
| `/28` | `255.255.255.240` | 16 |

**Finding a subnet's range: the block-size method** (for `/24` to `/32`, where only the last number changes):

1. **Block size** = 2^(32 − slash number). For `/26` that's 64.
2. Subnets start at **multiples** of the block size: 0, 64, 128, 192.
3. Find which block the IP falls into.

**Worked example: `10.0.1.77/26`**

- Block size 64, so the blocks are 0–63, **64–127**, 128–191, 192–255
- 77 is in the 64–127 block
- **Network address:** `10.0.1.64` (first), **last address:** `10.0.1.127`
- AWS reserves `.64`, `.65`, `.66`, `.67`, and `.127`, so the **usable** IPs are `10.0.1.68` – `10.0.1.126` (59 addresses)

**What AWS reserves** in every subnet, using `10.0.1.0/24` as the example:

| Address | Reserved for |
| - | - |
| `10.0.1.0` | Network address |
| `10.0.1.1` | VPC router |
| `10.0.1.2` | DNS server |
| `10.0.1.3` | Future use |
| `10.0.1.255` | Broadcast (AWS doesn't support broadcast, but still reserves it) |

**Splitting a network:** every **+1** on the slash number **halves** the size and **doubles** the number of subnets.

`10.0.0.0/24` (256 addresses) split into four `/26` subnets (64 each):

| Subnet | Range |
| - | - |
| `10.0.0.0/26` | `10.0.0.0` – `10.0.0.63` |
| `10.0.0.64/26` | `10.0.0.64` – `10.0.0.127` |
| `10.0.0.128/26` | `10.0.0.128` – `10.0.0.191` |
| `10.0.0.192/26` | `10.0.0.192` – `10.0.0.255` |

**Rules for AWS subnets:** a subnet's CIDR must fit inside the VPC's CIDR, subnets can't overlap each other, and a subnet's CIDR can't be changed after it's created.

### Day 2 self-quiz

<details>
<summary>1. What is the one thing that makes a subnet "public"?</summary>

Its route table has `0.0.0.0/0` → Internet Gateway.
</details>

<details>
<summary>2. What's the range of the subnet that <code>10.0.5.200/27</code> belongs to?</summary>

Block size 2⁵ = 32. The blocks run 0, 32, 64, … 192, 224. 200 falls in 192–223, so the range is `10.0.5.192` – `10.0.5.223`.
</details>

<details>
<summary>3. I allowed inbound port 80 on a custom network ACL, but the website still won't load. Why?</summary>

NACLs are stateless. The replies need an **outbound** rule allowing ephemeral ports 1024–65535.
</details>

<details>
<summary>4. Split <code>192.168.10.0/24</code> into two equal subnets.</summary>

Two `/25`s: `192.168.10.0/25` (`.0`–`.127`) and `192.168.10.128/25` (`.128`–`.255`).
</details>

---

## Day 3: Troubleshooting Commands and VPC Resources

**Labs:** IP troubleshooting commands, and creating the resources for a VPC.

### IP troubleshooting commands, by OSI layer

Each command tests a different layer, so together they show **where** a problem is (see the Day 1 OSI table).

| Question | Amazon Linux | Mac | Layer |
| - | - | - | - |
| What's my IP? | `ip addr` or `hostname -I` | `ifconfig` or `ipconfig getifaddr en0` | 3 |
| What's my default gateway? | `ip route` | `netstat -rn` | 3 |
| Can I reach that host? | `ping -c 4 <host>` | same | 3 |
| Which path do packets take? | `traceroute <host>` or `tracepath <host>` | `traceroute <host>` | 3 |
| What IP does a name resolve to? | `nslookup <name>` or `dig <name>` | same | 7 (DNS) |
| Is that port open? | `nc -zv <host> 80` | same | 4 |
| Which ports is **this** machine listening on? | `ss -tuln` | `lsof -iTCP -sTCP:LISTEN -n -P` | 4 |
| Does the web server answer? | `curl -I http://<host>` | same | 7 |

`ss -tuln` flags: **t**CP, **u**DP, **l**istening only, **n**umeric ports (show `80`, not `http`).

### Reading the results

| What I see | What it usually means |
| - | - |
| `ping`: **Unknown host** / **cannot resolve** | DNS problem: the name didn't turn into an IP |
| `ping`: **Request timeout** | No reply. The host may be down, **or** ICMP is blocked |
| `curl`: **Connection refused** | I **reached** the machine, but nothing is listening on that port (e.g. the web service isn't running) |
| `curl`: **Connection timed out** | Packets are being dropped on the way: a security group, NACL, or missing route |

> **Gotcha:** a failed `ping` to an EC2 instance doesn't mean it's down. Security groups block ICMP unless you add an inbound "All ICMP - IPv4" rule. Test the real port with `nc` or `curl` instead.

### Creating VPC resources, in order

Each step depends on the one before it:

1. **VPC**: give it a CIDR, e.g. `10.0.0.0/16`
2. **Subnets**: choose an Availability Zone and a CIDR inside the VPC's range
3. **Internet Gateway**: create it, then **attach** it to the VPC. It starts out detached
4. **Route table**: add `0.0.0.0/0` → IGW, then **associate** it with the public subnet
5. **NAT gateway** (optional): put it in the **public** subnet with an Elastic IP, then point the private route table's `0.0.0.0/0` at it
6. **Security group**: the inbound rules the instances need

The console's **"VPC and more"** wizard creates all of these at once. Building them by hand is how you learn how they connect.

> **Cost warning for my own AWS account:** NAT gateways bill **by the hour, even when idle**, and public IPv4 addresses (including Elastic IPs) are billed too. Delete them after practicing, in reverse order of creation.

### What happened in my lab: the wrong security group and NACL

In the troubleshooting lab, the EC2 instance was supposed to be reachable over HTTP, but it wasn't. I had assigned my resources to the **wrong security group and network ACL**, and neither one allowed HTTP. Every VPC comes with a default security group and a default NACL, and in the console's dropdowns they look almost the same as the ones you create, apart from the ID. That makes it easy to pick the wrong one.

> **Reminder:** a **network ACL** is associated with a **subnet**, while a **security group** is attached to the **instance**. When HTTP is blocked, check both: the subnet's NACL and the instance's security group.

**What I do now:** give every resource a clear **Name tag** as I create it, and double-check each selection before clicking Create or Save.

| Resource | Example name |
| - | - |
| VPC | `lab-vpc` |
| Public subnet | `lab-public-subnet-a` |
| Internet Gateway | `lab-igw` |
| Route table | `lab-public-rt` |
| Network ACL | `lab-public-nacl` |
| Security group | `lab-web-sg` |

The default resources have no name, so I also name them (e.g. `lab-default-nacl`) so I can tell them apart. The **Filter by VPC** option in the VPC console's left menu hides resources from other VPCs.

This lab also gave me a much better understanding of **CIDR blocks**: how each subnet's range has to fit inside the VPC's CIDR block.

### Day 3 self-quiz

<details>
<summary>1. <code>ping</code> to my EC2 instance times out, but the website loads fine. Why?</summary>

The security group doesn't allow ICMP. The instance is up, as the website proves.
</details>

<details>
<summary>2. What's the difference between "Connection refused" and "Connection timed out"?</summary>

**Refused:** the machine was reached, but nothing is listening on the port. **Timed out:** something dropped the packets on the way (firewall or routing).
</details>

<details>
<summary>3. I created an Internet Gateway, but my instance still can't reach the internet. What two steps did I probably miss?</summary>

**Attaching** the IGW to the VPC, and adding a `0.0.0.0/0` → IGW **route** to the subnet's route table. The instance also needs a public IP.
</details>

<details>
<summary>4. Which command shows which ports a Linux server is listening on?</summary>

`ss -tuln`
</details>

---

## Day 4: Building a VPC Web Server and Troubleshooting

**Labs:** troubleshooting a network issue, and building a VPC with a web server from scratch.

### Build checklist

1. **VPC** `10.0.0.0/16`
2. **Public subnet** `10.0.1.0/24`, with **auto-assign public IPv4** turned on
3. **Internet Gateway**, attached to the VPC
4. **Route table** with `0.0.0.0/0` → IGW, associated with the public subnet
5. **Security group**: inbound **HTTP 80** from `0.0.0.0/0`, and **SSH 22** from **My IP** only (a `/32`)
6. **EC2 instance** in the public subnet, using that security group, with a user data script to install the web server (like the one in [Week 02](../week-02-linux/README.md#why-this-matters-for-aws-ec2-user-data))
7. Open `http://<public IP>` in the browser. Use **http**, not https: there's no TLS certificate set up

### The path of a request

Every hop is a place where things can break, so this doubles as a troubleshooting checklist:

```text
My browser
   │  http://<public IP>, TCP port 80
   ▼
Internet Gateway ............ attached to the VPC?
   ▼
Public route table .......... 0.0.0.0/0 → igw? Subnet associated?
   ▼
Network ACL ................. inbound 80 allowed? outbound 1024–65535 allowed?
   ▼
Security group .............. inbound TCP 80 allowed?
   ▼
EC2 instance ................ has a public IP? web server running?
```

### Troubleshooting: "the website won't load"

| Check | If it's wrong | Fix |
| - | - | - |
| Instance has a **public IP**? | Auto-assign was off at launch | Allocate an Elastic IP and associate it with the instance |
| IGW **attached**? | IGWs are created detached | Attach it to the VPC |
| Route table has `0.0.0.0/0` → **IGW**? | Missing route, or the subnet is still on the main route table | Add the route, or associate the right route table |
| **Security group** allows TCP 80? | The browser **times out** | Add an inbound HTTP rule |
| Custom **NACL** allows 80 in and 1024–65535 out? | The browser **times out** | Add the missing rules |
| Web server **running**? | The browser says **connection refused** | SSH in: `sudo systemctl status httpd`, then `sudo systemctl start httpd` |
| Did the **user data** run? | No web server installed at all | Read `/var/log/cloud-init-output.log` on the instance |
| Was the script written for **this** Linux version? | Package install fails, nothing gets installed | `cat /etc/os-release`, then use the right package names for that version |
| SSH **times out**? | My public IP changed since I made the "My IP" rule | Update the SSH rule's source to my current IP |

**Check in this order:** network path (IGW, routes) → firewalls (NACL, security group) → the instance itself (public IP, service). That's the bottom-up OSI troubleshooting from Day 1, applied to AWS.

### What happened in my lab: the script was written for the wrong Linux version

After carefully following the instructions, I still couldn't reach my EC2 instance over HTTP. I repeated the whole lab for **more than 2 hours** and got the same result every time. What finally worked was **troubleshooting instead of repeating**:

1. **Split the problem in half.** I opened port 22 and connected to the instance over SSH from my own laptop. SSH working proved the VPC side was set up correctly (Internet Gateway, route table, public IP, NACL), so the problem had to be **on the instance**.
2. **Checked the web server:** `sudo systemctl status httpd` showed Apache (`httpd`) wasn't installed properly. That was the lightbulb moment.
3. **Ran the lab's install script by hand.** It was one `yum install` line for PHP, Apache, and MySQL. The MySQL part failed, and that made the **whole line fail**, so Apache never got installed either.
4. **Asked my instructor**, with the exact failing line. The lab instructions assumed the newest Amazon Linux was still **Amazon Linux 2**, but my instance was running the current version, **Amazon Linux 2023**, and its packages aren't the same.
5. My instructor gave us an updated script for the current version (both scripts are below), and everything worked.

**Why one package broke everything:** `yum`/`dnf` treats a single install command as **one transaction**. If any package in the list can't be found, it installs **none** of them.

**The lab's original script** (written for Amazon Linux 2):

```bash
#!/bin/bash
#Install Apache Web Server and PHP
yum install -y httpd mysql php
#Download Lab files
wget https://aws-tc-largeobjects.s3.us-west-2.amazonaws.com/CUR-TF-100-RESTRT-1/267-lab-NF-build-vpc-web-server/s3/lab-app.zip
unzip lab-app.zip -d /var/www/html/
#Turn on web server
chkconfig httpd on
service httpd start
```

**The updated script my instructor gave us** (for Amazon Linux 2023):

```bash
#!/bin/bash

# Update system packages
sudo dnf update -y

# Install Apache, PHP, database support and utilities
sudo dnf install -y httpd wget php-fpm php-mysqli php-json php php-devel unzip mariadb105-server

# Download the AWS lab application
cd /home/ec2-user
sudo wget https://aws-tc-largeobjects.s3.us-west-2.amazonaws.com/CUR-TF-100-RESTRT-1/267-lab-NF-build-vpc-web-server/s3/lab-app.zip

# Create Apache web directory
sudo mkdir -p /var/www/html

# Extract the application files
sudo unzip -o lab-app.zip -d /var/www/html/

# Configure web directory permissions
sudo chown -R apache:apache /var/www/html

# Enable and start PHP-FPM
sudo systemctl enable --now php-fpm

# Enable and start Apache
sudo systemctl enable --now httpd
```

**What changed and why:**

| Original | Updated | Why |
| - | - | - |
| `yum install … mysql …` | `dnf install … mariadb105-server …` | Amazon Linux 2023 has no `mysql` package. This was the line that failed and installed nothing. MariaDB is a drop-in replacement for MySQL |
| `php` only | `php`, `php-fpm`, `php-mysqli`, `php-json`, `php-devel` | On Amazon Linux 2023, Apache runs PHP through **PHP-FPM**, a separate service. `php-mysqli` lets PHP talk to the database |
| `wget`/`unzip` assumed to exist | Installed explicitly | A fresh instance may not have them |
| Downloads to the current directory | `cd /home/ec2-user` first | It's clear where the zip file goes |
| `unzip` | `unzip -o` | `-o` overwrites existing files without asking, so the script can run again safely |
| (nothing) | `chown -R apache:apache /var/www/html` | Makes the `apache` user (the one the web server runs as) the owner of the site files |
| `chkconfig httpd on` + `service httpd start` | `systemctl enable --now httpd` | The old commands are from before **systemd**. `enable --now` = start on every boot **and** start right now |
| (nothing) | `systemctl enable --now php-fpm` | PHP pages don't work unless PHP-FPM is running too |

> **Note:** user data already runs as **root**, so the `sudo`s aren't needed there. They're harmless, though, and they let the same script work if I run it by hand as `ec2-user`.

**Amazon Linux 2 vs Amazon Linux 2023:**

| | Amazon Linux 2 | Amazon Linux 2023 |
| - | - | - |
| Package manager | `yum` | `dnf` (`yum` still works as an alias) |
| `amazon-linux-extras` | Available | Removed |
| Package names | Older names | Some differ (e.g. MariaDB is `mariadb105`) |
| Logs | Files in `/var/log` | Mostly `journalctl` |

**Check which version an instance is running** before following a script:

```bash
cat /etc/os-release      # PRETTY_NAME shows "Amazon Linux 2" or "Amazon Linux 2023"
```

### Day 4 self-quiz

<details>
<summary>1. The site times out. The security group allows port 80 and the route table has <code>0.0.0.0/0</code> → IGW. What do I check next?</summary>

Whether the IGW is actually attached, whether the subnet is associated with that route table, whether a custom NACL is blocking traffic, and whether the instance has a public IP.
</details>

<details>
<summary>2. The browser says "connection refused". Is it a network problem or a server problem?</summary>

Most likely the server: the request reached the instance, but nothing is listening on port 80. Check `httpd`.
</details>

<details>
<summary>3. Where can I see whether my user data script ran, and what errors it hit?</summary>

`/var/log/cloud-init-output.log` on the instance.
</details>

<details>
<summary>4. Why allow SSH from "My IP" instead of <code>0.0.0.0/0</code>?</summary>

`0.0.0.0/0` lets anyone on the internet try to log in. Limiting it to my `/32` means only my connection can reach port 22.
</details>

---

## Reflection

### What was hardest

The two VPC labs. On **Day 3**, my EC2 instance wasn't reachable over HTTP because I'd picked the wrong security group and network ACL, and neither allowed HTTP. On **Day 4**, I spent more than 2 hours repeating the build-a-VPC lab, and still couldn't reach my web server. It turned out the lab's install script was written for Amazon Linux 2, while my instance was running Amazon Linux 2023.

### What I learned

- **Name everything, and double-check before applying.** Clear names (`lab-web-sg`, `lab-public-nacl`) make it obvious which resource I'm attaching to what.
- **Troubleshoot instead of repeating.** Doing the same steps again gave the same result. Narrowing down *where* it broke (SSH in first, then check the service) found the problem in minutes.
- **Understand why things go wrong.** Understanding what's wrong gives you hands-on experience with understanding what's supposed to be right.
- **Instructions can be wrong or out of date.** When something doesn't add up, ask, then dig into the answer until I understand why. In this lab, `cat /etc/os-release` would have shown the version mismatch right away.
- **Ask with evidence.** Once I knew exactly which line failed, my instructor could pinpoint the cause right away.
- **CIDR blocks make more sense now**, especially how subnets fit inside the VPC's CIDR block.

### Applying Week 02

This week I got to use last week's skills: SSH to get onto the instance, `systemctl` to check the web server, `yum` to test the install, and reading the Bash script to find the line that failed. Linux troubleshooting turned out to be half of networking troubleshooting.

### Still fuzzy (revisit these)

- [ ] The OSI model: what each layer does and where AWS features fit
- [ ] Reading network diagrams
- [x] Subnets and CIDR math: much clearer after the Day 3 lab
