# DNS Lab

[Watch the video](https://www.youtube.com/watch?v=ekiTRT8xwNs) | [Tutorial](dns_tutorial.md) | [Deep dive](dns_TeachingMaterial.md) | [Chapter 3](README.md)

Follow a domain name from your browser to its IP address.

> **Note:** `example.com` moves between addresses and name servers. Your results may differ from the sample output.

---

### **1. Set Up the Lab Environment**
**Tools Needed:**
- A computer (Windows/macOS/Linux)
- Command Prompt/Terminal
- Wireshark (optional, for packet capture)
- Browser (Chrome/Firefox)

---

### **2. Demonstration Steps**

#### **Step 1: Clear Local DNS Cache (Start Fresh)**
- **Windows:**  
  ```bash
  ipconfig /flushdns
  ```
- **macOS:**  
  ```bash
  sudo dscacheutil -flushcache
  sudo killall -HUP mDNSResponder
  ```
- **Linux, if it uses systemd-resolved:**  
  ```bash
  sudo resolvectl flush-caches
  ```

#### **Step 2: Simulate a User Request**
- Open a browser and type `example.com` (but don’t press Enter yet).  
- Explain: "This is Step 1—the user makes a request."

#### **Step 3: Check Local DNS Cache (Before Loading)**
- **Windows:**  
  ```bash
  ipconfig /displaydns | findstr example.com
  ```
- **macOS/Linux:**  
  ```bash
  grep example.com /etc/hosts
  ```
  This checks the hosts file, which your computer reads before it asks DNS. It is not the cache.
- **Expected Output:** Nothing (since cache was flushed).  
- **Explain:** "Step 2—the OS checks its local cache but finds nothing."

#### **Step 4: Capture DNS Traffic (Optional)**
- Open **Wireshark** and filter for `DNS` packets.  
- **Explain:** "We’ll now see the DNS query in action."

#### **Step 5: Trigger DNS Resolution**
- Press **Enter** in the browser.  
- **Simultaneously**, run:  
  ```bash
  nslookup example.com  # Windows/macOS/Linux
  ```
  or  
  ```bash
  dig example.com  # macOS/Linux (more detailed)
  ```
- **Expected Output:**  
  ```
  Non-authoritative answer:
  Name: example.com
  Address: 104.20.23.154
  ```
- **Explain:** "Step 3—the request goes to a recursive resolver (your ISP or public DNS like 8.8.8.8)."

#### **Step 6: Trace the DNS Hierarchy**
Use `dig +trace` (macOS/Linux) to show the full resolution path:  
```bash
dig +trace example.com
```
**Output Breakdown:**  
1. **Root Nameserver (Step 4):**  
   ```
   .			86400	IN	NS	a.root-servers.net.
   ```
2. **TLD (.com) Server (Step 5):**  
   ```
   com.		172800	IN	NS	a.gtld-servers.net.
   ```
3. **Authoritative Nameserver (Step 6):**  
   ```
   example.com.	172800	IN	NS	elliott.ns.cloudflare.com.
   ```
4. **IP Returned (Step 7):**  
   ```
   example.com.	300	IN	A	104.20.23.154
   ```

#### **Step 7: Verify Browser Connection**
- Open browser **Developer Tools** (F12) → **Network Tab**.  
- Reload `example.com`, select the first request and check **Remote Address** under "Headers".  
- **Explain:** "Step 8—the browser connects to the IP and loads the site."

---

### **3. Visual Recap (For Audience)**
Use this table to summarize:

| Step | Process | Command/Tool | What Happens |
|------|---------|--------------|--------------|
| 1 | User Request | Browser | You type `example.com` |
| 2 | Local Cache Check | `ipconfig /displaydns` | OS checks cache |
| 3 | Recursive Resolver | `nslookup`/`dig` | ISP or public DNS handles query |
| 4 | Root Nameserver | `dig +trace` | Redirects to `.com` TLD |
| 5 | TLD Nameserver | `dig +trace` | Redirects to authoritative NS |
| 6 | Authoritative NS | `dig +trace` | Returns the IP address |
| 7 | IP Returned | `ping example.com` | Browser gets the IP |
| 8 | Website Loaded | Browser DevTools | HTTP connection to IP |

---

### **4. Optional Advanced Demo**
- **Change DNS Resolver:**  
  ```bash
  nslookup example.com 8.8.8.8  # Use Google DNS
  ```
- **Use the hosts file instead of DNS:**  
  Add this line to `/etc/hosts` (macOS/Linux) or `C:\Windows\System32\drivers\etc\hosts` (Windows). You need administrator rights:  
  ```
  127.0.0.1 mylab.test
  ```
  Then run `ping mylab.test`. The name works, although no DNS server knows it. Remove the line when you finish.  
  **Security lesson:** malware can edit this file to send you to a fake site, so check it during an investigation.

---

### **Teaching Tips**
- **For Beginners:** Focus on Steps 1–3 and 8 (high-level flow).  
- **For Tech Audiences:** Include `dig +trace` and Wireshark.  
- **Interactive Quiz:** Ask, "What happens if the root server is down?" (Answer: very little. There are 13 root server names with about 2,000 copies worldwide, and resolvers keep answers in their cache.)

**Next:** [DNS deep dive](dns_TeachingMaterial.md)
