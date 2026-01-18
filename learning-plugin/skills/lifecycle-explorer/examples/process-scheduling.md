# Example: Process Scheduling Lifecycle

This is an example output for the topic "Process Scheduling" showing how all the components (Process, PCB, Scheduler, Dispatcher, CPU, Ready Queue) interact throughout a process's lifecycle.

---

## Key Components

| Component | Role | Key State/Data |
|-----------|------|----------------|
| **Process** | A program in execution | Code, data, heap, stack |
| **PCB (Process Control Block)** | Stores all process information | PID, state, registers, priority, memory limits, I/O info |
| **Ready Queue** | Holds processes waiting for CPU | Linked list of PCBs |
| **Scheduler** | Decides which process runs next | Scheduling algorithm (FCFS, RR, Priority, etc.) |
| **Dispatcher** | Performs the actual context switch | Saves/loads CPU context |
| **CPU** | Executes process instructions | Registers, PC, flags |
| **I/O Queue** | Holds processes waiting for I/O | Per-device queues |

## Interaction Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          OPERATING SYSTEM                                │
│                                                                          │
│   ┌─────────────┐                                                       │
│   │  NEW JOBS   │ (programs loaded into memory)                         │
│   └──────┬──────┘                                                       │
│          │                                                              │
│          │ Long-term Scheduler admits                                   │
│          │ (creates PCB, allocates memory)                              │
│          v                                                              │
│   ┌─────────────────────────────────────────────────────────────┐      │
│   │                      READY QUEUE                             │      │
│   │   ┌─────┐   ┌─────┐   ┌─────┐   ┌─────┐                     │      │
│   │   │PCB 1│──>│PCB 2│──>│PCB 3│──>│PCB 4│                     │      │
│   │   └─────┘   └─────┘   └─────┘   └─────┘                     │      │
│   └───────────────────────────┬─────────────────────────────────┘      │
│                               │                                         │
│            ┌──────────────────┴──────────────────┐                     │
│            │         SHORT-TERM SCHEDULER         │                     │
│            │  (selects next process to run)       │                     │
│            │  Algorithm: Round Robin (20ms)       │                     │
│            └──────────────────┬──────────────────┘                     │
│                               │                                         │
│                               │ Selected process PCB                   │
│                               v                                         │
│            ┌──────────────────────────────────────┐                    │
│            │            DISPATCHER                 │                    │
│            │  1. Save current process context     │                    │
│            │  2. Load new process context         │                    │
│            │  3. Jump to new process PC           │                    │
│            └──────────────────┬──────────────────┘                    │
│                               │                                         │
│                               v                                         │
│   ┌─────────────────────────────────────────────────────────────┐      │
│   │                         CPU                                  │      │
│   │   ┌─────────────────────────────────────────────────────┐   │      │
│   │   │  Currently Running: Process P2 (PID: 1234)          │   │      │
│   │   │  PC: 0x00401234  |  SP: 0x7FFF0100  |  State: RUN   │   │      │
│   │   └─────────────────────────────────────────────────────┘   │      │
│   └────────────────────────┬────────────────────────────────────┘      │
│                            │                                            │
│         ┌──────────────────┼──────────────────┐                        │
│         │                  │                  │                         │
│         v                  v                  v                         │
│   ┌──────────┐      ┌──────────┐      ┌──────────┐                     │
│   │ Time     │      │ I/O      │      │ Exit     │                     │
│   │ Quantum  │      │ Request  │      │ (done)   │                     │
│   │ Expired  │      │          │      │          │                     │
│   └────┬─────┘      └────┬─────┘      └────┬─────┘                     │
│        │                 │                  │                           │
│        v                 v                  v                           │
│   Back to           ┌──────────┐      ┌──────────┐                     │
│   Ready Queue       │ WAITING  │      │TERMINATED│                     │
│                     │ QUEUE    │      │ (cleanup)│                     │
│                     │ (I/O)    │      └──────────┘                     │
│                     └────┬─────┘                                       │
│                          │ I/O Complete (interrupt)                    │
│                          v                                              │
│                     Back to Ready Queue                                │
└─────────────────────────────────────────────────────────────────────────┘
```

## Lifecycle Walkthrough

### Step 1: Process Creation (NEW → READY)

**Actor:** Long-term Scheduler / OS Loader
**Action:**
1. User double-clicks "Chrome.exe" or runs `./myprogram`
2. OS creates a new PCB with unique PID
3. Allocates memory (code, data, stack, heap)
4. Initializes PCB fields:
   - State = READY
   - PC = entry point address
   - Priority = default (or inherited)
   - Memory limits set
5. PCB added to end of Ready Queue

**State Change:** PCB created, process state = READY
**Triggers:** Process is now eligible for CPU time

---

### Step 2: Process Selection (READY → RUNNING)

**Actor:** Short-term Scheduler (CPU Scheduler)
**Action:**
1. Scheduler examines Ready Queue
2. Applies scheduling algorithm (e.g., Round Robin):
   - FCFS: Pick first in queue
   - SJF: Pick shortest burst time
   - Priority: Pick highest priority
   - Round Robin: Pick first, set timer
3. Removes selected PCB from Ready Queue
4. Passes PCB to Dispatcher

**State Change:** Process selected for execution
**Triggers:** Dispatcher performs context switch

---

### Step 3: Context Switch (Dispatcher)

**Actor:** Dispatcher
**Action:**
1. If there's a currently running process:
   - Save all CPU registers to its PCB
   - Save PC, SP, flags
   - Update state to READY
   - Put back in Ready Queue
2. For the newly selected process:
   - Load registers from PCB
   - Load PC, SP, flags
   - Set timer interrupt (time quantum)
   - Switch to user mode
   - Jump to saved PC location

**State Change:** New process state = RUNNING
**Overhead:** Context switch takes ~1-10 microseconds

---

### Step 4: Execution (RUNNING)

**Actor:** CPU
**Action:**
1. CPU executes process instructions
2. Process has exclusive CPU access (on this core)
3. Execution continues until one of:
   - Time quantum expires (timer interrupt)
   - I/O request made (system call)
   - Process terminates (exit)
   - Higher priority process arrives (preemption)

**State Change:** Process running, PC advancing
**Triggers:** One of the exit conditions above

---

### Step 5a: Time Quantum Expiry (RUNNING → READY)

**Actor:** Timer Interrupt Handler
**Action:**
1. Timer fires after quantum (e.g., 20ms)
2. Hardware interrupt generated
3. OS interrupt handler invoked
4. Current process preempted
5. Scheduler invoked to pick next process

**State Change:** Process state = READY, back in queue
**Triggers:** Go to Step 2 (process selection)

---

### Step 5b: I/O Request (RUNNING → WAITING)

**Actor:** Process (via system call)
**Action:**
1. Process executes I/O system call (e.g., read file)
2. OS handles system call
3. Process cannot continue until I/O completes
4. PCB moved to I/O Wait Queue (device-specific)
5. CPU given to another process

**State Change:** Process state = WAITING
**Triggers:** I/O subsystem handles the request

---

### Step 6: I/O Completion (WAITING → READY)

**Actor:** I/O Interrupt Handler
**Action:**
1. Device completes I/O operation
2. Device generates interrupt
3. OS interrupt handler:
   - Identifies waiting process
   - Updates PCB state to READY
   - Moves PCB to Ready Queue
4. If the now-ready process has higher priority:
   - Currently running process may be preempted

**State Change:** Process state = READY
**Triggers:** Go to Step 2 (eligible for CPU again)

---

### Step 7: Termination (RUNNING → TERMINATED)

**Actor:** Process / OS
**Action:**
1. Process calls exit() or returns from main()
2. OS cleanup:
   - Close all open files
   - Release all memory
   - Release all locks/semaphores
   - Notify parent process (SIGCHLD)
   - Save exit code
3. PCB kept briefly (zombie state) for parent to read exit code
4. Parent calls wait() → PCB fully removed

**State Change:** Process state = TERMINATED
**Triggers:** Process no longer exists

---

## Real-World Scenario: Web Server Handling Requests

### Setup

A web server (nginx worker process) running on a 4-core machine with Round Robin scheduling (time quantum = 10ms). Three active requests arrive:

- **P1**: Serving a static HTML file (mostly I/O)
- **P2**: Running a CPU-intensive image resize
- **P3**: Making a database query (network I/O)

### Timeline

```
Time (ms)   CPU Core 1          Events
─────────────────────────────────────────────────────────
0           P1 starts           P1 selected from ready queue
2           P1 → WAIT           P1 issues disk read for index.html
2           P2 starts           Scheduler picks P2 (image resize)
12          P2 → READY          Time quantum expired (10ms)
12          P3 starts           Scheduler picks P3
15          P3 → WAIT           P3 issues network request to DB
15          P2 resumes          Only P2 in ready queue
18          P1 → READY          Disk I/O complete (interrupt)
25          P2 → READY          Time quantum expired
25          P1 resumes          Higher priority? Or first in queue
27          P1 sends response   P1 completes, terminates
27          P2 resumes          Continue image processing
35          P3 → READY          DB response received
37          P2 → READY          Time quantum expired
37          P3 resumes
40          P3 sends response   P3 completes, terminates
40          P2 resumes          Final stretch
55          P2 sends response   P2 completes, terminates
```

### Key Observations

1. **I/O-bound processes (P1, P3)** barely use their time quantum - they voluntarily give up CPU when waiting for I/O
2. **CPU-bound process (P2)** always uses full quantum - gets preempted by timer
3. **Responsiveness**: Despite P2 being CPU-heavy, P1 and P3 complete reasonably fast because I/O overlaps with P2's execution
4. **Context switches**: About 10 switches in 55ms - overhead but necessary for fairness

---

## Edge Cases and Variations

### What if a process never does I/O? (CPU-bound starvation)

**Problem:** Pure CPU-bound processes could starve I/O-bound ones
**Solution:** Multi-level feedback queues - processes that use full quantum get demoted to lower-priority queue

### What if too many processes? (Thrashing)

**Problem:** Too many processes = too much time in context switches, not enough actual work
**Solution:** Long-term scheduler limits degree of multiprogramming

### What about real-time requirements?

**Problem:** Video player needs consistent frame timing
**Solution:** Real-time scheduling classes (SCHED_FIFO, SCHED_RR in Linux) with guaranteed CPU time

### What about multi-core?

**Difference:** Each core has its own running process, but shared ready queue (with locking) or per-core queues
**Complexity:** Load balancing, cache affinity, NUMA awareness

---

## Summary: The Big Picture

```
User runs program
       │
       v
   ┌───────┐     Admit      ┌───────┐    Schedule    ┌─────────┐
   │  NEW  │ ────────────> │ READY │ ─────────────> │ RUNNING │
   └───────┘               └───────┘                 └─────────┘
                               ^      Preempt/         │    │
                               │      Timeout          │    │
                               └───────────────────────┘    │
                                                            │
                               ┌─────────┐                  │
                               │ WAITING │ <── I/O request ─┘
                               └─────────┘
                                    │
                            I/O complete
                                    │
                                    v
                               ┌───────┐
                               │ READY │ (back in queue)
                               └───────┘

                    Process exits ─────> TERMINATED
```

This is how YOUR processes are being managed right now as you read this!
