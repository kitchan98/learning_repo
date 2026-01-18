# Domain-Specific Patterns for Lifecycle Exploration

This reference provides detailed patterns for explaining concepts across different technical domains.

## Operating Systems

### Key Concept Areas

| Area | Core Components | Key Interactions |
|------|-----------------|------------------|
| Process Management | PCB, Scheduler, Dispatcher, CPU | Process state transitions, context switching |
| Memory Management | MMU, Page Table, TLB, Frames | Address translation, page faults, swapping |
| File Systems | Inode, Directory, Buffer Cache, Disk | Open/read/write operations, caching |
| I/O Systems | Device Controller, Driver, Buffer, DMA | Interrupt handling, device queuing |
| Synchronization | Mutex, Semaphore, Monitor, Condition | Lock acquisition, waiting, signaling |

### Process Management Deep Dive

**Components and Their Interactions:**

```
                    ┌─────────────┐
                    │   New Job   │
                    └──────┬──────┘
                           │ admit
                           v
┌─────────────────────────────────────────────────────────┐
│                      READY QUEUE                         │
│  [P1] -> [P2] -> [P3] -> [P4]                           │
└─────────────────────┬───────────────────────────────────┘
                      │ dispatch (by Scheduler)
                      v
              ┌───────────────┐
              │   RUNNING     │ <--- Only ONE process here
              │   (on CPU)    │      at a time (per core)
              └───┬───────┬───┘
                  │       │
    timeout/      │       │ I/O request
    preempt       │       │ or wait
                  │       v
                  │   ┌───────────────┐
                  │   │   WAITING     │
                  │   │   (blocked)   │
                  │   └───────┬───────┘
                  │           │ I/O complete
                  │           │ or event
                  v           v
            ┌─────────────────────┐
            │    READY QUEUE      │ (back to ready)
            └─────────────────────┘
```

**State Transition Details:**

| From | To | Trigger | Action |
|------|-----|---------|--------|
| New | Ready | Job admitted by scheduler | PCB created, resources allocated |
| Ready | Running | Scheduler selects process | Context loaded, CPU assigned |
| Running | Ready | Timer interrupt/preemption | Context saved, back to queue |
| Running | Waiting | I/O request or wait() | Context saved, added to wait queue |
| Waiting | Ready | I/O complete or signal() | Moved to ready queue |
| Running | Terminated | exit() or kill | Resources deallocated, PCB freed |

### Memory Management Deep Dive

**Virtual Memory Components:**

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Process (CPU)  │     │       MMU       │     │  Physical RAM   │
│                 │     │                 │     │                 │
│ Virtual Addr    │────>│ Translation     │────>│ Physical Addr   │
│ 0x00401000      │     │                 │     │ 0x000F2000      │
└─────────────────┘     └────────┬────────┘     └─────────────────┘
                                 │
                        ┌────────v────────┐
                        │   Page Table    │
                        │                 │
                        │ VPN -> PFN      │
                        │ Page 0x401 ->   │
                        │     0x0F2       │
                        └────────┬────────┘
                                 │
                        ┌────────v────────┐
                        │      TLB        │
                        │  (Fast Cache)   │
                        └─────────────────┘
```

## Networking

### Key Concept Areas

| Area | Core Components | Key Interactions |
|------|-----------------|------------------|
| TCP/IP | Socket, TCB, Buffers, Timer | Connection establishment, data flow |
| HTTP | Client, Server, Request, Response | Request/response cycle, headers |
| DNS | Resolver, Cache, Nameserver | Recursive/iterative queries |
| TLS/SSL | Certificate, Keys, Cipher Suite | Handshake, encryption |
| Load Balancing | LB, Backend Pool, Health Check | Request distribution |

### TCP Connection Lifecycle

```
CLIENT                                     SERVER
   │                                          │
   │                                     [LISTEN]
   │                                          │
   ├────────── SYN (seq=x) ──────────────────>│
   │                                    [SYN_RCVD]
   │<──────── SYN-ACK (seq=y, ack=x+1) ───────┤
[SYN_SENT]                                    │
   │                                          │
   ├────────── ACK (ack=y+1) ─────────────────>│
   │                                   [ESTABLISHED]
[ESTABLISHED]                                 │
   │                                          │
   │<═══════════ DATA TRANSFER ══════════════>│
   │                                          │
   ├────────── FIN ───────────────────────────>│
[FIN_WAIT_1]                            [CLOSE_WAIT]
   │<──────── ACK ────────────────────────────┤
[FIN_WAIT_2]                                  │
   │<──────── FIN ────────────────────────────┤
   │                                    [LAST_ACK]
   ├────────── ACK ───────────────────────────>│
[TIME_WAIT]                              [CLOSED]
   │
   │ (2MSL timeout)
   │
[CLOSED]
```

### HTTP Request Lifecycle

```
┌──────────┐    ┌─────────┐    ┌─────────┐    ┌──────────┐    ┌────────┐
│  User    │───>│ Browser │───>│   DNS   │───>│  Server  │───>│ App    │
│  Action  │    │         │    │         │    │ (nginx)  │    │ Logic  │
└──────────┘    └────┬────┘    └─────────┘    └────┬─────┘    └───┬────┘
                     │                              │              │
                     │  1. Parse URL                │              │
                     │  2. Check cache              │              │
                     │  3. DNS lookup ─────────────>│              │
                     │  4. TCP connect ────────────>│              │
                     │  5. TLS handshake ──────────>│              │
                     │  6. HTTP request ───────────>│              │
                     │                              │  7. Route ───>│
                     │                              │<─ 8. Process ─┤
                     │<──────── 9. Response ────────┤              │
                     │                              │              │
```

## Databases

### Key Concept Areas

| Area | Core Components | Key Interactions |
|------|-----------------|------------------|
| Transactions | Transaction Manager, Locks, Log | Begin, commit, rollback |
| Query Execution | Parser, Optimizer, Executor | Query planning, execution |
| Indexing | B-tree, Hash, Pages | Lookup, insert, delete |
| Replication | Primary, Replica, WAL | Write propagation, failover |
| Concurrency | Lock Manager, MVCC, Isolation | Read/write conflicts |

### Transaction Lifecycle (ACID)

```
BEGIN TRANSACTION
        │
        v
┌───────────────────────────────────────────────────────┐
│                    ACTIVE STATE                        │
│                                                        │
│  ┌─────────────┐    ┌─────────────┐    ┌───────────┐ │
│  │ Read Data   │───>│ Lock Row    │───>│ Modify    │ │
│  │ (SELECT)    │    │ (X/S Lock)  │    │ (UPDATE)  │ │
│  └─────────────┘    └─────────────┘    └───────────┘ │
│         │                  │                  │       │
│         v                  v                  v       │
│  ┌─────────────────────────────────────────────────┐ │
│  │        WRITE-AHEAD LOG (WAL/Redo Log)           │ │
│  │  [LSN: 100] UPDATE users SET name='X' WHERE...  │ │
│  └─────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────┘
        │
        │ COMMIT requested
        v
┌───────────────────────────────────────────────────────┐
│               PARTIALLY COMMITTED                      │
│                                                        │
│  1. Flush WAL to disk (durability guarantee)          │
│  2. Write commit record to log                         │
└───────────────────────────────────────────────────────┘
        │
        │ WAL flushed successfully
        v
┌───────────────────────────────────────────────────────┐
│                    COMMITTED                           │
│                                                        │
│  1. Release all locks                                  │
│  2. Make changes visible to other transactions         │
│  3. Clean up transaction resources                     │
└───────────────────────────────────────────────────────┘

        │ (Error at any point)
        v
┌───────────────────────────────────────────────────────┐
│                     ABORTED                            │
│                                                        │
│  1. Read WAL in reverse                                │
│  2. Undo all changes (rollback)                        │
│  3. Release all locks                                  │
│  4. Transaction never happened (atomicity)             │
└───────────────────────────────────────────────────────┘
```

## Web Development

### Key Concept Areas

| Area | Core Components | Key Interactions |
|------|-----------------|------------------|
| Request/Response | Client, Router, Controller, View | MVC flow |
| Authentication | Session, Token, Identity Provider | Login flow, token refresh |
| Event Loop | Call Stack, Event Queue, Web APIs | Async execution |
| State Management | Store, Actions, Reducers | State updates, subscriptions |

### JavaScript Event Loop

```
┌─────────────────────────────────────────────────────────────┐
│                     JAVASCRIPT ENGINE                        │
│  ┌────────────────┐                                         │
│  │   CALL STACK   │  <- Currently executing code            │
│  │                │                                         │
│  │  [function C]  │                                         │
│  │  [function B]  │                                         │
│  │  [function A]  │                                         │
│  │  [global]      │                                         │
│  └────────────────┘                                         │
└─────────────────────────────────────────────────────────────┘
         │
         │ Stack empty? Check queues!
         v
┌─────────────────────────────────────────────────────────────┐
│                      EVENT LOOP                              │
│                                                              │
│   1. Execute all code in Call Stack                         │
│   2. Check Microtask Queue (Promises, queueMicrotask)       │
│   3. Execute ALL microtasks until empty                     │
│   4. Check Macrotask Queue (setTimeout, I/O, events)        │
│   5. Execute ONE macrotask                                  │
│   6. Go to step 2                                           │
└─────────────────────────────────────────────────────────────┘
         │
         v
┌────────────────────┐     ┌────────────────────┐
│  MICROTASK QUEUE   │     │  MACROTASK QUEUE   │
│  (higher priority) │     │  (lower priority)  │
│                    │     │                    │
│  [Promise.then()]  │     │  [setTimeout()]    │
│  [async/await]     │     │  [setInterval()]   │
│  [MutationObserver]│     │  [I/O callbacks]   │
│                    │     │  [UI rendering]    │
└────────────────────┘     └────────────────────┘
```

## Distributed Systems

### Key Concept Areas

| Area | Core Components | Key Interactions |
|------|-----------------|------------------|
| Consensus | Leader, Followers, Log | Proposal, voting, commit |
| Replication | Primary, Replicas, Sync/Async | Write propagation |
| Partitioning | Shards, Hash/Range, Router | Request routing |
| Service Discovery | Registry, Health Check, Client | Registration, lookup |

### Raft Consensus Lifecycle

```
                    INITIAL STATE
                         │
                         v
┌─────────────────────────────────────────────────────────────┐
│                      FOLLOWER                                │
│                                                              │
│  - Wait for heartbeats from leader                          │
│  - Apply committed log entries                               │
│  - Forward client requests to leader                         │
│                                                              │
│  Timeout: election_timeout (150-300ms, randomized)          │
└─────────────────────────────────────────────────────────────┘
         │
         │ No heartbeat received within timeout
         v
┌─────────────────────────────────────────────────────────────┐
│                     CANDIDATE                                │
│                                                              │
│  1. Increment current term                                   │
│  2. Vote for self                                            │
│  3. Reset election timer                                     │
│  4. Send RequestVote RPCs to all other servers              │
│                                                              │
│  Outcomes:                                                   │
│  - Win election (majority votes) -> become Leader           │
│  - Receive heartbeat from valid leader -> become Follower   │
│  - Election timeout -> start new election                   │
└─────────────────────────────────────────────────────────────┘
         │
         │ Received majority of votes
         v
┌─────────────────────────────────────────────────────────────┐
│                       LEADER                                 │
│                                                              │
│  1. Send initial empty AppendEntries (heartbeats)           │
│  2. Accept client requests                                   │
│  3. Replicate log entries to followers                       │
│  4. Commit entries when majority acknowledge                 │
│  5. Send periodic heartbeats                                 │
│                                                              │
│  If discovers higher term -> step down to Follower          │
└─────────────────────────────────────────────────────────────┘
```

## Real-World Scenario Templates

### Template: The Day in the Life

**Structure:**
```markdown
## A Day in the Life of [Component]

### Morning: [Initial State/Startup]
- System boots, [component] initializes
- [Specific numbers: memory allocated, connections established]

### Midday: [Normal Operation]
- [Typical workload description]
- [Show component interactions under load]
- [Include timing: "at 2:15 PM, ..."]

### Afternoon: [Edge Case/Stress]
- [Something unusual happens]
- [Show how system handles it]

### Evening: [Shutdown/Cleanup]
- [Graceful shutdown process]
- [State persistence, cleanup]
```

### Template: The Request Journey

**Structure:**
```markdown
## The Journey of a [Request Type]

### Origin
- [Where the request starts]
- [Initial data/parameters]

### Waypoints
1. [Component 1]: [What happens, timing]
2. [Component 2]: [What happens, timing]
...

### Destination
- [Final outcome]
- [Response back to origin]

### Total Journey Time
- [Breakdown of time spent at each waypoint]
```

### Template: The Failure Scenario

**Structure:**
```markdown
## When Things Go Wrong: [Failure Type]

### The Setup
- [Normal operating conditions]

### The Failure
- [What breaks and why]
- [Immediate symptoms]

### The Response
- [How system detects failure]
- [Recovery mechanisms triggered]

### The Recovery
- [Steps to restore normal operation]
- [Data integrity checks]

### Lessons Learned
- [What this teaches about the system]
```

## Question Prompts for Different Levels

### Beginner Level
- "What are the main parts of [X]?"
- "What happens first when [X] occurs?"
- "Can you give me a simple example of [X]?"

### Intermediate Level
- "How does [Component A] communicate with [Component B]?"
- "What happens if [Component] fails during [Operation]?"
- "What are the performance tradeoffs in [X]?"

### Advanced Level
- "How does [X] handle concurrent [operations]?"
- "What are the edge cases in [X] that could cause issues?"
- "How would you optimize [X] for [specific scenario]?"
