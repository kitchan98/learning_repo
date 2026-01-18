# Deep Dive: The Complete Picture - How It All Fits Together

*Following a process from double-click to termination*

---

## The Problem with Textbooks

Textbooks teach OS concepts in isolation:
- Chapter 3: Process States
- Chapter 4: Scheduling Algorithms
- Chapter 5: Context Switching

But they rarely show **how these interact in real time**. Let's fix that.

---

## Part 1: The Cast of Characters

Before we follow a process through its life, let's meet the players:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         THE OS KERNEL                                        │
│                                                                             │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│  │  SCHEDULER  │    │ DISPATCHER  │    │   MEMORY    │    │  INTERRUPT  │  │
│  │             │    │             │    │   MANAGER   │    │   HANDLER   │  │
│  │ Decides WHO │    │ Does the    │    │             │    │             │  │
│  │ runs next   │    │ switching   │    │ Allocates   │    │ Responds to │  │
│  │             │    │             │    │ memory      │    │ events      │  │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘    └──────┬──────┘  │
│         │                  │                  │                  │         │
│         └──────────────────┴──────────────────┴──────────────────┘         │
│                                    │                                        │
│                          ┌─────────┴─────────┐                             │
│                          │    PROCESS TABLE   │                             │
│                          │  (All PCBs live    │                             │
│                          │   here)            │                             │
│                          └───────────────────┘                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Quick Definitions (How They Relate)

| Component | What It Does | When It Acts |
|-----------|--------------|--------------|
| **Process Table** | Database of all processes (array of PCBs) | Always exists |
| **PCB** | One process's complete info | Created at fork(), destroyed at wait() |
| **Scheduler** | Picks which process runs next | When CPU becomes available |
| **Dispatcher** | Actually switches to that process | After scheduler decides |
| **Interrupt Handler** | Responds to hardware/software events | When interrupts occur |

### Scheduler vs Dispatcher - The Key Difference

```
Think of a restaurant:

SCHEDULER = Host who decides seating order
  - Looks at waiting list
  - Considers reservations, wait time, party size
  - Decides: "Table 5 for the Smith party"

DISPATCHER = Waiter who actually seats them
  - Takes them to the table
  - Hands them menus
  - Does the actual physical work

The scheduler THINKS.
The dispatcher ACTS.
```

**Time spent:**
- Scheduler: Variable (depends on algorithm complexity)
- Dispatcher: Very fast (just loading registers) - called "dispatch latency"

---

## Part 2: A Day in the Life of a Process

Let's follow what happens when you double-click `chrome.exe`:

### Stage 1: Birth (Creation)

```
YOU: Double-click Chrome icon

SHELL (explorer.exe):
  │
  ├─► fork()  ─────────────────────────────────────────────┐
  │                                                         │
  │   KERNEL:                                               ▼
  │     1. Allocate new PCB (Process Control Block)    ┌─────────┐
  │     2. Copy parent's PCB data                      │ NEW PCB │
  │     3. Allocate new PID (say, 1234)                │ PID:1234│
  │     4. Set up address space (copy-on-write)        │ State:  │
  │     5. Set state = NEW                             │  NEW    │
  │     6. Add PCB to process table                    └────┬────┘
  │                                                         │
  ├─► exec("chrome.exe")                                    │
  │                                                         │
  │   KERNEL:                                               │
  │     1. Load chrome.exe from disk                        │
  │     2. Replace address space with Chrome's code         │
  │     3. Set up argc, argv                                │
  │     4. Set entry point (main function)                  │
  │     5. State: NEW → READY                               │
  │     6. Add to READY QUEUE                               ▼
  │                                                    ┌─────────┐
  │                                                    │ READY   │
  │                                                    │ QUEUE   │
  │                                                    │         │
  │                                                    │ [1234]──┼─► Chrome
  │                                                    │ [1100]──┼─► VSCode
  │                                                    │ [800]───┼─► Spotify
  │                                                    └─────────┘
  │
  └─► fork() returns child PID to parent
```

### Stage 2: Waiting to Run (Ready State)

```
READY QUEUE (processes waiting for CPU):
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│   Head ──► [VSCode] ──► [Spotify] ──► [Chrome] ──► NULL    │
│            PID:1100     PID:800       PID:1234              │
│            Priority:5   Priority:3    Priority:5            │
│            Wait:50ms    Wait:100ms    Wait:0ms   (just added)│
│                                                             │
└─────────────────────────────────────────────────────────────┘

Chrome is now READY but not RUNNING.
It's waiting in line.
```

### Stage 3: Getting the CPU (Scheduling + Dispatch)

```
TIMER INTERRUPT fires! (every ~10ms)

┌──────────────────────────────────────────────────────────────┐
│ INTERRUPT HANDLER:                                           │
│   1. Save current process state to its PCB                   │
│   2. Jump to scheduler                                       │
└──────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────────────────┐
│ SCHEDULER (let's say Round Robin):                           │
│                                                              │
│   Current: VSCode (PID 1100) - time slice expired            │
│                                                              │
│   Decision process:                                          │
│     1. Move VSCode to back of ready queue                    │
│     2. Look at front of ready queue                          │
│     3. Next up: Spotify (PID 800)                            │
│     4. Return: "Run PID 800"                                 │
│                                                              │
│   Time complexity: O(1) for Round Robin                      │
└──────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────────────────┐
│ DISPATCHER:                                                  │
│                                                              │
│   1. Load Spotify's PCB                                      │
│   2. Restore CPU registers from PCB:                         │
│      - Program Counter (where code was)                      │
│      - Stack Pointer                                         │
│      - General registers (RAX, RBX, etc.)                    │
│   3. Load Spotify's page table (CR3 register)                │
│   4. Switch to user mode                                     │
│   5. Jump to saved Program Counter                           │
│                                                              │
│   This is "context switch" - takes ~1-10 microseconds        │
└──────────────────────────────────────────────────────────────┘
                              │
                              ▼
                     Spotify is now RUNNING!
```

### Stage 4: Running and Blocking (The Cycle)

```
TIME: 0ms
┌─────────────────────────────────────────────────────────────────┐
│ Spotify (RUNNING): Playing music, doing calculations            │
└─────────────────────────────────────────────────────────────────┘

TIME: 5ms - Spotify needs to read from disk
┌─────────────────────────────────────────────────────────────────┐
│ Spotify: read(file_descriptor, buffer, size)                    │
│                                                                 │
│ This triggers SYSTEM CALL:                                      │
│   1. Trap to kernel (switch to kernel mode)                     │
│   2. Kernel: "Disk I/O needed, this will take ~10ms"            │
│   3. Kernel: State change: RUNNING → WAITING                    │
│   4. Kernel: Add Spotify to I/O wait queue                      │
│   5. Kernel: Call scheduler for next process                    │
└─────────────────────────────────────────────────────────────────┘

NOW:
┌──────────────────────┐     ┌──────────────────────┐
│ READY QUEUE          │     │ WAITING QUEUE (Disk) │
│                      │     │                      │
│ [Chrome]             │     │ [Spotify] ◄── waiting│
│ [VSCode]             │     │     for disk read    │
│                      │     │                      │
└──────────────────────┘     └──────────────────────┘

Scheduler picks Chrome (PID 1234)!
Dispatcher loads Chrome's context.
Chrome finally gets to RUN!
```

### Stage 5: I/O Completion (Waiting → Ready)

```
TIME: 15ms - Disk finishes reading

┌─────────────────────────────────────────────────────────────────┐
│ DISK CONTROLLER: "I'm done!" → sends INTERRUPT                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ INTERRUPT HANDLER:                                              │
│   1. Pause Chrome (save state)                                  │
│   2. Check what caused interrupt: Disk completion               │
│   3. Find waiting process: Spotify                              │
│   4. Copy data to Spotify's buffer                              │
│   5. State change: WAITING → READY                              │
│   6. Add Spotify back to ready queue                            │
│   7. Resume Chrome (or call scheduler)                          │
└─────────────────────────────────────────────────────────────────┘

READY QUEUE now:
  [Chrome (running)] [VSCode] [Spotify (just added)]
```

### Stage 6: The Never-Ending Dance

```
This cycle repeats thousands of times per second:

    ┌────────────────────────────────────────────────────────┐
    │                                                        │
    │    RUNNING ──────────────────────────► READY           │
    │       │         timer interrupt           ▲            │
    │       │         (preemption)              │            │
    │       │                                   │            │
    │       │                             scheduler          │
    │       │ I/O request                  picks us          │
    │       │                                   │            │
    │       ▼                                   │            │
    │    WAITING ──────────────────────────────┘             │
    │              I/O complete interrupt                    │
    │                                                        │
    └────────────────────────────────────────────────────────┘

On a typical system with 100 processes:
- Timer fires every 10ms
- Each process might get 10ms of CPU time
- Then waits 990ms for next turn
- But it FEELS instant because 10ms is imperceptible!
```

### Stage 7: Death (Termination)

```
YOU: Click X to close Chrome

Chrome: exit(0)
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│ KERNEL:                                                         │
│   1. Close all open files                                       │
│   2. Release all memory pages                                   │
│   3. Release all held locks                                     │
│   4. Send SIGCHLD to parent (explorer.exe)                      │
│   5. State: RUNNING → ZOMBIE                                    │
│   6. Keep minimal PCB (just exit status)                        │
└─────────────────────────────────────────────────────────────────┘
         │
         ▼
Chrome is now a ZOMBIE (undead process)
- Can't run
- Can't be scheduled
- Just holds exit status for parent

         │
         ▼ Parent calls wait()
┌─────────────────────────────────────────────────────────────────┐
│ KERNEL:                                                         │
│   1. Return exit status to parent                               │
│   2. Free the PCB                                               │
│   3. Remove from process table                                  │
│   4. PID 1234 can be reused                                     │
└─────────────────────────────────────────────────────────────────┘

Chrome is completely gone.
```

---

## Part 3: The Complete State Diagram (With All Transitions)

```
                                    fork()
                                      │
                                      ▼
                              ┌───────────────┐
                              │      NEW      │
                              │   (loading)   │
                              └───────┬───────┘
                                      │ admitted to system
                                      │ (memory allocated)
                                      ▼
    ┌─────────────────────────────────────────────────────────────────┐
    │                                                                 │
    │ preempted      ┌───────────────┐      scheduled  ┌───────────┐ │
    │ (timer)        │               │◄────────────────│           │ │
    │ ┌─────────────►│     READY     │                 │  RUNNING  │ │
    │ │              │   (in queue)  │────────────────►│  (on CPU) │ │
    │ │              │               │   dispatcher    │           │ │
    │ │              └───────────────┘                 └─────┬─────┘ │
    │ │                     ▲                                │       │
    │ │                     │                                │       │
    │ │              I/O complete                     I/O request    │
    │ │              event occurs                    wait(), sleep() │
    │ │              signal received                        │       │
    │ │                     │                                │       │
    │ │              ┌──────┴──────┐                         │       │
    │ │              │             │◄────────────────────────┘       │
    │ │              │   WAITING   │                                 │
    │ │              │  (blocked)  │                                 │
    │ │              │             │                                 │
    │ │              └─────────────┘                                 │
    │ │                                                              │
    └─┼──────────────────────────────────────────────────────────────┘
      │                                │
      │ exit() / return               ▼
      │                        ┌───────────────┐
      │                        │    ZOMBIE     │ (waiting for parent)
      │                        └───────┬───────┘
      │                                │ parent calls wait()
      │                                ▼
      │                        ┌───────────────┐
      └───────────────────────►│  TERMINATED   │
                               │ (PCB freed)   │
                               └───────────────┘
```

---

## Part 4: A Timeline View

Let's see 100ms in the life of your computer:

```
Time(ms)  CPU          Event                    Ready Queue
────────────────────────────────────────────────────────────────────
0         Chrome       Chrome running           [VSCode, Spotify]

10        Chrome→      Timer interrupt!         [VSCode, Spotify, Chrome]
          VSCode       Scheduler: pick VSCode
                       Dispatcher: switch

15        VSCode       VSCode calls read()      [Spotify, Chrome]
          →Spotify     VSCode → WAITING
                       Scheduler: pick Spotify

25        Spotify→     Timer interrupt!         [Chrome, Spotify]
          Chrome

30        Chrome       Chrome calls sleep(50)   [Spotify]
          →Spotify     Chrome → WAITING

35        Spotify      Disk interrupt!          [Spotify, VSCode]
                       VSCode → READY
                       (Spotify continues)

45        Spotify→     Timer interrupt!         [VSCode, Spotify]
          VSCode

55        VSCode       VSCode calls write()     [Spotify]
          →Spotify     VSCode → WAITING

65        Spotify→     Timer interrupt!         [Spotify]
          Spotify      (no one else ready!)

75        Spotify      Disk interrupt!          [Spotify, VSCode]
                       VSCode → READY

80        Spotify      Timer interrupt          [Spotify, Chrome, VSCode]
          →Chrome      Chrome timer expired
                       Chrome → READY

... and so on forever ...
```

---

## Part 5: How Components Communicate

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              KERNEL                                      │
│                                                                         │
│   ┌─────────────┐         ┌─────────────┐         ┌─────────────┐      │
│   │  INTERRUPT  │────────►│  SCHEDULER  │────────►│ DISPATCHER  │      │
│   │   HANDLER   │ "need   │             │ "run    │             │      │
│   │             │  new    │ Decides who │  this   │ Does the    │      │
│   │ Catches all │  proc"  │ runs next   │  PID"   │ switching   │      │
│   │ interrupts  │         │             │         │             │      │
│   └──────┬──────┘         └──────┬──────┘         └──────┬──────┘      │
│          │                       │                       │              │
│          │                       │                       │              │
│          ▼                       ▼                       ▼              │
│   ┌──────────────────────────────────────────────────────────────┐     │
│   │                      PROCESS TABLE                            │     │
│   │                                                               │     │
│   │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐             │     │
│   │  │PCB 1234 │ │PCB 1100 │ │PCB 800  │ │PCB 500  │  ...        │     │
│   │  │Chrome   │ │VSCode   │ │Spotify  │ │Terminal │             │     │
│   │  │READY    │ │WAITING  │ │RUNNING  │ │READY    │             │     │
│   │  └─────────┘ └─────────┘ └─────────┘ └─────────┘             │     │
│   │                                                               │     │
│   └──────────────────────────────────────────────────────────────┘     │
│                                                                         │
│   ┌──────────────────┐    ┌──────────────────┐                         │
│   │    READY QUEUE   │    │  WAITING QUEUES  │                         │
│   │                  │    │                  │                         │
│   │ [1234]→[500]→∅   │    │ Disk: [1100]→∅   │                         │
│   │                  │    │ Network: [ ]     │                         │
│   │                  │    │ Keyboard: [ ]    │                         │
│   └──────────────────┘    └──────────────────┘                         │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### Data Flow for a Timer Interrupt:

```
1. HARDWARE: Timer fires
       │
       ▼
2. CPU: Traps to kernel, saves PC & registers
       │
       ▼
3. INTERRUPT HANDLER:
   - Identifies: timer interrupt
   - Saves full state to current PCB
   - Calls scheduler()
       │
       ▼
4. SCHEDULER:
   - Current process → back of ready queue (RR)
   - Picks front of ready queue
   - Returns: "switch to PID X"
       │
       ▼
5. DISPATCHER:
   - Loads PCB for PID X
   - Restores all registers
   - Loads page table
   - Switches to user mode
   - Jumps to saved PC
       │
       ▼
6. USER PROCESS: Continues running, unaware anything happened!
```

---

## Part 6: Preemptive vs Non-Preemptive (Visual)

### Non-Preemptive (Cooperative)

```
Process A: ████████████████████████████████│ (runs until done or blocks)
                                           │
Process B:                                 │███████████████
                                                          │
Process C:                                                │████████████

If A doesn't yield, B and C STARVE!
Old Mac OS, Windows 3.1 worked this way.
```

### Preemptive (Modern)

```
Timer:    │    │    │    │    │    │    │    │    │    │
          ▼    ▼    ▼    ▼    ▼    ▼    ▼    ▼    ▼    ▼

Process A: ████     ████          ████          ████
Process B:     ████     ████               ████     ████
Process C:               ████████████████

Even if A never yields, B and C get CPU time!
Fair sharing, but more context switch overhead.
```

---

## Part 7: Putting It All Together

### The Key Insight

```
The OS is an EVENT-DRIVEN system:

Events trigger handlers → Handlers may trigger scheduling →
Scheduling triggers dispatching → Back to user code

┌─────────┐     ┌─────────┐     ┌─────────┐     ┌─────────┐
│ Event   │────►│ Handler │────►│Scheduler│────►│Dispatch │────► Run
│ Occurs  │     │  Runs   │     │ Decides │     │ Switches│     Process
└─────────┘     └─────────┘     └─────────┘     └─────────┘

Events include:
- Timer interrupt (regular heartbeat, ~100-1000 Hz)
- I/O completion (disk, network, keyboard)
- System calls (process requests OS service)
- Exceptions (page fault, divide by zero)
- Signals (SIGTERM, SIGKILL)
```

### Why This Design?

```
Alternative 1: One process runs until done
  Problem: No multitasking, one hung process = dead system

Alternative 2: Each process gets fixed time, checked by... who?
  Problem: No one to enforce it!

Solution: Hardware timer + OS handler
  - Timer is EXTERNAL to any process
  - Timer FORCES CPU back to kernel
  - Kernel (trusted code) decides what runs next
  - No process can hog CPU (unless kernel is buggy)
```

---

## Quick Reference Card

```
┌────────────────────────────────────────────────────────────────────┐
│                    COMPONENT QUICK REFERENCE                        │
├────────────────────────────────────────────────────────────────────┤
│ PCB (Process Control Block)                                        │
│   - One per process                                                │
│   - Contains: state, registers, memory info, files, priority       │
│   - Lives in kernel memory                                         │
├────────────────────────────────────────────────────────────────────┤
│ Process Table                                                      │
│   - Array/list of all PCBs                                         │
│   - Indexed by PID                                                 │
│   - Fixed size on some systems (max processes)                     │
├────────────────────────────────────────────────────────────────────┤
│ Scheduler                                                          │
│   - Algorithm that picks next process                              │
│   - Called on: timer interrupt, I/O request, process exit          │
│   - Examples: FCFS, SJF, RR, Priority, MLFQ                        │
├────────────────────────────────────────────────────────────────────┤
│ Dispatcher                                                         │
│   - Performs the actual context switch                             │
│   - Loads registers, page table, jumps to code                     │
│   - Very fast (~1-10 μs)                                           │
├────────────────────────────────────────────────────────────────────┤
│ Context Switch                                                     │
│   - Save state of old process                                      │
│   - Load state of new process                                      │
│   - Includes: registers, PC, SP, page table base                   │
│   - Overhead: ~1-10 μs (but adds up!)                              │
├────────────────────────────────────────────────────────────────────┤
│ Ready Queue                                                        │
│   - Processes waiting for CPU                                      │
│   - Structure depends on scheduling algorithm                      │
│   - RR: simple FIFO queue                                          │
│   - Priority: multiple queues or heap                              │
├────────────────────────────────────────────────────────────────────┤
│ Wait Queues                                                        │
│   - Processes waiting for specific events                          │
│   - One queue per device/resource                                  │
│   - Disk queue, network queue, semaphore queue, etc.               │
└────────────────────────────────────────────────────────────────────┘
```

---

## Test Your Understanding

1. **Process P calls `read()` from disk. What happens to its state?**
   <details><summary>Answer</summary>
   RUNNING → WAITING. It's added to the disk wait queue. Scheduler is called to pick another process.
   </details>

2. **Timer fires while process P is running. What sequence of events occurs?**
   <details><summary>Answer</summary>
   1. Interrupt handler saves P's state to its PCB
   2. Scheduler picks next process (say Q)
   3. P's state: RUNNING → READY, added to ready queue
   4. Dispatcher loads Q's state
   5. Q runs (READY → RUNNING)
   </details>

3. **What's the difference between scheduler and dispatcher?**
   <details><summary>Answer</summary>
   Scheduler = brain (decides WHO). Dispatcher = hands (does the WORK).
   Scheduler runs an algorithm. Dispatcher just loads registers and jumps.
   </details>

4. **Why can't a user process prevent being preempted?**
   <details><summary>Answer</summary>
   The timer is hardware - it FORCES an interrupt regardless of what user code is doing. The CPU hardware automatically switches to kernel mode and jumps to the interrupt handler. User code cannot disable this (without privilege).
   </details>

---

*Now you see how the pieces dance together. Every time you move your mouse or type a key, this entire ballet executes in microseconds.*
