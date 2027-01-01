# DNS Deep Dive

[Watch the video](https://www.youtube.com/watch?v=ekiTRT8xwNs) | [Tutorial](dns_tutorial.md) | [Lab](dns_labSetUp.md) | [Chapter 3](README.md)

Four parts: recursive resolvers, root servers, TLD servers and authoritative servers.

> **Note:** `example.com` moves between addresses and name servers. Your results may differ from the sample output.

---

### **Recursive DNS Resolvers: The Internet’s "Librarians"**
Recursive resolvers do the **heavy lifting** in DNS resolution. They:  
1. **Accept your request** (e.g., "What’s the IP for `example.com`?")  
2. **Fetch the answer** by querying root → TLD → authoritative servers (like we did manually).  
3. **Cache the result** (to speed up future requests).  

---

## **1. Key Facts About Recursive Resolvers**
| Feature | Details |
|---------|---------|
| **Who Operates Them?** | ISPs (e.g., Comcast, AT&T), public DNS (Google, Cloudflare), or private (company DNS). |  
| **IP Examples** | `8.8.8.8` (Google), `1.1.1.1` (Cloudflare), `9.9.9.9` (Quad9). |  
| **Caching** | Stores results for hours/days (based on TTL). |  
| **Security** | Some block malware/phishing (e.g., Quad9, Cloudflare Malware Filtering). |  

---

## **2. Practical Demo: Watching a Recursive Resolver Work**
Let’s see how your computer uses a recursive resolver to find `example.com`.

### **Step 1: Force a New DNS Query**
Clear your cache to ensure a fresh lookup:  
```bash
# Windows:
ipconfig /flushdns

# macOS:
sudo dscacheutil -flushcache
sudo killall -HUP mDNSResponder

# Linux, if it uses systemd-resolved:
sudo resolvectl flush-caches
```

### **Step 2: Capture DNS Traffic**
Use **Wireshark** or `tcpdump` to watch DNS packets:  
```bash
# Linux/macOS:
sudo tcpdump -i any port 53 -n
```
- **Filter:** Look for UDP port 53 (DNS) packets.

### **Step 3: Trigger a DNS Lookup**
In another terminal:  
```bash
nslookup example.com
```
**Observe in Wireshark/tcpdump:**  
1. Your computer sends a query to your **configured recursive resolver** (e.g., `8.8.8.8`).  
2. The resolver responds with the IP (no visible root/TLD queries—it handles those internally).  

---

## **3. How Recursive Resolvers Work (Behind the Scenes)**
When you ask `8.8.8.8` for `example.com`, here’s what happens:  
1. **Checks its cache** → If missing, proceeds.  
2. **Queries a root server** (e.g., `a.root-servers.net`).  
   - Root says: "Ask `.com` TLD servers."  
3. **Queries a `.com` TLD server** (e.g., `a.gtld-servers.net`).  
   - TLD says: "Ask `elliott.ns.cloudflare.com`."  
4. **Queries authoritative server** → Gets the IP (for example, `104.20.23.154`).  
5. **Returns the IP to you** and caches it.  

---

## **4. Demo: Bypassing Recursive Resolvers**
See what happens when you **skip the resolver** and manually query each step (like a resolver would):  
```bash
# 1. Ask a root server:
dig @a.root-servers.net example.com +norecurse
# Output: Refers to .com TLD servers.

# 2. Ask a .com TLD server:
dig @a.gtld-servers.net example.com +norecurse
# Output: Refers to authoritative servers.

# 3. Ask one of the servers from step 2:
dig @elliott.ns.cloudflare.com example.com +norecurse
# Output: Returns the IP!
```
**Key Flag:** `+norecurse` ensures the server doesn’t do recursive work for you.  

---

## **5. Recursive vs. Authoritative DNS**
| **Recursive Resolver** | **Authoritative Nameserver** |
|------------------------|-----------------------------|
| Fetches data for users | Holds the official data |
| Caches responses | Never caches (always answers authoritatively) |
| Example: `8.8.8.8` | Example: `ns1.example.com` |

---

## **6. Why Recursive Resolvers Matter**
1. **Speed:** Caching reduces lookup time from ~200ms to ~5ms.  
2. **Privacy:** Your ISP’s resolver sees your queries (unless you use DoH/DoT).  
3. **Security:** Some resolvers block malicious domains (e.g., Cloudflare’s `1.1.1.2`).  

---

## **7. Fun Experiment: Change Your Resolver**
Try querying `example.com` via different resolvers and compare response times:  
```bash
# Google DNS (8.8.8.8):
time dig @8.8.8.8 example.com

# Cloudflare (1.1.1.1):
time dig @1.1.1.1 example.com

# Your ISP’s DNS:
time dig example.com  # (Uses default resolver)
```
**Note:** Faster times often mean the resolver has the result cached.  

---

## **8. Teaching Tips**
- **Analogy:** "Recursive resolvers are like librarians—they fetch books (IPs) from shelves (DNS hierarchy) so you don’t have to."  
- **Visual:** Show a flowchart of the resolver’s journey (root → TLD → authoritative).  
- **Discussion:** "What if your resolver lies?" (Introduce DNS spoofing and DNSSEC.)  

This hands-on approach helps students **see** how resolvers silently power every web request!

---
---
---

### **DNS Root Servers: The Internet’s "Phone Book" Directors**
Root servers are the **first step** in DNS resolution. They don’t know the IP of `example.com`, but they direct queries to the correct **Top-Level Domain (TLD)** servers (like `.com`, `.org`, `.net`).

---

## **1. What Root Servers Do**
- **Function:** Act as a "traffic cop" for DNS queries.  
- **Key Points:**  
  - There are **13 logical root server clusters** (named `A.root-servers.net` to `M.root-servers.net`).  
  - Physically, they’re **distributed globally** (about 2,000 instances via **anycast**).  
  - Operated by 12 organizations, including ICANN, Verisign, NASA, and universities.  
  - **They only return referrals** (e.g., "For `.com`, ask the `.com TLD servers`").  

---

## **2. Practical Example: Querying a Root Server**
Let’s manually simulate what happens when your browser looks up `example.com`.

### **Step 1: Ask a Root Server Directly**
Use `dig` (Linux/macOS) or `nslookup` (Windows) to query a root server:  
```bash
dig @a.root-servers.net example.com
```
**Expected Output:**  
```
;; AUTHORITY SECTION:
com.            172800  IN  NS  a.gtld-servers.net.
com.            172800  IN  NS  b.gtld-servers.net.
...
```
- **Translation:** "I don’t know `example.com`, but here are the `.com` TLD servers you should ask."

### **Step 2: Follow the Referral to the .COM TLD**
Now query one of the `.com` TLD servers:  
```bash
dig @a.gtld-servers.net example.com
```
**Output:**  
```
;; AUTHORITY SECTION:
example.com.    172800  IN  NS  elliott.ns.cloudflare.com.
```
- **Translation:** "Ask `elliott.ns.cloudflare.com` (the authoritative server for `example.com`)."

### **Step 3: Get the Final IP from Authoritative NS**
```bash
dig @elliott.ns.cloudflare.com example.com
```
**Output:**  
```
;; ANSWER SECTION:
example.com.    300     IN  A   104.20.23.154
```
- **Boom!** We got the IP—just like a recursive resolver would.

---

## **3. Cool Root Server Facts**
1. **They Rarely Change**  
   - The 13 names stay the same, but an address can change.  
   - `b.root-servers.net` [moved to a new address](https://b.root-servers.org/news/2023/05/16/new-addresses.html) in November 2023.  

2. **Anycast Magic**  
   - The "13 servers" are actually [about 2,000 copies](https://root-servers.org/) worldwide.  
   - Your query is routed to the **nearest instance** (e.g., Tokyo vs. New York).  

3. **Survives DDoS Attacks**  
   - In 2015, a **5 million QPS attack** hit root servers—they stayed up!  

4. **Find the Copy You Reach**  
   - Ask a root server which copy answered you:  
     ```bash
     dig @f.root-servers.net hostname.bind CH TXT +short
     ```

---

## **4. Demo: See a DNS Server Fail**
Ask a server that never answers. `192.0.2.1` is reserved for documentation, so nothing uses it:  
```bash
dig @192.0.2.1 example.com +time=2 +tries=1
```
**Result:** a timeout, because no server replied.

Now ask one that works:  
```bash
dig @1.1.1.1 example.com +short
```
**Lesson:** DNS needs a server that answers, which is why computers usually have more than one configured.

Editing `/etc/hosts` does not simulate this. `dig` asks DNS servers directly, and your resolver finds the root servers by itself.

**What if one root server failed?** You would not notice. Resolvers try another one, and they keep most answers in their cache.

---

## **5. Teaching Tips**
- **Visual Aid:** Show the [root server map](https://root-servers.org/) (they’re globally distributed).  
- **Metaphor:** "Root servers are like airport signage—they don’t fly you to Paris, but they point you to the right terminal (TLD)."  
- **Audience Participation:** Have students run `dig +trace` and guess the next hop.  

This hands-on approach makes the invisible DNS infrastructure **tangible**!

---
---
---
### **TLD (Top-Level Domain) Servers: The Internet’s "Department Guides"**
TLD servers manage domains under **specific extensions** (like `.com`, `.org`, `.net`). They:  
1. **Know which authoritative servers** handle each domain (e.g., "For `example.com`, ask `elliott.ns.cloudflare.com`").  
2. **Don’t store IPs**—they delegate to authoritative nameservers.  

---

## **1. Key Facts About TLD Servers**
| Feature | Details |
|---------|---------|
| **Operated by** | Registry organizations (e.g., Verisign for `.com`, PIR for `.org`). |  
| **Global Distribution** | Anycasted (multiple physical copies worldwide). |  
| **Query Example** | `dig @a.gtld-servers.net example.com` |  

---

## **2. Practical Demo: How TLD Servers Work**
Let’s manually trace how a TLD server directs queries.

### **Step 1: Find a TLD Server for `.com`**
Query a root server to discover `.com` TLD servers:  
```bash
dig @a.root-servers.net com. NS +norecurse +noall +authority
```
**Output:**  
```
com.    172800  IN  NS  a.gtld-servers.net.
com.    172800  IN  NS  b.gtld-servers.net.
... (13 total)
```

### **Step 2: Ask a TLD Server for `example.com`**
Pick one (e.g., `a.gtld-servers.net`) and query it:  
```bash
dig @a.gtld-servers.net example.com +norecurse
```
**Output:**  
```
;; AUTHORITY SECTION:
example.com.    172800  IN  NS  elliott.ns.cloudflare.com.
```
- **Translation:** "Go ask `elliott.ns.cloudflare.com` for the IP."

### **Step 3: Verify with Another TLD (e.g., `.org`)**
Repeat for `wikipedia.org`:  
```bash
# Find .org TLD servers:
dig @a.root-servers.net org. NS +norecurse +noall +authority

# Query one (e.g., a0.org.afilias-nst.info):
dig @a0.org.afilias-nst.info wikipedia.org +norecurse
```
**Output:** Delegation to `ns0.wikimedia.org` (Wikipedia’s authoritative server).

---

## **3. TLD Server Hierarchy**
TLD servers are **organized by domain type**:  
- **gTLD (Generic):** `.com`, `.org`, `.net` (managed by ICANN/registries).  
- **ccTLD (Country Code):** `.uk`, `.jp`, `.in` (managed by national orgs).  

**Example:**  
```bash
# Query .uk TLD servers:
dig @a.root-servers.net uk. NS +norecurse +noall +authority
```

---

## **4. What If TLD Servers Fail?**
Names already in a resolver's cache keep working until their TTL runs out. After that, new lookups for that ending fail.

Watch a TTL count down. Run this twice, a few seconds apart:  
```bash
dig @1.1.1.1 example.com +noall +answer
```
The number after the name is the time left in seconds. It may not fall every time, because large resolvers have many caches.

---

## **5. TLD vs. Root vs. Recursive**
| **Root Server** | **TLD Server** | **Recursive Resolver** |
|----------------|---------------|-----------------------|
| Directs to TLDs | Directs to authoritative servers | Fetches full answer for users |  
| 13 logical clusters | Hundreds of instances (e.g., 13 for `.com`) | Thousands (e.g., ISP/public DNS) |  
| Example: `a.root-servers.net` | Example: `a.gtld-servers.net` | Example: `8.8.8.8` |  

---

## **6. Teaching Tips**
- **Metaphor:** "TLD servers are like library sections—`.com` is 'Fiction', `.org` is 'Non-Fiction'."  
- **Visual:** Show the [IANA TLD database](https://data.iana.org/TLD/tlds-alpha-by-domain.txt).  
- **Quiz:** "What’s the difference between `a.gtld-servers.net` and `ns1.example.com`?"  

---

### **Full DNS Journey Recap**
1. **Root:** "Ask `.com`."  
2. **TLD:** "Ask `elliott.ns.cloudflare.com`."  
3. **Authoritative:** "Here’s the IP: `104.20.23.154`."  
4. **Recursive Resolver:** Caches and returns the IP to you.  

---

## **7. Optional Deep Dive: TLD Abuse Prevention**
TLD operators:  
- **Enforce domain registration rules** (e.g., `.edu` for schools).  
- **Shut down malicious domains** (e.g., phishing sites).  

A registry can remove a domain from its zone. The TLD server then answers `NXDOMAIN`, which means "this name does not exist". You get the same answer for a name nobody registered, so `NXDOMAIN` alone does not prove a domain was banned.

---
---
---

### **Authoritative DNS Servers: The Internet’s "Source of Truth"**
Authoritative servers hold the **official DNS records** for a domain (e.g., `example.com`). They:  
1. **Store the actual IPs** (A/AAAA records), mail servers (MX), and other DNS data.  
2. **Only answer for their own domains** (unlike recursive resolvers, which fetch data from others).  

---

## **1. Key Facts About Authoritative Servers**  
| Feature | Details |  
|---------|---------|  
| **Operated by** | Domain owners or their DNS hosting provider (e.g., Cloudflare, AWS Route 53). |  
| **Record Types** | A (IPv4), AAAA (IPv6), MX (mail), CNAME (aliases), TXT (verification), etc. |  
| **Query Example** | `dig @ns1.example.com example.com` |  

---

## **2. Practical Demo: Querying Authoritative Servers**  
### **Step 1: Find Authoritative Nameservers for a Domain**  
Use `dig` to discover who owns `example.com`’s DNS:  
```bash  
dig +short NS example.com  
```  
**Output:**  
```  
hera.ns.cloudflare.com.  
elliott.ns.cloudflare.com.  
```  
*(These are the authoritative servers for `example.com`.)*  

### **Step 2: Query the Authoritative Server Directly**  
Ask `elliott.ns.cloudflare.com` for `example.com`’s IP:  
```bash  
dig @elliott.ns.cloudflare.com example.com +short  
```  
**Output:**  
```  
104.20.23.154  
172.66.147.243  
```  
**Compare to a recursive resolver (e.g., Google DNS):**  
```bash  
dig @8.8.8.8 example.com +short  
```  
*(Usually the same result, but fetched via recursion. Some sites give different answers in different places.)*  

### **Step 3: Fetch Other Record Types**  
Ask for mail servers (MX records):  
```bash  
dig @elliott.ns.cloudflare.com example.com MX +short  
```  
**Output:**  
```  
0 .  
```  
*(This is a "null MX" record. It says that `example.com` accepts no email.)*  

---

## **3. How Authoritative Servers Work**  
- **Zone Files:** Store DNS records in text files (e.g., `example.com.zone`).  
- **Primary/Secondary Setup:**  
  - **Primary (Master):** Where records are edited.  
  - **Secondary (Slave):** Syncs from primary for redundancy.  

**Example Zone File Snippet:**  
```  
example.com.   300    IN  A     192.0.2.10  
www           3600   IN  CNAME example.com.  
```  

---

## **4. What If Authoritative Servers Fail?**
The same rule applies, but only for that domain: cached answers work until the TTL runs out, then lookups fail. This is why a domain should have at least two name servers:  
```bash
dig +short NS example.com
```

---

## **5. Authoritative vs. Recursive vs. TLD**  
| **Authoritative** | **Recursive** | **TLD** |  
|------------------|--------------|---------|  
| Holds final DNS data | Fetches data from others | Delegates to authoritative |  
| Only answers for its domains | Answers for any domain | Only answers for its TLD |  
| Example: `ns1.example.com` | Example: `8.8.8.8` | Example: `a.gtld-servers.net` |  

---

## **6. Advanced: Zone Transfers (AXFR)**  
Authoritative servers can replicate data via **AXFR** (zone transfers).  
**Try (usually restricted):**  
```bash  
dig @elliott.ns.cloudflare.com example.com AXFR  
```  
*(Most servers block this for security.)*  

---

## **7. Teaching Tips**  
- **Metaphor:** "Authoritative servers are like birth certificates—they’re the official source."  
- **Live Demo:**  
  1. Show `dig NS` to find authoritative servers.  
  2. Query them directly vs. recursive resolvers.  
- **Discussion:** "What happens if authoritative servers go down?"  
  - Answer: The domain becomes unreachable (unless cached).  

---

## **8. Optional: Set Up Your Own Authoritative Server**  
For hands-on learners, set up a small test server with `bind9`. Keep it inside your lab, not on the internet:  
```bash  
# Linux (Debian/Ubuntu):  
sudo apt install bind9  
sudo nano /etc/bind/db.mylab.test         # Write your test zone  
sudo nano /etc/bind/named.conf.local      # Tell BIND about the zone  
sudo named-checkconf                      # Check for mistakes  
sudo systemctl restart named  
```  

---

### **Full DNS Journey Recap**  
1. **Root:** "Ask `.com`."  
2. **TLD:** "Ask `elliott.ns.cloudflare.com`."  
3. **Authoritative:** "Here’s the IP: `104.20.23.154`."  
4. **Recursive Resolver:** Returns the IP to your browser.  

This breakdown makes authoritative servers **tangible**—no more "magic" DNS! 🎯
