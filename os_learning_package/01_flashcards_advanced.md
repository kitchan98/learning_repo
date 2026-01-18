# OS Flashcards Advanced: Fill the Gaps

Expand your OS knowledge with these advanced topics! Same format - think first, then flip.

---

## Section 1: OS Types

### Card 1
**Q: What are the main types of operating systems?**

<details>
<summary>Flip Card</summary>

**A:**
| Type | Description | Example |
|------|-------------|---------|
| **Batch OS** | Jobs queued, processed without user interaction | Early mainframes |
| **Time-sharing** | CPU time divided among multiple users | Unix, Linux |
| **Real-time** | Strict timing deadlines | Medical devices, avionics |
| **Distributed** | Multiple machines appear as one system | Google's infrastructure |
| **Embedded** | Dedicated to specific hardware | Router firmware, smart TV |
| **Network OS** | Manages network resources | Windows Server |
| **Mobile OS** | Optimized for mobile devices | Android, iOS |

**Memory trick:** "**B**ig **T**rucks **R**un **D**aily **E**ven **N**ow **M**onday" - Batch, Time-sharing, Real-time, Distributed, Embedded, Network, Mobile
</details>

---

### Card 2
**Q: What's the difference between hard and soft real-time OS?**

<details>
<summary>Flip Card</summary>

**A:**
| Feature | Hard Real-Time | Soft Real-Time |
|---------|---------------|----------------|
| **Deadline** | MUST meet - failure is catastrophic | SHOULD meet - degraded but acceptable |
| **Consequence** | Life/safety risk, system failure | Poor user experience, quality loss |
| **Examples** | Pacemakers, ABS brakes, nuclear reactors | Video streaming, gaming, VoIP |
| **Scheduling** | Deterministic, guaranteed | Best-effort with priorities |

**Key insight:** Hard = "the plane crashes if we miss." Soft = "the video stutters if we miss."

**Memory trick:** Hard = **H**ospital (life-critical). Soft = **S**potify (annoying but survivable).
</details>

---

### Card 3
**Q: What is a distributed operating system?**

<details>
<summary>Flip Card</summary>

**A:** A system where multiple independent computers work together and appear as a single coherent system to users.

**Key properties:**
1. **Transparency:** Users don't see the distribution (location, replication, failure hidden)
2. **Resource sharing:** Access remote resources seamlessly
3. **Fault tolerance:** System continues if some nodes fail
4. **Scalability:** Add more machines to handle load

**Challenges:**
- Network latency and failures
- Clock synchronization
- Consistency vs availability tradeoff (CAP theorem)

**Examples:** Hadoop, Kubernetes clusters, cloud platforms

**Analogy:** One restaurant kitchen with cooks in different buildings - customers just order food, don't know which building made it.
</details>

---

### Card 4
**Q: Batch vs Time-sharing OS?**

<details>
<summary>Flip Card</summary>

**A:**
| Feature | Batch OS | Time-sharing OS |
|---------|----------|-----------------|
| **User interaction** | None during execution | Interactive, immediate |
| **Response time** | Hours to days | Seconds |
| **CPU allocation** | One job at a time | Rapid switching (time slices) |
| **Use case** | Payroll, backups, report generation | Desktop computing, servers |
| **User count** | Single queue of jobs | Multiple simultaneous users |

**Evolution:** Batch (1950s) -> Time-sharing (1960s+) -> Modern (hybrid)

**Batch still used for:** Overnight jobs, big data processing, CI/CD pipelines

**Key insight:** Time-sharing gives the ILLUSION of dedicated machines to many users by switching fast enough that humans don't notice.
</details>

---

### Card 5
**Q: What is an embedded OS?**

<details>
<summary>Flip Card</summary>

**A:** An operating system designed to run on specialized hardware for specific, dedicated functions.

**Characteristics:**
- **Resource-constrained:** Limited RAM, storage, power
- **Single-purpose:** One primary task (not general computing)
- **Real-time capable:** Often needs timing guarantees
- **Minimal footprint:** Stripped-down kernel
- **Reliability:** Must run 24/7 without crashes

**Examples:**
- Microwave, washing machine controllers
- Car ECUs (engine control units)
- Smart watches, IoT devices
- Network routers and switches

**Popular embedded OS:** FreeRTOS, VxWorks, Embedded Linux, QNX

**Memory trick:** Embedded = **E**mbedded in the device, you don't "install" it like Windows.
</details>

---

## Section 2: Threading

### Card 6
**Q: User-level vs Kernel-level threads?**

<details>
<summary>Flip Card</summary>

**A:**
| Feature | User-Level Threads | Kernel-Level Threads |
|---------|-------------------|---------------------|
| **Managed by** | User-space library | OS kernel |
| **OS aware?** | No - OS sees one process | Yes - each thread visible |
| **Context switch** | Fast (no kernel trap) | Slower (requires kernel) |
| **Blocking** | One blocks ALL | One blocks only itself |
| **Multicore** | Cannot use multiple cores | True parallelism possible |
| **Creation cost** | Very cheap | More expensive |

**User-level problem:** If one thread does I/O, entire process blocks!

**Kernel-level advantage:** Scheduler can run threads on different CPUs.

**Modern reality:** Most systems use kernel threads (pthreads on Linux, Windows threads). User-level threads making a comeback as "green threads" for async I/O.
</details>

---

### Card 7
**Q: Explain the Many-to-Many threading model.**

<details>
<summary>Flip Card</summary>

**A:** M user-level threads mapped to N kernel threads (where M >= N).

**Threading models comparison:**
```
Many-to-One     One-to-One      Many-to-Many
[U][U][U]       [U] [U] [U]     [U][U][U][U]
   \|/            |   |   |        \  |  /
   [K]           [K] [K] [K]       [K][K]
```

**Many-to-Many advantages:**
1. Can create unlimited user threads (cheap)
2. True parallelism (multiple kernel threads)
3. If one blocks, others can still run
4. OS can adjust kernel thread count based on load

**Implementations:** Solaris (historical), Go's goroutines (M:N scheduler)

**Tradeoff:** Complex to implement, but combines benefits of both models.

**Memory trick:** "Many users, many kernels, maximum flexibility."
</details>

---

### Card 8
**Q: What is a thread pool and why use it?**

<details>
<summary>Flip Card</summary>

**A:** A collection of pre-created, reusable threads waiting for work.

**Why use it?**
1. **Performance:** Creating threads is expensive. Reuse is cheap.
2. **Resource control:** Limit max threads (prevent resource exhaustion)
3. **Response time:** No thread creation delay when request arrives
4. **Stability:** System won't crash from thread explosion

**How it works:**
```
Request arrives -> Queue -> Worker picks it up -> Executes -> Returns to pool
                    |                                              |
                    +------------ waiting for next job <-----------+
```

**Sizing the pool:**
- CPU-bound work: # threads = # CPU cores
- I/O-bound work: # threads = # cores * (1 + wait_time/compute_time)

**Examples:** Web servers (Tomcat), database connection pools, Java's ExecutorService

**Memory trick:** Thread pool = taxi stand. Taxis wait ready to go, no waiting for a taxi to be "created."
</details>

---

### Card 9
**Q: What is RPC?**

<details>
<summary>Flip Card</summary>

**A:** **Remote Procedure Call** - making a function call that executes on a DIFFERENT machine, but looks like a local call.

**How it works:**
1. Client calls a stub function (looks normal)
2. Stub marshals (packs) parameters into a message
3. Message sent over network
4. Server stub unmarshals and calls real function
5. Result sent back, unmarshaled, returned to client

```
Client              Network              Server
[Code] -> [Stub] ----msg----> [Stub] -> [Code]
   ^                                       |
   +-------------result-------------------+
```

**Challenges:**
- Network failures (timeout, retry)
- Partial failures (did it run or not?)
- Parameter passing (no pointers across machines!)
- Different byte ordering (endianness)

**Examples:** gRPC, REST APIs, Java RMI, CORBA

**Key insight:** RPC hides network complexity but can't hide network FAILURE.
</details>

---

### Card 10
**Q: Green threads vs native threads?**

<details>
<summary>Flip Card</summary>

**A:**
| Feature | Green Threads | Native Threads |
|---------|--------------|----------------|
| **Managed by** | Language runtime/VM | OS kernel |
| **Kernel visibility** | Hidden (user-space) | Visible, schedulable |
| **Memory overhead** | Very small (~KB) | Larger (~MB stack) |
| **Creation speed** | Very fast | Slower |
| **Parallelism** | Limited (often 1 core) | True multicore |
| **Blocking I/O** | Problematic | Handled by OS |

**Green thread implementations:**
- Early Java (before 1.3)
- Go goroutines (hybrid, with runtime scheduler)
- Erlang processes
- Python's greenlet

**Why "green"?** Originally from Java's "Green Team" project.

**Modern trend:** Hybrid approaches - green threads for lightweight concurrency, backed by smaller pool of OS threads (e.g., Go's M:N model).

**When to use green:** Millions of concurrent tasks with mostly async I/O (servers, chat apps).
</details>

---

## Section 3: Synchronization Algorithms

### Card 11
**Q: Explain Peterson's Algorithm.**

<details>
<summary>Flip Card</summary>

**A:** A software solution for mutual exclusion between TWO processes without hardware support.

**The algorithm:**
```c
// Shared variables
bool flag[2] = {false, false};  // Want to enter CS
int turn;                        // Whose turn (tie-breaker)

// Process i wants to enter critical section
flag[i] = true;          // I want in
turn = j;                // But you can go first (polite!)
while (flag[j] && turn == j)
    ;                    // Wait if you want in AND it's your turn
// --- CRITICAL SECTION ---
flag[i] = false;         // I'm done
```

**Why it works:**
1. **Mutual exclusion:** If both want in, `turn` decides (only one value)
2. **Progress:** If other doesn't want in (`flag[j]=false`), I enter
3. **Bounded waiting:** turn alternates, no starvation

**Limitation:** Only works for 2 processes. See Bakery Algorithm for N processes.

**Memory trick:** "Flag up, give turn, wait politely" - be a good citizen!
</details>

---

### Card 12
**Q: What is the Bakery Algorithm?**

<details>
<summary>Flip Card</summary>

**A:** Lamport's solution for mutual exclusion among N processes - like taking a number at a bakery!

**The algorithm:**
```c
// Shared variables
bool choosing[n];     // Currently choosing a number
int number[n];        // My ticket number (0 = not waiting)

// Process i wants critical section
choosing[i] = true;
number[i] = max(number[0..n-1]) + 1;  // Take highest number + 1
choosing[i] = false;

for (j = 0; j < n; j++) {
    while (choosing[j]) ;              // Wait if j is choosing
    while (number[j] != 0 &&
           (number[j], j) < (number[i], i)) ;  // Wait if j has priority
}
// --- CRITICAL SECTION ---
number[i] = 0;  // I'm done
```

**Tie-breaking:** If same number, lower process ID wins (lexicographic comparison).

**Properties:**
- Mutual exclusion guaranteed
- No starvation (bounded waiting)
- Pure software solution - no hardware atomics needed!

**Downside:** O(n) comparisons, not practical for large n. Good for understanding, not production.
</details>

---

### Card 13
**Q: How does Test-and-Set work?**

<details>
<summary>Flip Card</summary>

**A:** An atomic hardware instruction that READS a value and SETS it to true in ONE uninterruptible operation.

**Pseudocode of the instruction:**
```c
bool test_and_set(bool *target) {
    bool old = *target;   // Read current value
    *target = true;       // Set to true
    return old;           // Return what it WAS
    // All above happens ATOMICALLY
}
```

**Using it for a lock:**
```c
bool lock = false;

// Acquire lock
while (test_and_set(&lock))
    ;  // Spin until we get false (meaning it was unlocked)

// --- CRITICAL SECTION ---

lock = false;  // Release
```

**Why it works:** Only the process that finds `lock=false` can proceed. Others see `true` and spin.

**Problems:**
1. **Busy waiting:** Wastes CPU cycles spinning
2. **No fairness:** No guaranteed order of acquisition

**Memory trick:** "Test what it was, Set it locked" - atomic swap.
</details>

---

### Card 14
**Q: Compare-and-Swap vs Test-and-Set?**

<details>
<summary>Flip Card</summary>

**A:**
| Feature | Test-and-Set (TAS) | Compare-and-Swap (CAS) |
|---------|-------------------|------------------------|
| **Operation** | Read, set to TRUE | Read, compare, conditionally set |
| **Flexibility** | Binary only | Any value |
| **Return** | Old value | Success/failure (or old value) |
| **Power** | Less versatile | More versatile |

**CAS pseudocode:**
```c
bool compare_and_swap(int *ptr, int expected, int new_val) {
    if (*ptr == expected) {
        *ptr = new_val;
        return true;   // Swapped!
    }
    return false;      // Value changed, didn't swap
}
```

**Why CAS is more powerful:**
1. Can implement lock-free data structures
2. Optimistic concurrency - assume success, retry on conflict
3. Works with any values, not just booleans

**CAS pattern:**
```c
do {
    old = *value;
    new = compute(old);
} while (!CAS(value, old, new));  // Retry if someone changed it
```

**Real-world:** CAS is the foundation of Java's `AtomicInteger`, lock-free queues, etc.

**Memory trick:** TAS = "forceful." CAS = "polite check first."
</details>

---

## Section 4: Deadlock Advanced

### Card 15
**Q: What is a Resource Allocation Graph?**

<details>
<summary>Flip Card</summary>

**A:** A directed graph showing how processes and resources relate:

**Nodes:**
- **Circles (P):** Processes
- **Rectangles (R):** Resource types (dots inside = instances)

**Edges:**
- **Request edge (P -> R):** Process wants resource
- **Assignment edge (R -> P):** Resource held by process

**Example:**
```
P1 --request--> R1 (2 instances) --held--> P2
 ^                                          |
 +------------request----------------------+
```

**Deadlock detection:**
- If single-instance resources: Cycle = Deadlock!
- If multi-instance resources: Cycle is necessary but NOT sufficient

**Why useful?**
1. Visual representation of system state
2. Algorithms to detect deadlock
3. Helps identify which resources/processes cause problems
</details>

---

### Card 16
**Q: How do you detect deadlock using RAG?**

<details>
<summary>Flip Card</summary>

**A:**

**For single-instance resources:**
Simple: **Cycle = Deadlock!**

Run DFS or cycle-detection algorithm on the graph.

**For multi-instance resources:**
Use the **deadlock detection algorithm** (variant of Banker's):

1. Initialize: `Work = Available`, `Finish[i] = false` for all i
2. Find process Pi where:
   - `Finish[i] == false`
   - `Request[i] <= Work` (can be satisfied)
3. If found:
   - `Work = Work + Allocation[i]` (pretend it finishes, releases resources)
   - `Finish[i] = true`
   - Go to step 2
4. If any `Finish[i] == false`, those processes are deadlocked

**Cycle vs Deadlock in multi-instance:**
```
P1 -> R1 (2 instances) -> P2
P2 -> R2 (1 instance) -> P1
```
This has a cycle but NO deadlock if R1 has a free instance!

**Key insight:** Cycle is necessary for deadlock, but only sufficient when all resources have single instances.
</details>

---

### Card 17
**Q: What is livelock and how does it differ from deadlock?**

<details>
<summary>Flip Card</summary>

**A:**
| Feature | Deadlock | Livelock |
|---------|----------|----------|
| **State** | Blocked, waiting | Active, responding |
| **CPU usage** | Zero | High (wasted work) |
| **Progress** | None | None (but trying!) |
| **Example** | Circular resource wait | Two people in hallway, both dodging same direction |

**Livelock example:**
```
Process A: "Resource busy, I'll back off and retry"
Process B: "Resource busy, I'll back off and retry"
(Both back off, both retry, both find each other, repeat forever)
```

**Real-world livelock:**
- Two Ethernet cards backing off after collision, then retrying simultaneously
- Message routers bouncing packets back and forth

**Prevention:**
1. Add randomness to retry timing
2. Use exponential backoff
3. Assign priorities to break symmetry

**Memory trick:** Deadlock = frozen. Livelock = dancing in place.
</details>

---

### Card 18
**Q: Deadlock recovery strategies?**

<details>
<summary>Flip Card</summary>

**A:** Once deadlock is detected, options to recover:

**1. Process Termination:**
| Approach | Pros | Cons |
|----------|------|------|
| Kill ALL deadlocked | Guaranteed to work | Expensive, loses all work |
| Kill ONE at a time | Minimal killing | Need to re-run detection after each |

**Selection criteria for victim:**
- Process priority
- How long it has run (sunk cost)
- Resources held
- Resources needed to complete
- Is it interactive or batch?

**2. Resource Preemption:**
- Forcibly take resources from a process
- Rollback that process to a safe state (checkpointing)
- Give resources to deadlocked process

**Challenges with preemption:**
- **Victim selection:** Who loses resources?
- **Rollback:** Need checkpoints or restart entirely
- **Starvation:** Same process always picked as victim

**Practical approach:** Most systems just kill processes (simpler) or use timeouts to detect and kill "stuck" processes.

**Memory trick:** "Kill or steal" - terminate processes or preempt resources.
</details>

---

## Section 5: Memory Advanced

### Card 19
**Q: First Fit vs Best Fit vs Worst Fit?**

<details>
<summary>Flip Card</summary>

**A:** Memory allocation strategies for variable-sized partitions:

| Strategy | How it works | Pros | Cons |
|----------|-------------|------|------|
| **First Fit** | Scan from start, use first hole that fits | Fast | Fragments start of memory |
| **Best Fit** | Find smallest hole that fits | Minimizes waste | Slow search, tiny leftover fragments |
| **Worst Fit** | Find largest hole | Leaves bigger remainders | Slow, wastes large holes |
| **Next Fit** | Like First Fit, but start from last position | Distributes holes evenly | Same as First Fit |

**Performance ranking (typically):**
1. First Fit - fastest, good results
2. Best Fit - slow but minimal waste per allocation
3. Worst Fit - usually worst performer

**Example:** Request for 40KB
```
Holes: [100KB] [50KB] [30KB] [80KB]
First Fit: uses 100KB (first >= 40)
Best Fit: uses 50KB (smallest >= 40)
Worst Fit: uses 100KB (largest hole)
```

**Memory trick:** First = Fast. Best = smallest leftover. Worst = biggest leftover.
</details>

---

### Card 20
**Q: What is the Buddy System?**

<details>
<summary>Flip Card</summary>

**A:** A memory allocation scheme that splits and merges blocks of power-of-2 sizes.

**How allocation works:**
1. Start with entire memory as one block (e.g., 1MB)
2. To allocate X bytes, find smallest power of 2 >= X
3. If block is too big, split into two "buddies" (halves)
4. Keep splitting until you have the right size
5. Mark one block as allocated

**Example:** Allocate 70KB from 256KB memory
```
256KB -> split -> [128KB | 128KB]
                     |
                  split -> [64KB | 64KB]
                                   ^
                  Too small! Use 128KB block for 70KB
```

**Deallocation:**
1. Free the block
2. Check if its buddy is also free
3. If yes, merge them (coalesce)
4. Recursively merge with buddy of merged block

**Advantages:**
- Fast allocation (O(log n))
- Fast coalescing
- No external fragmentation (power-of-2 sizes)

**Disadvantage:** Internal fragmentation (70KB request gets 128KB)

**Used in:** Linux kernel memory allocator (for page-level allocations)
</details>

---

### Card 21
**Q: Explain segmentation vs paging.**

<details>
<summary>Flip Card</summary>

**A:**
| Feature | Segmentation | Paging |
|---------|-------------|--------|
| **Division** | Logical (code, data, stack) | Fixed-size physical units |
| **Size** | Variable (each segment differs) | Fixed (e.g., 4KB) |
| **User visible?** | Yes - programmer sees segments | No - transparent |
| **Address** | Segment number + offset | Page number + offset |
| **Fragmentation** | External fragmentation | Internal fragmentation |
| **Sharing** | Natural (share whole segment) | Share at page granularity |

**Segmentation matches programmer's view:**
```
[Code segment] [Data segment] [Stack segment] [Heap segment]
     0-4KB          4KB-8KB       8KB-16KB        16KB-24KB
```

**Paging matches hardware's view:**
```
[Page 0] [Page 1] [Page 2] [Page 3] ... (all same size)
```

**Modern systems (x86):** Support BOTH! Segmented-paged memory.
- First segment table lookup
- Then page table lookup

**Reality:** Modern OSes mostly ignore segmentation (flat model) and use paging exclusively.

**Memory trick:** Segments = logical chunks. Pages = physical chunks.
</details>

---

### Card 22
**Q: What is a slab allocator?**

<details>
<summary>Flip Card</summary>

**A:** A memory allocator optimized for frequent allocation/deallocation of same-sized objects.

**The problem:** Kernel constantly creates/destroys objects like:
- Process descriptors (PCB)
- File descriptors
- Network buffers
All of SAME size within each type!

**Slab structure:**
```
Cache (for one object type, e.g., PCB)
   |
   +-- Slab 1: [obj][obj][obj][obj] (full)
   +-- Slab 2: [obj][  ][obj][  ] (partial - allocate from here!)
   +-- Slab 3: [  ][  ][  ][  ] (empty)
```

**Benefits:**
1. **No fragmentation:** Objects fit exactly
2. **Fast allocation:** Grab pre-made object from partial slab
3. **Cache coloring:** Distribute objects to avoid cache conflicts
4. **Reuse:** Freed objects stay initialized (faster realloc)

**Used in:** Linux kernel (SLAB, SLUB, SLOB allocators)

**Memory trick:** Slab = **S**ame-sized **L**ots **A**llocated in **B**ulk
</details>

---

### Card 23
**Q: What causes external fragmentation?**

<details>
<summary>Flip Card</summary>

**A:** **External fragmentation** = enough total free memory, but it's scattered in non-contiguous chunks.

**Cause:** Variable-size allocation and deallocation over time.

**Example scenario:**
```
Initial:  [100KB free                              ]
Alloc A:  [A-30KB][70KB free                       ]
Alloc B:  [A-30KB][B-40KB][30KB free               ]
Free A:   [30KB  ][B-40KB][30KB free               ]
Request 50KB: FAILS! Total 60KB free but largest hole = 30KB
```

**Contributing factors:**
1. Variable request sizes
2. Random order of alloc/dealloc
3. First-fit/best-fit strategies that leave small holes
4. Long-lived allocations fragmenting the space

**Solutions:**
| Solution | How it helps |
|----------|-------------|
| **Compaction** | Move allocations to create one big free block |
| **Paging** | Eliminates it! Non-contiguous allocation OK |
| **Buddy system** | Power-of-2 sizes reduce fragmentation |
| **Memory pools** | Fixed-size blocks for common objects |

**Memory trick:** External = Outside the allocated blocks (holes between).
</details>

---

## Section 6: File Systems Advanced

### Card 24
**Q: Compare contiguous, linked, and indexed file allocation.**

<details>
<summary>Flip Card</summary>

**A:**
| Method | How it works | Pros | Cons |
|--------|-------------|------|------|
| **Contiguous** | File in consecutive blocks | Fast sequential & random access | External fragmentation, can't grow |
| **Linked** | Each block points to next | No fragmentation, easy growth | Slow random access, extra pointer space |
| **Indexed** | Index block holds all pointers | Fast random access, no fragmentation | Index block overhead |

**Visual:**
```
Contiguous:  [1][2][3][4][5]  (blocks 1-5 in a row)

Linked:      [1]->-[5]->-[2]->-[8]->-[3]->NULL

Indexed:     Index block: [1,5,2,8,3]
             Data blocks: scattered anywhere
```

**Unix inode = hybrid indexed:**
- Direct pointers (12 blocks)
- Single indirect (pointer to block of pointers)
- Double indirect
- Triple indirect

**This allows:** Small files = fast (direct). Large files = still possible (indirect).

**Modern choice:** Extent-based (contiguous chunks + linked list of extents). Used in ext4, NTFS, HFS+.
</details>

---

### Card 25
**Q: What are the different directory structures?**

<details>
<summary>Flip Card</summary>

**A:**
| Structure | Description | Pros | Cons |
|-----------|-------------|------|------|
| **Single-level** | One directory for all files | Simple | Name collisions, no organization |
| **Two-level** | One directory per user | User isolation | Limited grouping within user |
| **Tree** | Hierarchical directories | Organization, grouping | More complex, longer paths |
| **Acyclic graph** | Tree + shared files/dirs (links) | Sharing, multiple paths | Complexity (dangling pointers on delete) |
| **General graph** | Allows cycles | Maximum flexibility | Garbage collection needed, infinite loops |

**Visual:**
```
Single-level:     /file1  /file2  /file3

Two-level:        /user1/file1  /user2/file1

Tree:             /home/user1/docs/file1

Acyclic graph:    /home/user1/file1
                  /shared/file1      (both point to same inode)
```

**Unix/Linux:** Acyclic graph (hard links, symbolic links)

**Acyclic enforcement:** Don't allow hard links to directories (only root can, with restrictions).

**Memory trick:** Evolution = Simple -> Tree -> Graph (increasing complexity and power)
</details>

---

### Card 26
**Q: How does free space management work?**

<details>
<summary>Flip Card</summary>

**A:** Tracking which disk blocks are available for allocation.

**Methods:**

**1. Bit Vector (Bitmap):**
```
Block:  0 1 2 3 4 5 6 7
Bitmap: 1 1 0 1 1 0 0 1   (1=allocated, 0=free)
```
- One bit per block
- Fast to find contiguous free blocks
- Space: 1 bit/block (1GB disk with 4KB blocks = 32KB bitmap)

**2. Linked List:**
```
Free list head -> block 2 -> block 5 -> block 6 -> NULL
```
- No extra space (use free blocks to store pointers)
- Slow to find contiguous blocks

**3. Grouping:**
- First free block contains addresses of n-1 free blocks + pointer to next group
- More efficient than simple linked list

**4. Counting:**
- Store (starting block, count) pairs for contiguous free regions
- Very efficient when blocks tend to be contiguous

**Modern file systems (ext4):** Use bitmap + extent trees for efficiency.

**Memory trick:** Bitmap = most common (fast, reasonable space).
</details>

---

### Card 27
**Q: What is spooling?**

<details>
<summary>Flip Card</summary>

**A:** **S**imultaneous **P**eripheral **O**perations **O**n-**L**ine

Spooling = using disk as a buffer between a process and a slow I/O device.

**Classic example: Print spooling**
```
Process 1 ---> [Print queue on disk] ---> Printer (slow)
Process 2 -----^
Process 3 -----^

Processes don't wait for printer - they queue jobs and continue!
```

**Why spooling?**
1. **Speed mismatch:** Disk is faster than printer
2. **Sharing:** Multiple processes can "use" printer simultaneously
3. **No waiting:** Process completes immediately after queueing
4. **Buffering:** Jobs stored if device is busy

**Where spooling is used:**
- Print queues
- Email (mail spool)
- Batch job submission
- Fax queues

**Key insight:** Converts a "dedicated device" into a "shared resource" via queuing.

**Memory trick:** Spool = Spit out to disk, Print Out when it's time, On-Line always accepting.
</details>

---

### Card 28
**Q: Single vs double buffering?**

<details>
<summary>Flip Card</summary>

**A:** Strategies for buffering I/O between processes and devices.

**Single buffering:**
```
Device -> [Buffer] -> Process

Time: |--Read to buffer--|--Process reads buffer--|--Read to buffer--|
       Device working      Device IDLE              Device working
```
Device and process take turns - one is always idle!

**Double buffering:**
```
Device -> [Buffer A] -> Process
Device -> [Buffer B] (simultaneously)

Time: |--Read to A--|--Read to B--|--Read to A--|
      |--Process B--|--Process A--|--Process B--|
       Overlap!      Overlap!      Overlap!
```

**Advantages of double buffering:**
1. Device and process work **simultaneously**
2. Higher throughput
3. Smoother data flow

**Triple/multiple buffering:** Used in graphics (GPU rendering) for even smoother display.

**Example - video playback:**
- Single buffer: Video stutters while loading next frame
- Double buffer: Next frame loads while current plays

**Trade-off:** More buffers = more memory, more latency, but smoother throughput.

**Memory trick:** Double = Device and Data consumer work in parallel.
</details>

---

## Section 7: Miscellaneous

### Card 29
**Q: Dispatcher vs Scheduler?**

<details>
<summary>Flip Card</summary>

**A:**
| Component | What it does | When |
|-----------|-------------|------|
| **Scheduler** | DECIDES which process runs next | Policy decision |
| **Dispatcher** | EXECUTES the switch to that process | Mechanism |

**Scheduler's job:**
- Look at ready queue
- Apply scheduling algorithm (FCFS, SJF, RR, etc.)
- Choose next process to run

**Dispatcher's job:**
1. Context switch (save old, load new)
2. Switch to user mode
3. Jump to correct location in user program

**Analogy:**
- Scheduler = manager deciding who gets the meeting room
- Dispatcher = secretary actually booking the room and setting it up

**Dispatch latency:** Time dispatcher takes to stop one process and start another. Should be FAST (microseconds).

**Memory trick:** Scheduler **S**elects, Dispatcher **D**oes the switch.
</details>

---

### Card 30
**Q: What happens during the boot process?**

<details>
<summary>Flip Card</summary>

**A:** The journey from power-on to running OS:

**1. Power on -> BIOS/UEFI (firmware)**
- POST (Power-On Self Test) - check hardware
- Initialize devices
- Find boot device

**2. Bootloader (e.g., GRUB)**
- Loaded from boot sector (MBR) or EFI partition
- Presents OS selection menu
- Loads kernel into memory

**3. Kernel initialization**
- Sets up memory management
- Initializes device drivers
- Creates initial process (PID 0 or 1)
- Mounts root filesystem

**4. Init system (systemd, init)**
- First user-space process (PID 1)
- Starts system services
- Reaches target runlevel

**5. Login prompt / GUI**
- System ready for user

**Key boot files (Linux):**
- `/boot/vmlinuz` - kernel
- `/boot/initrd` - initial ramdisk
- `/etc/fstab` - filesystem mount points

**Memory trick:** **B**IOS -> **B**ootloader -> **K**ernel -> **I**nit -> **L**ogin (BBKIL)
</details>

---

### Card 31
**Q: What is dispatch latency?**

<details>
<summary>Flip Card</summary>

**A:** The time between:
- The moment scheduler decides to switch to process X
- The moment process X actually starts running

**Components of dispatch latency:**
```
Scheduler decision
       |
       v
    [Conflict phase]  - time to handle interrupts, preempt current process
       |
       v
    [Dispatch phase]  - actual context switch + mode switch
       |
       v
Process X running
```

**Conflict phase includes:**
1. Completing current kernel operations
2. Releasing locks held by kernel
3. Preempting the current process

**Why it matters:**
- Critical for real-time systems (hard deadlines)
- Lower is better for responsiveness
- Measured in microseconds (good) to milliseconds (bad)

**Reducing dispatch latency:**
1. Preemptible kernel (Linux PREEMPT)
2. Minimize time spent with interrupts disabled
3. Efficient context switch code

**Real-time OS goal:** Bounded, predictable dispatch latency.

**Memory trick:** Latency = "late to the party" - how long until the chosen process actually runs.
</details>

---

### Card 32
**Q: Overlays in memory management?**

<details>
<summary>Flip Card</summary>

**A:** A technique to run programs larger than physical memory (before virtual memory existed).

**How it works:**
```
Memory: [OS | Overlay area (fixed) | Common routines]

Program too big? Split into overlays:
- Overlay 1: initialization code
- Overlay 2: main processing
- Overlay 3: cleanup code

Only load the overlay you currently need!
```

**Overlay driver:**
- Programmer specifies which parts can overlay each other
- When code needs different overlay, old one is swapped out from disk
- Common routines (always needed) stay resident

**Example structure:**
```c
// Overlay specification
overlay 0: init_code.o     // Loaded first
overlay 1: process_a.o     // Loaded when needed
           process_b.o     // Replaces process_a
overlay 2: cleanup.o       // Loaded at end
resident: common.o, utils.o // Always in memory
```

**Pros:**
- Allowed running large programs on small memory

**Cons:**
- Programmer must design overlay structure (complex!)
- Manual memory management

**Historical note:** Used in early DOS/Windows (pre-386). Made obsolete by virtual memory.

**Memory trick:** Overlay = layer programs on TOP of each other in same memory space.
</details>

---

## How to Use These Flashcards

1. **Study in order:** Build on concepts from the basic flashcards first
2. **Draw diagrams:** Many advanced topics benefit from visualization (RAG, buddy system, etc.)
3. **Implement:** Try coding Peterson's algorithm or a thread pool to truly understand
4. **Connect concepts:** How does the slab allocator relate to the buddy system?

---

*These advanced topics fill gaps commonly tested in technical interviews and systems courses!*
