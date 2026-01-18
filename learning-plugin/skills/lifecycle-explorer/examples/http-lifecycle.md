# Example: HTTP Request Lifecycle

This is an example output for the topic "HTTP Request Lifecycle" showing how all the components (Browser, DNS, TCP, TLS, Server, Application) interact when you visit a website.

---

## Key Components

| Component | Role | Key State/Data |
|-----------|------|----------------|
| **Browser** | User agent that initiates requests | URL, cache, cookies, connection pool |
| **DNS Resolver** | Translates domain names to IP addresses | DNS cache, nameserver hierarchy |
| **TCP Stack** | Provides reliable, ordered data delivery | Sequence numbers, buffers, timers |
| **TLS Engine** | Encrypts communication | Certificates, session keys, cipher suites |
| **Load Balancer** | Distributes requests across servers | Backend pool, health status |
| **Web Server (nginx)** | Handles HTTP protocol, serves static files | Configuration, file cache |
| **Application Server** | Runs business logic | Sessions, database connections |
| **Database** | Stores and retrieves data | Tables, indexes, query cache |

## Interaction Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              USER DEVICE                                 │
│                                                                          │
│   ┌──────────────────────────────────────────────────────────────┐     │
│   │                         BROWSER                               │     │
│   │                                                               │     │
│   │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────────────┐ │     │
│   │  │ URL Bar │─>│ Parser  │─>│ Cache   │─>│ Network Layer   │ │     │
│   │  │         │  │         │  │ Check   │  │                 │ │     │
│   │  └─────────┘  └─────────┘  └─────────┘  └────────┬────────┘ │     │
│   │                                                   │          │     │
│   └───────────────────────────────────────────────────┼──────────┘     │
│                                                       │                 │
└───────────────────────────────────────────────────────┼─────────────────┘
                                                        │
            ┌───────────────────────────────────────────┴───────────┐
            │                                                        │
            v                                                        │
┌──────────────────────┐                                            │
│     DNS RESOLVER     │                                            │
│                      │                                            │
│  Browser Cache       │                                            │
│       ↓ miss         │                                            │
│  OS Cache            │                                            │
│       ↓ miss         │                                            │
│  Router Cache        │                                            │
│       ↓ miss         │                                            │
│  ISP DNS Server      │                                            │
│       ↓ miss         │                                            │
│  Root → TLD → Auth   │                                            │
│                      │                                            │
│  Returns: 93.184.216.34                                           │
└──────────┬───────────┘                                            │
           │ IP Address                                             │
           v                                                        │
┌─────────────────────────────────────────────────────────────────────────┐
│                           TCP CONNECTION                                 │
│                                                                          │
│   Client (Browser)                              Server (93.184.216.34)  │
│         │                                              │                 │
│         │─────────── SYN (seq=100) ──────────────────>│                 │
│         │                                              │                 │
│         │<────────── SYN-ACK (seq=300, ack=101) ──────│                 │
│         │                                              │                 │
│         │─────────── ACK (ack=301) ──────────────────>│                 │
│         │                                              │                 │
│         │        [CONNECTION ESTABLISHED]              │                 │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
           │
           v
┌─────────────────────────────────────────────────────────────────────────┐
│                           TLS HANDSHAKE                                  │
│                                                                          │
│   Client                                                   Server       │
│     │                                                        │          │
│     │──── ClientHello (TLS 1.3, cipher suites, random) ────>│          │
│     │                                                        │          │
│     │<─── ServerHello (chosen cipher, certificate, ─────────│          │
│     │     key share, encrypted extensions)                   │          │
│     │                                                        │          │
│     │  [Verify certificate chain to trusted root CA]        │          │
│     │  [Derive session keys from key exchange]              │          │
│     │                                                        │          │
│     │──── Finished (encrypted with session key) ───────────>│          │
│     │                                                        │          │
│     │<─── Finished ─────────────────────────────────────────│          │
│     │                                                        │          │
│     │        [SECURE CONNECTION ESTABLISHED]                 │          │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
           │
           v (All following traffic encrypted)
┌─────────────────────────────────────────────────────────────────────────┐
│                           HTTP REQUEST                                   │
│                                                                          │
│  GET /api/users/123 HTTP/1.1                                            │
│  Host: api.example.com                                                   │
│  User-Agent: Mozilla/5.0 (Macintosh; ...)                               │
│  Accept: application/json                                                │
│  Authorization: Bearer eyJhbGciOiJIUzI1NiIs...                          │
│  Cookie: session_id=abc123                                               │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
           │
           v
┌─────────────────────────────────────────────────────────────────────────┐
│                         LOAD BALANCER (nginx)                            │
│                                                                          │
│  1. Receive request                                                      │
│  2. Check health of backend servers                                      │
│  3. Apply load balancing algorithm (round-robin, least-conn, etc.)      │
│  4. Forward to selected backend: app-server-02                          │
│  5. Add headers: X-Real-IP, X-Forwarded-For                             │
│                                                                          │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 v
┌─────────────────────────────────────────────────────────────────────────┐
│                       APPLICATION SERVER (Node.js)                       │
│                                                                          │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐              │
│  │   Middleware │───>│    Router    │───>│  Controller  │              │
│  │              │    │              │    │              │              │
│  │ - Parse JSON │    │ /api/users   │    │ UserController│              │
│  │ - Auth check │    │ /:id         │    │ .getById()   │              │
│  │ - Logging    │    │              │    │              │              │
│  └──────────────┘    └──────────────┘    └──────┬───────┘              │
│                                                  │                       │
│                                                  v                       │
│                                         ┌──────────────┐                │
│                                         │    Model     │                │
│                                         │ User.find()  │                │
│                                         └──────┬───────┘                │
│                                                │                         │
└────────────────────────────────────────────────┼─────────────────────────┘
                                                 │
                                                 v
┌─────────────────────────────────────────────────────────────────────────┐
│                            DATABASE (PostgreSQL)                         │
│                                                                          │
│  1. Receive query: SELECT * FROM users WHERE id = 123                   │
│  2. Check query cache (miss)                                            │
│  3. Parse and plan query                                                 │
│  4. Check buffer cache for page (hit!)                                  │
│  5. Return row data                                                      │
│                                                                          │
│  Time: 2ms                                                               │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
           │
           │ Response bubbles back up
           v
┌─────────────────────────────────────────────────────────────────────────┐
│                           HTTP RESPONSE                                  │
│                                                                          │
│  HTTP/1.1 200 OK                                                         │
│  Content-Type: application/json                                          │
│  Content-Length: 234                                                     │
│  Cache-Control: private, max-age=60                                      │
│  X-Response-Time: 45ms                                                   │
│                                                                          │
│  {"id": 123, "name": "Alice", "email": "alice@example.com"}             │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
           │
           v (Back through TLS → TCP → Network → Browser)
┌─────────────────────────────────────────────────────────────────────────┐
│                       BROWSER RENDERING                                  │
│                                                                          │
│  1. Receive response                                                     │
│  2. Decompress if gzipped                                               │
│  3. Parse JSON                                                           │
│  4. Update DOM/React state                                              │
│  5. Re-render affected components                                        │
│  6. Display to user                                                      │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

## Lifecycle Walkthrough

### Step 1: URL Entry and Parsing

**Actor:** Browser
**Action:**
1. User types `https://api.example.com/api/users/123` or clicks a link
2. Browser parses URL into components:
   - Protocol: `https`
   - Host: `api.example.com`
   - Path: `/api/users/123`
3. Browser checks local cache for response
4. If cached and fresh → display immediately (done!)
5. If not → proceed to DNS lookup

**State Change:** URL parsed, cache miss
**Triggers:** DNS resolution needed

---

### Step 2: DNS Resolution

**Actor:** DNS Resolver (hierarchical)
**Action:**
1. Browser cache check → miss
2. OS resolver cache → miss
3. Query ISP's recursive resolver
4. ISP resolver queries:
   - Root DNS server → "go ask .com TLD"
   - .com TLD server → "go ask example.com authoritative"
   - example.com authoritative → "api.example.com is 93.184.216.34"
5. IP address cached at each level (TTL-based)

**State Change:** Domain → IP mapping established
**Timing:** 20-120ms (if not cached), <1ms (if cached)
**Triggers:** TCP connection can begin

---

### Step 3: TCP Connection (Three-Way Handshake)

**Actor:** TCP Stack (OS Kernel)
**Action:**
1. **SYN:** Client sends connection request
   - Picks random initial sequence number (ISN)
   - Sets SYN flag
2. **SYN-ACK:** Server acknowledges and requests connection
   - Picks its own ISN
   - Acknowledges client's ISN + 1
3. **ACK:** Client confirms
   - Connection established (ESTABLISHED state)

**State Change:** TCP connection open
**Timing:** 1 RTT (round-trip time), typically 10-100ms
**Triggers:** TLS handshake for HTTPS

---

### Step 4: TLS Handshake (TLS 1.3)

**Actor:** TLS Engine
**Action:**
1. **ClientHello:** Browser sends supported cipher suites, TLS version, random
2. **ServerHello:** Server chooses cipher suite, sends certificate
3. **Certificate Verification:**
   - Browser checks certificate chain
   - Verifies domain matches
   - Checks expiration
   - Validates signatures back to trusted root CA
4. **Key Exchange:** Derive shared session keys (Diffie-Hellman)
5. **Finished:** Both sides confirm handshake complete

**State Change:** Encrypted channel established
**Timing:** 1-2 RTT with TLS 1.3
**Triggers:** HTTP request can be sent

---

### Step 5: HTTP Request

**Actor:** Browser
**Action:**
1. Construct HTTP request:
   - Method: GET
   - Path: /api/users/123
   - Headers: Host, User-Agent, Accept, Cookie, Authorization
2. Serialize to bytes
3. Encrypt with TLS session key
4. Send over TCP connection

**State Change:** Request in flight
**Triggers:** Server processing begins

---

### Step 6: Load Balancer Routing

**Actor:** Load Balancer (nginx/HAProxy)
**Action:**
1. Terminate TLS (if doing SSL termination)
2. Parse HTTP request
3. Check health status of backend servers
4. Apply load balancing algorithm:
   - Round Robin: next server in rotation
   - Least Connections: server with fewest active requests
   - IP Hash: same client always goes to same server
5. Forward request to selected backend
6. Add proxy headers (X-Forwarded-For, X-Real-IP)

**State Change:** Request routed to backend
**Triggers:** Application processing

---

### Step 7: Application Processing

**Actor:** Application Server (Node.js/Python/etc.)
**Action:**
1. **Middleware pipeline:**
   - Parse body (JSON/form data)
   - Validate authentication token
   - Check authorization
   - Log request
2. **Router matching:** Match path to handler
3. **Controller logic:**
   - Validate input parameters
   - Call business logic/model
4. **Database query:** Fetch required data
5. **Response construction:** Format data as JSON

**State Change:** Response generated
**Timing:** Varies wildly (10ms - 10s)
**Triggers:** Response sent back

---

### Step 8: Database Query

**Actor:** Database (PostgreSQL/MySQL)
**Action:**
1. Receive query over connection pool
2. Parse SQL
3. Check query plan cache
4. Execute plan:
   - Index lookup (B-tree traversal)
   - Fetch data pages
   - Filter and project
5. Return result set

**State Change:** Data retrieved
**Timing:** 1-100ms typically
**Triggers:** App server continues processing

---

### Step 9: Response Journey Back

**Actor:** All components in reverse
**Action:**
1. App server serializes response → sends to load balancer
2. Load balancer forwards to client → may add caching headers
3. Response encrypted with TLS → sent over TCP
4. TCP ensures reliable delivery → retransmits if needed
5. Browser receives → decrypts → parses

**State Change:** Response delivered
**Triggers:** Browser rendering

---

### Step 10: Browser Rendering

**Actor:** Browser
**Action:**
1. Parse response (JSON/HTML/etc.)
2. For HTML: construct DOM tree
3. For JSON (API): update application state
4. Trigger React/Vue/Angular re-render
5. Paint updated UI to screen

**State Change:** UI updated, user sees result
**Triggers:** User interaction or nothing (complete)

---

## Real-World Scenario: Loading a Product Page

### Setup

User clicks "View Details" for a product on an e-commerce site. The page needs:
- Product info (from Product service)
- Price info (from Pricing service)
- Inventory status (from Inventory service)
- Reviews (from Reviews service)

### Timeline

```
Time    Event
──────────────────────────────────────────────────────────────
0ms     User clicks "View Details"
1ms     Browser constructs request for /products/SKU-12345
2ms     DNS lookup (cached) → IP resolved
3ms     TCP connection reused (HTTP Keep-Alive)
3ms     Request sent: GET /products/SKU-12345

45ms    Load balancer receives → routes to app-03
46ms    Auth middleware validates JWT token
47ms    Rate limiter checks → OK (50 requests remaining)

48ms    Controller starts parallel fetches:
        ├── Product DB query (starts)
        ├── Pricing service call (starts)
        ├── Inventory service call (starts)
        └── Reviews service call (starts)

55ms    Product DB returns (7ms)
62ms    Pricing service returns (14ms)
58ms    Inventory service returns (10ms)
95ms    Reviews service returns (47ms) ← Slowest!

96ms    Controller aggregates all data
98ms    JSON response serialized
99ms    Response sent

145ms   Browser receives response
146ms   React parses JSON, updates state
148ms   Virtual DOM diffing
150ms   Real DOM updated
155ms   User sees product page

Total: 155ms (sub-200ms = feels instant!)
```

### Key Observations

1. **Connection reuse**: No TCP/TLS handshake needed (saved ~100ms)
2. **Parallel fetches**: All 4 data sources fetched simultaneously
3. **Critical path**: Reviews service is the bottleneck (47ms)
4. **Optimization opportunity**: Could lazy-load reviews below the fold

---

## Edge Cases and Variations

### What if DNS fails?

**Symptom:** "DNS_PROBE_FINISHED_NXDOMAIN" error
**Cause:** Domain doesn't exist or DNS server unreachable
**Solution:** Try different DNS server, check domain spelling

### What if TLS certificate is invalid?

**Symptom:** "Your connection is not private" warning
**Causes:** Expired certificate, wrong domain, untrusted CA
**Solution:** User can proceed (risky) or site must fix certificate

### What if server is overloaded?

**Symptom:** HTTP 503 Service Unavailable, or timeouts
**Handling:**
- Load balancer health checks remove sick servers
- Circuit breaker pattern prevents cascade failures
- Client retries with exponential backoff

### What about HTTP/2 and HTTP/3?

**HTTP/2 improvements:**
- Multiplexing: multiple requests over single connection
- Header compression: reduces overhead
- Server push: proactively send resources

**HTTP/3 improvements:**
- QUIC protocol: built on UDP, faster handshakes
- No head-of-line blocking at transport layer
- Better performance on unreliable networks

---

## Summary: The Big Picture

```
User clicks link
       │
       v
┌──────────────────────────────────────────────────────────┐
│                      CLIENT SIDE                          │
│                                                           │
│  URL Parse → DNS Lookup → TCP Connect → TLS Handshake    │
│                                                           │
└────────────────────────┬─────────────────────────────────┘
                         │
                   HTTP Request
                         │
                         v
┌──────────────────────────────────────────────────────────┐
│                     SERVER SIDE                           │
│                                                           │
│  Load Balancer → Web Server → App Server → Database      │
│                                                           │
└────────────────────────┬─────────────────────────────────┘
                         │
                   HTTP Response
                         │
                         v
┌──────────────────────────────────────────────────────────┐
│                     BACK TO CLIENT                        │
│                                                           │
│  Decrypt → Parse → Render → Display                      │
│                                                           │
└──────────────────────────────────────────────────────────┘
                         │
                         v
                    User sees page!
```

Every webpage you visit goes through this entire journey, typically in under 500ms!
