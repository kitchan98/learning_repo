# OS Interview Prep: Top Questions & Killer Answers

From FAANG to startups, these are the OS questions that keep coming up. Each answer includes what interviewers *actually* want to hear.

---

## Level 1: The Warm-Up (Entry-Level)

### Q1: What is an operating system?
**What they want:** Can you explain technical concepts simply?

**Killer Answer:**
> An OS is the software layer between hardware and applications. It has three main jobs:
> 1. **Resource manager** - allocates CPU, memory, disk fairly among processes
> 2. **Abstraction provider** - hides hardware complexity (you call `read()`, not "move disk head to sector 42")
> 3. **Protection enforcer** - prevents processes from interfering with each other
>
> The core is the **kernel**, which runs in privileged mode with direct hardware access.

**Follow-up they might ask:** *"What's the difference between monolithic and microkernel?"*

---

### Q2: Process vs Thread - what's the difference?
**What they want:** Understanding of fundamental concurrency concepts

**Killer Answer:**
> | Aspect | Process | Thread |
> |--------|---------|--------|
> | **Memory** | Own address space | Share address space |
> | **Creation** | Heavy (fork+exec) | Light (just new stack) |
> | **Communication** | IPC (pipes, sockets) | Shared memory (direct) |
> | **Crash impact** | Isolated | Takes down all threads |
>
> **When to use which:**
> - Threads: Need shared state, same program (web server worker threads)
> - Processes: Need isolation, different programs (Chrome tabs used to be processes)
>
> **Key insight:** Threads are cheap but dangerous (shared memory = race conditions). Processes are safe but expensive.

---

### Q3: Explain context switching
**What they want:** Understanding of what happens under the hood

**Killer Answer:**
> A context switch is when the CPU switches from executing one process to another. Steps:
>
> 1. **Save state** of current process to its PCB (Process Control Block):
>    - CPU registers, program counter, stack pointer
>    - Memory management info (page table base register)
>
> 2. **Select next process** via scheduler
>
> 3. **Restore state** of new process from its PCB
>
> 4. **Flush TLB** (or use ASID to avoid this)
>
> **Why it matters:** Context switches are expensive! Each one costs:
> - Direct: ~1-10 microseconds of CPU time
> - Indirect: Cache pollution, TLB misses
>
> **Real-world impact:** That's why Node.js single-threaded model can outperform multi-threaded servers for I/O-bound workloads - fewer context switches.

---

### Q4: What is a system call?
**What they want:** Understanding of the user/kernel boundary

**Killer Answer:**
> A system call is the **controlled entry point** into the kernel. When a program needs OS services (file I/O, networking, memory allocation), it makes a system call.
>
> **The flow:**
> ```
> User code calls read()
>     ↓
> C library function (wrapper)
>     ↓
> TRAP instruction (mode switch to kernel)
>     ↓
> Kernel handles request
>     ↓
> Return to user mode
> ```
>
> **Common categories:**
> - Process: `fork()`, `exec()`, `exit()`, `wait()`
> - File: `open()`, `read()`, `write()`, `close()`
> - Memory: `mmap()`, `brk()`
> - IPC: `pipe()`, `shmget()`, signals
>
> **Why not just call kernel functions directly?** Security! The trap ensures kernel validates the request and the user can't just jump to arbitrary kernel code.

---

## Level 2: Process Scheduling (Mid-Level)

### Q5: Compare FCFS, SJF, Round Robin, and Priority scheduling
**What they want:** Can you analyze tradeoffs?

**Killer Answer:**

> | Algorithm | Pros | Cons | Best For |
> |-----------|------|------|----------|
> | **FCFS** | Simple, fair | Convoy effect | Batch systems |
> | **SJF** | Optimal avg wait | Starvation, need to predict | When burst times known |
> | **Round Robin** | Good response time, fair | Context switch overhead | Interactive/time-sharing |
> | **Priority** | Important tasks first | Starvation | Real-time systems |
>
> **The key insight:** There's no "best" algorithm. It depends on your goals:
> - Minimize average wait time? → SJF
> - Fairness and responsiveness? → Round Robin
> - Meet deadlines? → Priority or EDF
>
> **Real-world:** Modern schedulers are hybrid. Linux CFS uses a red-black tree to achieve O(log n) scheduling with fairness guarantees.

---

### Q6: What is starvation and how do you prevent it?
**What they want:** Can you identify and solve problems?

**Killer Answer:**
> **Starvation:** A process waits indefinitely because other processes keep jumping ahead.
>
> **Where it happens:**
> - SJF: Long jobs wait forever if short jobs keep arriving
> - Priority: Low-priority processes never run
> - SSTF disk scheduling: Outer tracks starve
>
> **Solutions:**
> 1. **Aging**: Gradually increase priority of waiting processes
>    - Example: Every 1 second waiting, decrease priority number by 1
>
> 2. **Fair share scheduling**: Guarantee each user/group gets their share
>
> 3. **Round Robin component**: Even priority schedulers use RR within priority levels
>
> **Interview tip:** Always mention aging - it's the classic answer interviewers expect.

---

### Q7: Explain the difference between preemptive and non-preemptive scheduling
**What they want:** Understanding of scheduler behavior

**Killer Answer:**
> **Non-preemptive (Cooperative):**
> - Process keeps CPU until it voluntarily releases (blocks on I/O, terminates)
> - Simpler to implement, no race conditions on kernel data structures
> - Problem: One process can hog the CPU (or hang the system)
> - Example: Windows 3.1, early Mac OS
>
> **Preemptive:**
> - OS can forcibly take CPU away (timer interrupt)
> - Better responsiveness, fairness
> - More complex: need to handle interruption at any point
> - Example: All modern OSes
>
> **The key mechanism:** Timer interrupt. Hardware generates interrupt every ~10ms, OS regains control and can schedule another process.
>
> **Scheduling decision points (preemptive):**
> 1. Process switches from running to waiting
> 2. Process switches from running to ready
> 3. Process switches from waiting to ready
> 4. Process terminates

---

## Level 3: Synchronization & Deadlock (Senior-Level)

### Q8: What is a race condition? Give a real-world example and fix.
**What they want:** Practical understanding, not just theory

**Killer Answer:**
> **Race condition:** When the outcome depends on the non-deterministic ordering of events.
>
> **Real-world example - Bank transfer:**
> ```python
> # Thread 1: Transfer $100 from A to B
> balance_A = get_balance(A)  # 1000
> balance_A -= 100
> set_balance(A, balance_A)   # 900
>
> # Thread 2: Transfer $50 from A to C (runs between reads)
> balance_A = get_balance(A)  # Still sees 1000!
> balance_A -= 50
> set_balance(A, balance_A)   # 950
>
> # Result: A has $950, but should have $850!
> ```
>
> **Fix:**
> ```python
> with lock:
>     balance_A = get_balance(A)
>     balance_A -= amount
>     set_balance(A, balance_A)
> ```
>
> **Key insight:** Race conditions are insidious because they don't always happen. Code can run correctly 999 times, then fail on the 1000th due to unlucky timing.

---

### Q9: Explain mutex, semaphore, and monitor. When to use each?
**What they want:** Deep understanding of synchronization primitives

**Killer Answer:**

> **Mutex (Mutual Exclusion Lock):**
> - Binary: locked or unlocked
> - **Ownership**: Only the thread that locked can unlock
> - Use case: Protecting a single shared resource
> - Example: One thread writing to a log file
>
> **Semaphore:**
> - Counting: integer value, not just 0/1
> - **No ownership**: Any thread can signal
> - Use case: Limiting concurrent access to N resources
> - Example: Connection pool with 10 connections
>
> **Monitor:**
> - High-level construct: mutex + condition variables
> - Encapsulates data and synchronization together
> - Use case: Complex synchronization with wait/signal
> - Example: Java's `synchronized` blocks
>
> **Decision tree:**
> - Protecting one resource? → Mutex
> - Counting resources? → Semaphore
> - Need wait/notify pattern? → Condition variable (or monitor)
> - In Java? → Use `synchronized` + `wait()`/`notify()`
> - In Go? → Use channels (CSP model)

---

### Q10: What are the 4 conditions for deadlock? How do you handle it?
**What they want:** This is an OS classic - nail it!

**Killer Answer:**

> **The 4 conditions (ALL must hold):**
> 1. **Mutual Exclusion** - At least one resource held in non-shareable mode
> 2. **Hold and Wait** - Process holds one resource, waits for another
> 3. **No Preemption** - Resources can't be forcibly taken
> 4. **Circular Wait** - P1 waits for P2, P2 waits for P3, ..., Pn waits for P1
>
> **Handling strategies:**
>
> | Strategy | How | Tradeoff |
> |----------|-----|----------|
> | **Prevention** | Design to break one condition | Low utilization |
> | **Avoidance** | Banker's algorithm - check before granting | Need max claims upfront |
> | **Detection** | Let it happen, detect via wait-for graph | Recovery is expensive |
> | **Ignore** | Ostrich algorithm - pretend it won't happen | Works if rare enough! |
>
> **In practice:**
> - **Databases** use timeout-based detection + transaction rollback
> - **Lock ordering** (always acquire locks in same order) prevents circular wait
> - **Try-lock with timeout** avoids indefinite waiting
>
> **Real interview question:** *"Your application deadlocks occasionally in production. How do you debug it?"*
> - Get thread dump (`jstack`, `pstack`)
> - Look for cycles in lock waiting
> - Add timeouts and logging to lock acquisitions

---

### Q11: Explain the Dining Philosophers problem and solutions
**What they want:** Classic problem - shows you know your fundamentals

**Killer Answer:**
> **Setup:** 5 philosophers, 5 forks, each needs 2 forks to eat.
>
> **The deadlock:** Everyone picks up left fork, waits for right fork. Circular wait!
>
> **Solutions:**
>
> 1. **Resource ordering:** Number forks 0-4. Always pick up lower-numbered first.
>    - Philosopher 4 picks up fork 0 before fork 4
>    - Breaks circular wait!
>
> 2. **Arbitrator (waiter):** Ask permission before picking up forks
>    - Centralized control prevents deadlock
>    - But creates a bottleneck
>
> 3. **Limit diners:** Only allow 4 philosophers to try eating at once
>    - Guarantees at least one can always proceed
>
> 4. **Chandy/Misra:** Forks are "dirty" or "clean"
>    - Clean fork sent on request
>    - Dirty fork kept, cleaned, then sent
>    - Distributed solution!
>
> **Why it matters:** It's a model for any system where processes need multiple resources.

---

## Level 4: Memory Management (Deep Dive)

### Q12: Explain virtual memory and why it exists
**What they want:** Can you explain why, not just what?

**Killer Answer:**
> **Virtual memory** gives each process the illusion of having its own large, contiguous address space.
>
> **Why it exists (the problems it solves):**
>
> 1. **Isolation:** Process A can't read/write Process B's memory (security!)
>
> 2. **Simplified programming:** Every process starts at address 0, no coordination needed
>
> 3. **Memory overcommit:** Can run programs whose total memory exceeds physical RAM
>
> 4. **Sharing:** Shared libraries loaded once, mapped into multiple processes
>
> **How it works:**
> ```
> Virtual Address → Page Table → Physical Address
>                           ↓
>                    (or Page Fault → Load from Disk)
> ```
>
> **The key insight:** Virtual memory is a form of **indirection**. Every address goes through a translation step, which lets the OS do all sorts of magic (lazy loading, copy-on-write, memory-mapped files, etc.)

---

### Q13: What is a page fault? Walk through what happens.
**What they want:** Detailed understanding of the mechanism

**Killer Answer:**
> A **page fault** occurs when a process accesses a page that isn't in physical memory.
>
> **Steps:**
>
> 1. **CPU generates virtual address**, MMU checks page table
> 2. **Valid bit = 0** (not in memory) → Page fault exception
> 3. **Trap to kernel** - save process state
> 4. **OS determines cause:**
>    - Invalid access → Segmentation fault (kill process)
>    - Valid but not loaded → Continue below
>
> 5. **Find free frame** (or evict a page if memory full)
> 6. **Schedule disk I/O** to load page
> 7. **Process blocks** while waiting for I/O
> 8. **Page arrives** → Update page table (valid bit = 1)
> 9. **Restart instruction** that caused the fault
>
> **Cost:** A page fault is EXPENSIVE!
> - Memory access: ~100 nanoseconds
> - Disk access: ~10 milliseconds
> - That's 100,000x slower!
>
> **This is why thrashing is devastating** - system spends all time swapping.

---

### Q14: Compare LRU, FIFO, and Optimal page replacement
**What they want:** Algorithm analysis and practical understanding

**Killer Answer:**

> | Algorithm | How it works | Performance | Practical? |
> |-----------|--------------|-------------|------------|
> | **Optimal** | Evict page not used for longest | Best possible | No (needs future) |
> | **LRU** | Evict least recently used | Near-optimal | Expensive to implement |
> | **FIFO** | Evict oldest page | Poor (Belady's anomaly!) | Simple |
>
> **Why LRU is hard to implement:**
> - Need to track access order for EVERY memory access
> - Pure LRU requires timestamp or stack update per access
> - Too expensive for hardware
>
> **Practical approximations:**
> - **Clock (Second Chance):** Reference bit, circular scan
> - **NFU (Not Frequently Used):** Counter, reset periodically
> - **Working Set:** Track pages used in last N references
>
> **Belady's Anomaly (FIFO only):**
> More frames can mean MORE page faults! This is why FIFO is avoided.
>
> **Real systems:** Linux uses a variant of LRU-2 (two lists: active and inactive).

---

### Q15: What is thrashing and how do you prevent it?
**What they want:** System-level understanding

**Killer Answer:**
> **Thrashing:** When a system spends more time swapping pages than executing instructions.
>
> **How it happens:**
> 1. Many processes competing for limited memory
> 2. Each process's working set exceeds its allocation
> 3. Constant page faults → disk I/O saturated
> 4. CPU utilization drops (waiting for I/O)
> 5. OS thinks "CPU is idle, let's run more processes"
> 6. Makes problem worse!
>
> **Symptoms:**
> - High page fault rate
> - High disk I/O (swap activity)
> - Low CPU utilization
> - System feels "stuck"
>
> **Prevention/Recovery:**
> 1. **Reduce multiprogramming:** Suspend some processes
> 2. **Working set model:** Only run processes if we can satisfy their working set
> 3. **Page fault frequency (PFF):** If fault rate too high, give more frames; if too low, take some away
> 4. **Buy more RAM** (the easy solution!)
>
> **Real interview follow-up:** *"How would you detect thrashing in production?"*
> - Monitor: `vmstat`, `sar`, page fault counters
> - Alert on: Sustained high page-out rates, swap usage

---

## Level 5: File Systems & Advanced (Principal/Staff Level)

### Q16: Explain how file systems work at a high level
**What they want:** System architecture understanding

**Killer Answer:**
> A file system is an **abstraction layer** that turns raw disk blocks into the files and directories we know.
>
> **Key components:**
>
> 1. **Superblock:** Metadata about the filesystem (size, block size, free block count)
>
> 2. **Inode table:** One inode per file containing:
>    - Size, permissions, timestamps
>    - Pointers to data blocks (direct, indirect, double indirect)
>
> 3. **Data blocks:** Actual file contents
>
> 4. **Directory entries:** Map filenames → inode numbers
>
> **How a file read works:**
> ```
> open("/home/user/file.txt")
>   1. Parse path, lookup each directory
>   2. Find inode for file.txt
>   3. Return file descriptor (fd)
>
> read(fd, buffer, 100)
>   1. Look up inode from fd table
>   2. Find which blocks contain bytes 0-99
>   3. Read blocks from disk (or cache)
>   4. Copy to user buffer
> ```
>
> **Key insight:** File systems are essentially specialized databases optimized for hierarchical named data.

---

### Q17: What is journaling and why is it important?
**What they want:** Understanding of crash consistency

**Killer Answer:**
> **The problem:** What happens if we crash mid-write?
>
> Updating a file might require:
> 1. Update inode
> 2. Update bitmap (mark blocks used)
> 3. Write data blocks
>
> If we crash after 1 but before 2? **File system corruption!**
>
> **Journaling solution:**
> 1. Write a **journal entry** describing ALL changes (the "intent")
> 2. Write the journal entry to disk
> 3. Now safe to make actual changes
> 4. After all changes complete, mark journal entry as done
>
> **Crash scenarios:**
> - Crash before journal committed → Nothing happened, consistent
> - Crash after journal, before changes → Replay journal on boot
> - Crash after changes → All good, delete journal entry
>
> **Journaling modes:**
> | Mode | What's journaled | Performance | Safety |
> |------|------------------|-------------|--------|
> | Data | Metadata + data | Slowest | Safest |
> | Ordered | Metadata only, data written first | Medium | Good |
> | Writeback | Metadata only | Fastest | Risky |
>
> **Real-world:** ext4 defaults to "ordered" mode.

---

### Q18: What happens when you type `ls` and press Enter?
**What they want:** End-to-end system understanding

**Killer Answer:**
> This is the "from keyboard to screen" question. Here's the journey:
>
> **1. Hardware → Kernel:**
> - Key press generates interrupt
> - Keyboard driver reads scancode
> - Converted to ASCII, buffered
>
> **2. Shell process:**
> - Shell's `read()` returns with "ls\n"
> - Shell parses command, finds `/bin/ls` in PATH
>
> **3. Process creation:**
> - `fork()` creates child process
> - Child calls `exec("/bin/ls")`
> - Kernel loads ELF binary, sets up address space
>
> **4. `ls` execution:**
> - `ls` calls `opendir(".")` → Opens current directory
> - `readdir()` calls → Returns directory entries
> - Each entry: kernel reads directory file, parses name + inode
>
> **5. File system:**
> - Directory is a file: list of (name, inode) pairs
> - For each file, may `stat()` to get size/permissions
>
> **6. Output:**
> - `ls` calls `write(1, ...)` (fd 1 = stdout)
> - Data goes to terminal driver
> - Terminal renders to screen
>
> **7. Cleanup:**
> - `ls` exits
> - Parent shell's `wait()` returns
> - Shell prints next prompt
>
> **This question tests:** system calls, processes, file systems, I/O - everything!

---

### Q19: How would you design a simple shell?
**What they want:** System programming ability

**Killer Answer:**
> ```c
> while (1) {
>     print_prompt();
>     char* line = read_line();
>     char** args = parse(line);  // Split by whitespace
>
>     if (is_builtin(args[0])) {  // cd, exit, etc.
>         execute_builtin(args);
>         continue;
>     }
>
>     pid_t pid = fork();
>     if (pid == 0) {
>         // Child process
>         execvp(args[0], args);
>         perror("exec failed");
>         exit(1);
>     } else {
>         // Parent waits (unless & at end)
>         waitpid(pid, &status, 0);
>     }
>     free(line);
> }
> ```
>
> **Key features to mention:**
> - **Builtins** (cd, exit) must run in shell process, not child
> - **Pipes:** Create pipe, fork twice, connect stdout→stdin
> - **Redirection:** Open file, dup2() to stdin/stdout before exec
> - **Background:** Don't wait immediately; handle SIGCHLD
> - **Signal handling:** Ctrl+C shouldn't kill shell, just foreground job
>
> **Follow-up:** *"How would you implement pipes?"*
> ```c
> int pipefd[2];
> pipe(pipefd);
> if (fork() == 0) {  // Left side
>     dup2(pipefd[1], STDOUT);
>     close(pipefd[0]);
>     exec(left_cmd);
> }
> if (fork() == 0) {  // Right side
>     dup2(pipefd[0], STDIN);
>     close(pipefd[1]);
>     exec(right_cmd);
> }
> close(pipefd[0]); close(pipefd[1]);
> wait(); wait();
> ```

---

### Q20: What's the difference between spin lock and mutex? When use which?
**What they want:** Low-level systems understanding

**Killer Answer:**
> **Spin lock:**
> - Busy-wait (loop checking flag)
> - No sleeping, no context switch
> - Good when: Lock held for very short time, multicore
>
> **Mutex:**
> - Sleeps if can't acquire (yields CPU)
> - Context switch overhead
> - Good when: Lock held for longer, or single core
>
> **Decision:**
> ```
> Time to acquire lock via spinning < Context switch time?
>   YES → Use spinlock
>   NO  → Use mutex
> ```
>
> **In practice:**
> - **User space:** Almost always mutex (spinning wastes CPU)
> - **Kernel:** Spinlocks common (protecting short critical sections)
> - **Hybrid:** Spin briefly, then sleep (adaptive mutex)
>
> **Interview trap:** "Can you use spinlock on a single-core system?"
> - Technically yes, but pointless - the spinner will never see the lock released since the holder can't run!
> - On single core, always use sleeping lock.
>
> **Real-world:** Java's `synchronized` is a hybrid - spins briefly, then parks thread.

---

## Rapid Fire: Quick Questions They Love to Ask

### Q: What's a zombie process?
**A:** Process that has exited but parent hasn't called `wait()`. Entry still in process table holding exit status. Fix: Parent must reap children.

### Q: What's an orphan process?
**A:** Process whose parent has terminated. Init (PID 1) adopts orphans and reaps them when they exit.

### Q: What's the difference between interrupt and trap?
**A:** Both cause mode switch to kernel. Interrupt is asynchronous (hardware, external). Trap is synchronous (software, system call, exception).

### Q: What is DMA?
**A:** Direct Memory Access - hardware transfers data directly between device and memory without CPU involvement. CPU sets up transfer, does other work, gets interrupt when done.

### Q: What's a race condition vs deadlock?
**A:** Race: Outcome depends on timing (may work sometimes). Deadlock: Processes waiting forever (complete halt).

### Q: Explain copy-on-write
**A:** After `fork()`, parent and child share pages. Only when one writes, the page is copied. Huge savings for `fork()+exec()` pattern.

### Q: What's the working set?
**A:** The set of pages a process is actively using. If we can keep working set in memory, few page faults. If not, thrashing.

### Q: Paging vs Segmentation?
**A:** Paging: fixed-size chunks, invisible to programmer, no external fragmentation. Segmentation: variable-size logical units (code, stack), external fragmentation. Modern systems: paging (maybe with segments for protection).

### Q: What is a memory-mapped file?
**A:** Using `mmap()` to map file directly into address space. Reads/writes go directly to file via page cache. Great for random access, shared memory.

### Q: Difference between `fork()` and `exec()`?
**A:** `fork()` creates copy of current process. `exec()` replaces current process image with new program. Usually combined: `fork()` then child `exec()`.

---

## The Meta-Question: "Do you have any questions for me?"

Good questions to ask about their systems:
- "What's your biggest scaling challenge right now?"
- "How do you handle operational incidents?"
- "What's your deployment process like?"
- "What does observability look like for your services?"

---

## Study Tips

1. **Don't just memorize** - understand WHY each concept exists
2. **Think in tradeoffs** - every design decision has pros and cons
3. **Give examples** - interviewers love real-world applications
4. **Draw diagrams** - whiteboard explanations are clearer
5. **Admit what you don't know** - then reason through it

---

*Good luck! Remember: OS concepts show up everywhere - distributed systems, databases, networking. Master these and you'll see patterns everywhere.*
