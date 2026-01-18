# Deep Dive: The Life and Death of a Process

*From birth to death, what really happens when your code runs*

---

## Chapter 1: Birth - Creating a Process

### The `fork()` Story

When you call `fork()`, something magical happens: one process becomes two.

```c
int pid = fork();

if (pid == 0) {
    // I am the child
    printf("Child: My PID is %d\n", getpid());
} else {
    // I am the parent
    printf("Parent: My child's PID is %d\n", pid);
}
```

**What actually happens inside `fork()`:**

```
BEFORE fork():
┌─────────────────────────────────┐
│ Process 1234                    │
│ ┌───────────────────────────┐   │
│ │ Code (text segment)       │   │
│ ├───────────────────────────┤   │
│ │ Data (global variables)   │   │
│ ├───────────────────────────┤   │
│ │ Heap (malloc'd memory)    │   │
│ ├───────────────────────────┤   │
│ │ Stack (local variables)   │   │
│ └───────────────────────────┘   │
│ Open files: fd0, fd1, fd2       │
│ Registers: PC=0x4000, SP=0xFFFF │
└─────────────────────────────────┘

AFTER fork():
┌──────────────────────────────────┐    ┌──────────────────────────────────┐
│ Process 1234 (Parent)            │    │ Process 1235 (Child)             │
│ ┌───────────────────────────┐    │    │ ┌───────────────────────────┐    │
│ │ Code ─────────────────────┼────┼────┼─│ (SHARED - Copy on Write)  │    │
│ ├───────────────────────────┤    │    │ ├───────────────────────────┤    │
│ │ Data ─────────────────────┼────┼────┼─│ (SHARED - Copy on Write)  │    │
│ ├───────────────────────────┤    │    │ ├───────────────────────────┤    │
│ │ Heap ─────────────────────┼────┼────┼─│ (SHARED - Copy on Write)  │    │
│ ├───────────────────────────┤    │    │ ├───────────────────────────┤    │
│ │ Stack ────────────────────┼────┼────┼─│ (SHARED - Copy on Write)  │    │
│ └───────────────────────────┘    │    │ └───────────────────────────┘    │
│ Open files: fd0, fd1, fd2        │    │ Open files: fd0, fd1, fd2        │
│ fork() returns: 1235             │    │ fork() returns: 0                │
└──────────────────────────────────┘    └──────────────────────────────────┘
```

### Copy-on-Write: The Optimization That Makes fork() Fast

If `fork()` actually copied all memory, it would be painfully slow. Instead:

1. Parent and child **share** all pages (marked read-only)
2. When either tries to **write**, a page fault occurs
3. Kernel copies just that page
4. Now they diverge

**Result:** `fork()` is nearly instant, regardless of process size!

```
Before write:
Parent Page Table: Page 5 → Frame 100 (R/O)
Child Page Table:  Page 5 → Frame 100 (R/O)

After child writes to page 5:
1. Page fault (write to read-only)
2. Kernel copies Frame 100 → Frame 200
3. Update child's page table
4. Mark both as read-write

Parent Page Table: Page 5 → Frame 100 (R/W)
Child Page Table:  Page 5 → Frame 200 (R/W)
```

---

## Chapter 2: The Process Control Block (PCB)

Every process has a data structure (the PCB) containing everything about it.

```
┌───────────────────────────────────────────────────┐
│              PROCESS CONTROL BLOCK                │
├───────────────────────────────────────────────────┤
│ Process ID: 1234                                  │
│ Parent PID: 1100                                  │
│ State: RUNNING / READY / WAITING / ZOMBIE         │
├───────────────────────────────────────────────────┤
│ CPU Registers (saved when not running):           │
│   - Program Counter (PC)                          │
│   - Stack Pointer (SP)                            │
│   - General registers (RAX, RBX, etc.)            │
│   - Flags register                                │
├───────────────────────────────────────────────────┤
│ Memory Management:                                │
│   - Page table base register (CR3 on x86)         │
│   - Memory limits                                 │
│   - Segment descriptors                           │
├───────────────────────────────────────────────────┤
│ Scheduling Info:                                  │
│   - Priority                                      │
│   - Time slice remaining                          │
│   - CPU time used                                 │
├───────────────────────────────────────────────────┤
│ Open Files:                                       │
│   - File descriptor table                         │
│   - Current directory                             │
├───────────────────────────────────────────────────┤
│ Signals:                                          │
│   - Pending signals mask                          │
│   - Signal handlers                               │
└───────────────────────────────────────────────────┘
```

---

## Chapter 3: Process States - The State Machine

```
                          ┌─────────────┐
                          │     NEW     │
                          └──────┬──────┘
                                 │ admitted
                                 ▼
    ┌──────────────────────────────────────────────────────┐
    │                                                      │
    │    ┌─────────────┐              ┌─────────────┐      │
    │    │   READY     │◄─────────────│  WAITING    │      │
    │    │   QUEUE     │   event      │  (Blocked)  │      │
    │    └──────┬──────┘   occurs     └─────────────┘      │
    │           │                            ▲             │
    │           │ scheduled                  │ wait for    │
    │           ▼                            │ I/O, event  │
    │    ┌─────────────┐                     │             │
    │    │   RUNNING   │─────────────────────┘             │
    │    │   (on CPU)  │                                   │
    │    └──────┬──────┘                                   │
    │           │ preempted (timer)                        │
    │           │ or yields                                │
    │           └──────────────────────────────────────────┘
    │                        │
    │                        │ exit()
    │                        ▼
    │                 ┌─────────────┐
    │                 │   ZOMBIE    │  (waiting for parent to reap)
    │                 └──────┬──────┘
    │                        │ parent calls wait()
    │                        ▼
    │                 ┌─────────────┐
    │                 │ TERMINATED  │  (PCB freed)
    │                 └─────────────┘
    └──────────────────────────────────────────────────────┘
```

### What triggers each transition?

| Transition | Trigger |
|------------|---------|
| NEW → READY | OS admits the process |
| READY → RUNNING | Scheduler selects this process |
| RUNNING → READY | Timer interrupt (preemption) or yield() |
| RUNNING → WAITING | I/O request, wait(), sleep() |
| WAITING → READY | I/O complete, signal, event |
| RUNNING → ZOMBIE | exit() called |
| ZOMBIE → TERMINATED | Parent calls wait() |

---

## Chapter 4: The `exec()` Family - Replacing Yourself

`exec()` doesn't create a new process - it transforms the current one.

```c
// Common pattern: fork then exec
pid_t pid = fork();
if (pid == 0) {
    // Child
    execlp("ls", "ls", "-la", NULL);
    // If we get here, exec failed!
    perror("exec failed");
    exit(1);
}
```

**What exec() does:**

1. ✗ Discards current code, data, heap, stack
2. ✓ Keeps PID, open files (unless close-on-exec), environment
3. Loads new program from disk
4. Sets up fresh address space
5. Jumps to new program's entry point

```
BEFORE exec():                    AFTER exec("ls"):
┌────────────────────────┐        ┌────────────────────────┐
│ my_program's code      │        │ /bin/ls code           │
├────────────────────────┤        ├────────────────────────┤
│ my_program's data      │        │ /bin/ls data           │
├────────────────────────┤   ═══► ├────────────────────────┤
│ my_program's heap      │        │ fresh heap             │
├────────────────────────┤        ├────────────────────────┤
│ my_program's stack     │        │ fresh stack            │
└────────────────────────┘        │ argc=2, argv=["ls",    │
PID = 1234                        │   "-la"]               │
                                  └────────────────────────┘
                                  PID = 1234 (same!)
```

### The exec() family variants:

```c
execl("/bin/ls", "ls", "-l", NULL);     // List of args
execv("/bin/ls", argv);                  // Vector of args
execlp("ls", "ls", "-l", NULL);         // Search PATH
execvp("ls", argv);                      // Search PATH, vector
execle("/bin/ls", "ls", NULL, envp);    // Custom environment
execve("/bin/ls", argv, envp);          // The actual system call
```

---

## Chapter 5: Death - Process Termination

### Normal exit:
```c
exit(0);    // Success
exit(1);    // Failure
return 0;   // From main() - same as exit(0)
```

### What happens on exit():

1. **Atexit handlers run** (registered with `atexit()`)
2. **Stdio buffers flushed** and files closed
3. **Trap to kernel**
4. **Resources freed:**
   - Close file descriptors
   - Release memory (page frames returned to free list)
   - Release locks
5. **Send SIGCHLD to parent**
6. **Enter ZOMBIE state** (minimal PCB kept for exit status)
7. **Orphan children adopted** by init (PID 1)

### The Zombie Problem

```c
// BAD: Creating zombies
pid_t pid = fork();
if (pid == 0) {
    exit(0);  // Child exits immediately
}
// Parent continues without wait()
// Child is now a ZOMBIE!
sleep(60);  // During this time, zombie exists
```

**Why zombies are bad:**
- Each takes a slot in the process table
- Table has finite size (check with `ulimit -u`)
- Too many zombies = can't create new processes!

**Fixing zombies:**

```c
// Option 1: wait() for children
wait(NULL);

// Option 2: Double fork (orphan immediately)
if (fork() == 0) {
    if (fork() == 0) {
        // Grandchild does real work
        // Parent (init) will reap it
        do_work();
        exit(0);
    }
    exit(0);  // First child exits immediately
}
wait(NULL);  // Reap first child (not a zombie for long)

// Option 3: SIGCHLD handler
signal(SIGCHLD, SIG_IGN);  // Auto-reap (some systems)
// or
void handler(int sig) {
    while (waitpid(-1, NULL, WNOHANG) > 0);
}
signal(SIGCHLD, handler);
```

---

## Chapter 6: Inter-Process Communication (IPC)

How do processes talk to each other?

### 1. Pipes (Unidirectional)

```c
int fd[2];
pipe(fd);  // fd[0] = read end, fd[1] = write end

if (fork() == 0) {
    close(fd[1]);  // Child closes write end
    read(fd[0], buffer, size);
    // ...
} else {
    close(fd[0]);  // Parent closes read end
    write(fd[1], "hello", 5);
    // ...
}
```

```
Parent                          Child
┌────────────────┐              ┌────────────────┐
│ write(fd[1])   │──────────────│ read(fd[0])    │
└────────────────┘   pipe       └────────────────┘
```

### 2. Named Pipes (FIFOs)

```bash
mkfifo /tmp/myfifo

# Process 1:
echo "hello" > /tmp/myfifo

# Process 2:
cat /tmp/myfifo
```

### 3. Shared Memory (Fastest!)

```c
// Process 1: Create shared memory
int fd = shm_open("/myshm", O_CREAT | O_RDWR, 0666);
ftruncate(fd, SIZE);
char *ptr = mmap(NULL, SIZE, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
strcpy(ptr, "Hello from P1");

// Process 2: Attach to shared memory
int fd = shm_open("/myshm", O_RDWR, 0666);
char *ptr = mmap(NULL, SIZE, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
printf("Got: %s\n", ptr);
```

### 4. Message Queues

```c
// Send
mqd_t mq = mq_open("/myqueue", O_CREAT | O_WRONLY, 0666, NULL);
mq_send(mq, "hello", 5, 0);

// Receive
mqd_t mq = mq_open("/myqueue", O_RDONLY);
mq_receive(mq, buffer, MAX_SIZE, NULL);
```

### 5. Signals (Asynchronous notifications)

```c
// Register handler
void handler(int sig) {
    printf("Got SIGUSR1!\n");
}
signal(SIGUSR1, handler);

// From another process:
kill(target_pid, SIGUSR1);
```

### IPC Comparison:

| Method | Speed | Complexity | Use Case |
|--------|-------|------------|----------|
| Pipes | Medium | Easy | Parent-child, simple data |
| Named Pipes | Medium | Easy | Unrelated processes |
| Shared Memory | Fast | Hard (sync!) | High-throughput |
| Message Queues | Medium | Medium | Structured messages |
| Signals | Fast | Easy | Notifications only |
| Sockets | Slow | Medium | Network/different machines |

---

## Chapter 7: Real-World Process Debugging

### Tools to inspect processes:

```bash
# List processes
ps aux
ps -ef

# Process tree
pstree -p

# Detailed info
cat /proc/1234/status
cat /proc/1234/maps      # Memory layout
ls -la /proc/1234/fd     # Open files

# Real-time monitoring
top
htop

# Trace system calls
strace -p 1234
strace ./myprogram

# Trace library calls
ltrace ./myprogram
```

### Finding zombies:

```bash
ps aux | awk '$8=="Z"'
# or
ps aux | grep defunct
```

### Finding orphans (ppid=1):

```bash
ps -eo pid,ppid,cmd | awk '$2==1'
```

---

## Key Takeaways

1. **fork() is cheap** thanks to copy-on-write
2. **exec() replaces**, fork() creates
3. **Always wait() for children** to avoid zombies
4. **PCB is the kernel's view** of your process
5. **State transitions** are triggered by specific events
6. **IPC has tradeoffs** - choose based on needs

---

*Next deep dive: Memory Management - How your process gets its address space*
