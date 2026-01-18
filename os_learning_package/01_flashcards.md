# OS Flashcards: Test Yourself

Flip the mental card - read the question, think of your answer, then check below!

---

## Section 1: The Basics

### Card 1
**Q: What's the difference between a program and a process?**

<details>
<summary>Flip Card</summary>

**A:** A **program** is dead code sitting on disk (like a recipe book). A **process** is that program *alive and running* in memory (like actually cooking the recipe). One program can spawn multiple processes.

**Memory trick:** Program = Potential, Process = In Progress
</details>

---

### Card 2
**Q: What happens during a context switch?**

<details>
<summary>Flip Card</summary>

**A:** The OS saves the current process's state (registers, PC, stack pointer) to its PCB (Process Control Block), then loads the saved state of the next process. It's like a chef putting down one dish mid-prep, writing notes on where they stopped, and picking up another dish.

**Cost:** Context switches are expensive! That's why too many = slow system.
</details>

---

### Card 3
**Q: User mode vs Kernel mode - why bother?**

<details>
<summary>Flip Card</summary>

**A:** **Protection!**
- **User mode:** Restricted access. Your buggy app can't crash the whole system.
- **Kernel mode:** Full hardware access. Only the OS runs here.

A system call is how user programs *politely ask* the kernel to do privileged operations.

**Analogy:** User mode = customer at bank counter. Kernel mode = employee behind the vault.
</details>

---

### Card 4
**Q: What's a system call? Give 3 examples.**

<details>
<summary>Flip Card</summary>

**A:** A system call is the API between user programs and the kernel. Your program *traps* into kernel mode to request services.

**Examples:**
1. `fork()` - create a new process
2. `read()`/`write()` - file I/O
3. `exec()` - replace current process with new program
4. `malloc()` eventually calls `brk()`/`mmap()` for memory

**The flow:** User code → trap → kernel handles → return to user
</details>

---

### Card 5
**Q: What are the 5 states of a process?**

<details>
<summary>Flip Card</summary>

**A:**
```
    New → Ready ←→ Running → Terminated
              ↓        ↑
           Waiting ────┘
```

1. **New:** Being created
2. **Ready:** Waiting for CPU
3. **Running:** Executing on CPU
4. **Waiting/Blocked:** Waiting for I/O or event
5. **Terminated:** Done, cleaning up

**Key insight:** Only ONE process per CPU core can be "Running" at a time!
</details>

---

## Section 2: Process Scheduling

### Card 6
**Q: What's the difference between preemptive and non-preemptive scheduling?**

<details>
<summary>Flip Card</summary>

**A:**
- **Non-preemptive:** Once a process gets the CPU, it keeps it until it voluntarily gives up (blocks or finishes). Polite but can hog resources.
- **Preemptive:** OS can *forcibly* take the CPU away (via timer interrupt). Fairer but more context switches.

**Modern systems:** Almost always preemptive (you don't want one frozen app to freeze everything!)
</details>

---

### Card 7
**Q: Explain convoy effect in FCFS scheduling.**

<details>
<summary>Flip Card</summary>

**A:** When a long CPU-burst process is ahead in the queue, all shorter processes pile up behind it like cars behind a slow truck on a one-lane road.

**Example:** Process A (100ms) arrives at t=0, B (2ms) and C (2ms) arrive at t=1.
- B and C wait 99ms just for their 2ms of work!
- Average waiting time explodes.

**Fix:** Use SJF or Round Robin instead.
</details>

---

### Card 8
**Q: SJF is optimal for average waiting time. Why don't we always use it?**

<details>
<summary>Flip Card</summary>

**A:** Two problems:

1. **We can't predict the future!** How do you know how long a process will run? (Answer: estimate from past behavior, but it's a guess)

2. **Starvation:** Long processes may NEVER run if short ones keep arriving.

**Fix for starvation:** Aging - gradually increase priority of waiting processes.
</details>

---

### Card 9
**Q: What's a good time quantum for Round Robin?**

<details>
<summary>Flip Card</summary>

**A:** **Goldilocks zone:**
- **Too small (1ms):** Too much context switch overhead. CPU spends more time switching than working!
- **Too large (∞):** Degrades to FCFS. No fairness.
- **Just right:** Usually 10-100ms. Rule of thumb: 80% of CPU bursts should be shorter than the quantum.

**The tradeoff:** Response time vs throughput
</details>

---

### Card 10
**Q: What metrics do we use to evaluate schedulers?**

<details>
<summary>Flip Card</summary>

**A:**
| Metric | What it measures |
|--------|-----------------|
| **CPU Utilization** | % time CPU is busy (want high) |
| **Throughput** | Processes completed per time unit |
| **Turnaround Time** | Total time from arrival to completion |
| **Waiting Time** | Time spent in ready queue |
| **Response Time** | Time from arrival to first response |

**Tricky:** Optimizing one often hurts another!
</details>

---

## Section 3: Synchronization

### Card 11
**Q: What is a race condition? Give a real example.**

<details>
<summary>Flip Card</summary>

**A:** When the outcome depends on the *timing* of uncontrollable events (like which thread runs first).

**Classic example:** Two threads incrementing a counter:
```
counter = 0
Thread 1: temp = counter (0)
Thread 2: temp = counter (0)
Thread 1: counter = temp + 1 (1)
Thread 2: counter = temp + 1 (1)
// Counter is 1, should be 2!
```

**Fix:** Mutual exclusion around critical sections.
</details>

---

### Card 12
**Q: Mutex vs Semaphore - when to use which?**

<details>
<summary>Flip Card</summary>

**A:**
| Feature | Mutex | Semaphore |
|---------|-------|-----------|
| Value | Binary (0 or 1) | Integer (0 to N) |
| Ownership | Yes - only locker can unlock | No - anyone can signal |
| Use case | Protecting ONE resource | Limiting access to N resources |

**Examples:**
- Mutex: One thread editing a file
- Semaphore(5): Connection pool with 5 connections
- Semaphore(1): Called a "binary semaphore" - similar to mutex

**Remember:** Mutex = **Mut**ual **Ex**clusion for ONE
</details>

---

### Card 13
**Q: What are the 3 requirements for a critical section solution?**

<details>
<summary>Flip Card</summary>

**A:**
1. **Mutual Exclusion:** Only one process in critical section at a time
2. **Progress:** If no one's in the CS and someone wants in, they must be able to enter (no deadlock at the door)
3. **Bounded Waiting:** A process can't wait forever (no starvation)

**Mnemonic:** "**M**y **P**izza **B**ox" - Mutual, Progress, Bounded
</details>

---

### Card 14
**Q: Explain the Producer-Consumer problem in one sentence.**

<details>
<summary>Flip Card</summary>

**A:** Producer creates items into a bounded buffer, Consumer removes them - but producer must wait if buffer is full, and consumer must wait if buffer is empty.

**Solution skeleton:**
```
Semaphore empty = N   // N empty slots
Semaphore full = 0    // 0 full slots
Mutex lock           // protect buffer access

Producer:            Consumer:
  wait(empty)          wait(full)
  wait(lock)           wait(lock)
  add item             remove item
  signal(lock)         signal(lock)
  signal(full)         signal(empty)
```
</details>

---

### Card 15
**Q: Why do the Dining Philosophers deadlock?**

<details>
<summary>Flip Card</summary>

**A:** 5 philosophers, 5 forks. Each needs 2 forks to eat. If everyone picks up their LEFT fork simultaneously, everyone waits for their RIGHT fork forever.

**Circular wait!**

**Solutions:**
1. Number the forks - always pick up lower-numbered first
2. Allow only 4 philosophers at table at once
3. Make one philosopher pick up RIGHT first (breaks symmetry)
4. Use a waiter (central arbitrator)
</details>

---

## Section 4: Deadlock

### Card 16
**Q: Name the 4 conditions for deadlock (and how to break each).**

<details>
<summary>Flip Card</summary>

**A:**
| Condition | Break it by... |
|-----------|----------------|
| **Mutual Exclusion** | Make resources shareable (often impossible) |
| **Hold and Wait** | Request ALL resources at once |
| **No Preemption** | Allow OS to forcibly take resources |
| **Circular Wait** | Order resources, always request in order |

**Mnemonic:** "**M**y **H**ead **N**eeds **C**offee"

**Reality:** Usually we break Circular Wait (easiest to implement)
</details>

---

### Card 17
**Q: Explain Banker's Algorithm in plain English.**

<details>
<summary>Flip Card</summary>

**A:** The OS acts like a conservative banker. Before granting a resource request:

1. **Pretend** to grant it
2. Check if system is still in a **safe state** (meaning: there exists SOME order to finish all processes)
3. If safe → grant. If not → make process wait.

**Safe state:** We can guarantee no deadlock
**Unsafe state:** Deadlock is *possible* (not guaranteed, but risky)

**Downside:** Expensive to compute, need to know max demands upfront
</details>

---

### Card 18
**Q: What's the difference between deadlock prevention vs avoidance vs detection?**

<details>
<summary>Flip Card</summary>

**A:**
| Strategy | When | How | Cost |
|----------|------|-----|------|
| **Prevention** | Design time | Ensure one of 4 conditions can NEVER hold | Low resource utilization |
| **Avoidance** | Runtime | Check before granting (Banker's) | Computation overhead |
| **Detection** | Runtime | Let deadlock happen, detect & recover | Recovery is painful |

**Most systems:** Use timeout-based detection. If a process waits too long, assume deadlock and kill something.
</details>

---

## Section 5: Memory Management

### Card 19
**Q: Internal vs External fragmentation?**

<details>
<summary>Flip Card</summary>

**A:**
- **Internal:** Wasted space *inside* allocated blocks. You asked for 10 bytes, got a 16-byte block, 6 bytes wasted.

- **External:** Wasted space *between* allocated blocks. Enough total free space, but it's scattered - can't fit a large request.

**Fixes:**
- Internal → Smaller allocation units (but more overhead)
- External → Compaction or Paging
</details>

---

### Card 20
**Q: Why is paging a big deal?**

<details>
<summary>Flip Card</summary>

**A:** Paging eliminates external fragmentation!

**How:** Divide physical memory into fixed-size **frames**, process memory into same-size **pages**. Any page can go in any frame!

**Tradeoff:** Need a page table per process, and memory access now requires two lookups (page table + actual data). Solution: TLB cache!

**Page size:** Usually 4KB. Smaller = less internal frag, more table entries. Larger = opposite.
</details>

---

### Card 21
**Q: What's the TLB and why is it critical?**

<details>
<summary>Flip Card</summary>

**A:** **Translation Lookaside Buffer** - a fast cache for page table entries.

**Without TLB:** Every memory access needs:
1. Access page table (in memory)
2. Access actual data (in memory)
= 2x memory accesses = slow!

**With TLB:** If hit, get physical address instantly (no page table lookup).

**TLB hit rate of 99%** is typical. That's why paging is practical!
</details>

---

### Card 22
**Q: What causes a page fault? What happens?**

<details>
<summary>Flip Card</summary>

**A:** Page fault = requested page is NOT in physical memory.

**Steps:**
1. CPU tries to access page, finds "not present" bit
2. Trap to OS
3. OS finds page on disk (swap space)
4. OS loads page into free frame (may need to evict another page)
5. Update page table
6. Restart the instruction

**Cost:** HUGE. Disk access is ~1,000,000x slower than memory!
</details>

---

### Card 23
**Q: Explain thrashing.**

<details>
<summary>Flip Card</summary>

**A:** When a system spends more time swapping pages than doing actual work.

**Cause:** Too many processes, not enough physical memory. Each process steals pages from others, causing cascading page faults.

**Symptoms:** CPU utilization drops while disk goes crazy.

**Fixes:**
1. Reduce degree of multiprogramming (suspend some processes)
2. Add more RAM
3. Use working set model to estimate memory needs
</details>

---

### Card 24
**Q: LRU vs FIFO for page replacement - which is better?**

<details>
<summary>Flip Card</summary>

**A:** **LRU (Least Recently Used)** is usually better.

**FIFO problem:** Belady's Anomaly - adding more frames can *increase* page faults! (Counterintuitive and bad)

**LRU intuition:** Recently used pages are likely to be used again soon. Evict what's been untouched longest.

**Catch:** True LRU is expensive to implement (need timestamps). Most systems use approximations (clock algorithm, second chance).
</details>

---

## Section 6: File Systems & Disk

### Card 25
**Q: Why do we need file systems?**

<details>
<summary>Flip Card</summary>

**A:** Disk is just a giant array of blocks. File system provides:

1. **Abstraction:** Files and directories instead of raw blocks
2. **Organization:** Track which blocks belong to which files
3. **Naming:** Human-readable names → block locations
4. **Protection:** Permissions, access control
5. **Reliability:** Handle crashes, maintain consistency

**Analogy:** Disk = warehouse full of boxes. File system = inventory system telling you what's in each box.
</details>

---

### Card 26
**Q: Explain inodes in Unix file systems.**

<details>
<summary>Flip Card</summary>

**A:** An **inode** is a data structure containing everything about a file EXCEPT its name and data:

- File size
- Owner, permissions
- Timestamps
- Pointers to data blocks

**Key insight:** File names live in directories (which map name → inode number). That's why hard links work - multiple names can point to same inode!

**Inode number** = file's unique ID on that filesystem.
</details>

---

### Card 27
**Q: Why is SSTF disk scheduling not always best?**

<details>
<summary>Flip Card</summary>

**A:** **SSTF (Shortest Seek Time First):** Always service the closest request.

**Problem:** Starvation! If requests keep arriving near the head, outer tracks never get served.

**Example:** Head at track 50, requests for 45, 48, 52. New request arrives for 49 before we serve 45. Then another for 51... track 45 waits forever!

**Fix:** SCAN (elevator) - go one direction until the end, then reverse. Fair but predictable.
</details>

---

### Card 28
**Q: What's journaling in file systems?**

<details>
<summary>Flip Card</summary>

**A:** A crash-recovery technique. Before modifying data, write a **log entry** (the "journal") describing what you're about to do.

**Crash scenarios:**
- Crash before journal write → nothing happened, consistent
- Crash after journal, before actual write → replay journal on reboot
- Crash after actual write → all good

**Examples:** ext4, NTFS, HFS+ all use journaling.

**Tradeoff:** Extra writes, but MUCH faster recovery than checking entire disk (fsck).
</details>

---

## Bonus: Quick Fire Round

### Card 29
**Q: Thread vs Process?**

<details>
<summary>Flip Card</summary>

| Process | Thread |
|---------|--------|
| Own address space | Shared address space |
| Heavy to create | Light to create |
| Communicate via IPC | Share memory directly |
| Crash is isolated | One crash kills all |

**Remember:** Threads = lightweight processes sharing memory
</details>

---

### Card 30
**Q: What's a zombie process?**

<details>
<summary>Flip Card</summary>

**A:** A process that has finished executing but still has an entry in the process table (holding its exit status).

**Why?** Parent hasn't called `wait()` to collect the exit status yet.

**Problem:** Too many zombies = process table full = can't create new processes!

**Fix:** Parent must `wait()` on children, or use `SIGCHLD` handler.
</details>

---

### Card 31
**Q: What's the difference between logical and physical address?**

<details>
<summary>Flip Card</summary>

**A:**
- **Logical/Virtual address:** What the process sees (starts at 0)
- **Physical address:** Actual location in RAM

**MMU (Memory Management Unit)** translates logical → physical at runtime.

**Why?** Each process thinks it has the whole address space to itself. Isolation and simplicity!
</details>

---

### Card 32
**Q: What's DMA and why is it important?**

<details>
<summary>Flip Card</summary>

**A:** **Direct Memory Access** - hardware that transfers data between devices and memory WITHOUT CPU involvement.

**Without DMA:** CPU copies data byte-by-byte. Busy and wasted.

**With DMA:**
1. CPU sets up transfer (source, dest, size)
2. DMA controller handles it
3. CPU gets interrupt when done
4. CPU did useful work in the meantime!

**Used for:** Disk I/O, network cards, graphics
</details>

---

## How to Use These Flashcards

1. **First pass:** Go through all cards, mark the ones you got wrong
2. **Spaced repetition:** Review wrong cards after 1 day, 3 days, 1 week
3. **Teach someone:** Explain each concept out loud
4. **Connect:** How does each concept relate to others?

---

*Next up: Coding challenges to make these concepts concrete!*
