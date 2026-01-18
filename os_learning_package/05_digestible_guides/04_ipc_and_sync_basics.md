# Inter-Process Communication & Synchronization Basics

## A Fun, Digestible Guide to How Processes Talk and Play Nice Together

---

## Table of Contents
1. [Why Processes Need to Communicate](#why-processes-need-to-communicate)
2. [IPC Methods](#ipc-methods-the-communication-toolkit)
3. [Race Conditions](#race-conditions-the-last-cookie-problem)
4. [The Critical Section Problem](#the-critical-section-problem)
5. [Requirements for Solving the Critical Section](#the-three-golden-rules)
6. [Test Yourself](#test-yourself)

---

## Why Processes Need to Communicate

### The Analogy: A Restaurant Kitchen

Imagine a busy restaurant kitchen. You have:
- **The Chef** (Process 1) - prepares main dishes
- **The Sous Chef** (Process 2) - prepares sauces
- **The Pastry Chef** (Process 3) - makes desserts

These chefs need to:
1. **Share information** - "The steak is ready, add the sauce!"
2. **Coordinate activities** - "Don't plate the dessert until the main course is served!"
3. **Avoid conflicts** - "Only one person can use the oven at a time!"

Without communication, you'd have chaos: cold steaks, sauces on desserts, and two people fighting over the oven.

```
    KITCHEN (Operating System)
    +-----------------------------------------+
    |                                         |
    |   [Chef]  <---> [Sous Chef]             |
    |      \           /                      |
    |       \         /                       |
    |        v       v                        |
    |     [Shared Oven]  <--- Only one        |
    |           ^             can use!        |
    |           |                             |
    |    [Pastry Chef]                        |
    |                                         |
    +-----------------------------------------+
```

### In Computer Terms

Processes need to communicate to:
- **Share data** between related tasks
- **Coordinate execution** of dependent operations
- **Prevent conflicts** when accessing shared resources

---

## IPC Methods: The Communication Toolkit

### Overview: Two Main Approaches

```
    +------------------+         +------------------+
    |  SHARED MEMORY   |         | MESSAGE PASSING  |
    +------------------+         +------------------+
    |                  |         |                  |
    | [P1]----+        |         | [P1]---->Kernel  |
    |         |        |         |            |     |
    |         v        |         |            v     |
    |    [Shared]      |         |          [P2]    |
    |    [Memory]      |         |                  |
    |         ^        |         | Slower but       |
    |         |        |         | Safer!           |
    | [P2]----+        |         |                  |
    |                  |         |                  |
    | Fast but needs   |         |                  |
    | coordination!    |         |                  |
    +------------------+         +------------------+
```

---

### 1. Pipes: The Plumbing of IPC

**Analogy: A Pneumatic Tube System**

Remember those tubes at bank drive-throughs? You put something in one end, and it shoots out the other. That's a pipe!

```
    Process A                              Process B
    (Writer)                               (Reader)
       |                                      ^
       v                                      |
    +------------------------------------------+
    |  ========================================>  |  <-- Data flows ONE way
    +------------------------------------------+
                     PIPE
```

**Key Characteristics:**
- **Unidirectional** - Data flows one way (use two pipes for two-way communication)
- **FIFO** - First In, First Out (like a queue at a coffee shop)
- **Blocking** - Reader waits if pipe is empty; writer waits if pipe is full

**Code Example (C - Unix Pipe):**

```c
#include <stdio.h>
#include <unistd.h>
#include <string.h>

int main() {
    int pipefd[2];  // pipefd[0] = read end, pipefd[1] = write end
    char buffer[100];

    pipe(pipefd);  // Create the pipe

    if (fork() == 0) {
        // Child process: READ from pipe
        close(pipefd[1]);  // Close unused write end
        read(pipefd[0], buffer, sizeof(buffer));
        printf("Child received: %s\n", buffer);
        close(pipefd[0]);
    } else {
        // Parent process: WRITE to pipe
        close(pipefd[0]);  // Close unused read end
        char *message = "Hello from parent!";
        write(pipefd[1], message, strlen(message) + 1);
        close(pipefd[1]);
    }
    return 0;
}
```

**Real-World Example:**
```bash
# Linux command pipeline - each | is a pipe!
ps aux | grep "chrome" | wc -l
#  |         |            |
#  v         v            v
# List    Filter for    Count
# procs   "chrome"      lines
```

---

### 2. Shared Memory: The Community Bulletin Board

**Analogy: A Whiteboard in a Shared Office**

Imagine a whiteboard in a shared office. Anyone can walk up and write on it or read from it. Super fast! But if two people try to write at the same time... chaos ensues.

```
    +---------------------------------------------------+
    |              SHARED MEMORY REGION                 |
    |   +-------------------------------------------+   |
    |   |  "Current Temperature: 72F"               |   |
    |   |  "Meeting at 3pm"                         |   |
    |   |  "Pizza in break room"                    |   |
    |   +-------------------------------------------+   |
    |         ^            ^            ^               |
    |         |            |            |               |
    |      [Proc A]    [Proc B]     [Proc C]            |
    |      (writes)    (reads)      (writes)            |
    |                                                   |
    |   DANGER: A and C writing simultaneously!         |
    +---------------------------------------------------+
```

**Characteristics:**
- **Fastest IPC method** - No kernel involvement after setup
- **Requires synchronization** - Must use semaphores/mutexes to prevent conflicts
- **Shared memory region** - Allocated by the kernel, accessible by multiple processes

**Code Example (C - POSIX Shared Memory):**

```c
#include <stdio.h>
#include <sys/mman.h>
#include <fcntl.h>
#include <unistd.h>
#include <string.h>

int main() {
    const char *name = "/my_shared_memory";
    const int SIZE = 4096;

    // Create shared memory object
    int shm_fd = shm_open(name, O_CREAT | O_RDWR, 0666);
    ftruncate(shm_fd, SIZE);

    // Map shared memory
    char *ptr = mmap(0, SIZE, PROT_READ | PROT_WRITE, MAP_SHARED, shm_fd, 0);

    // Write to shared memory
    sprintf(ptr, "Hello from shared memory!");

    printf("Message written: %s\n", ptr);

    // Cleanup
    munmap(ptr, SIZE);
    shm_unlink(name);

    return 0;
}
```

---

### 3. Message Queues: The Post Office

**Analogy: A Mailroom with Labeled Slots**

Think of a post office with numbered mailboxes. You can send a message to box #5, and whoever checks box #5 will get it. Messages are organized and labeled!

```
         MESSAGE QUEUE
    +----------------------+
    | Msg 1: "Do task A"   |  <-- Process X sends
    +----------------------+
    | Msg 2: "Results: 42" |  <-- Process Y sends
    +----------------------+
    | Msg 3: "Error!"      |  <-- Process Z sends
    +----------------------+
            |
            v
    Process W reads messages
    in order (or by type!)
```

**Characteristics:**
- **Asynchronous** - Sender doesn't wait for receiver
- **Typed messages** - Can filter by message type
- **Persistent** - Messages stay until read (even if sender terminates)

**Code Example (Python - Using multiprocessing Queue):**

```python
from multiprocessing import Process, Queue

def sender(queue):
    messages = ["Hello", "World", "Done"]
    for msg in messages:
        queue.put(msg)
        print(f"Sent: {msg}")

def receiver(queue):
    while True:
        msg = queue.get()
        print(f"Received: {msg}")
        if msg == "Done":
            break

if __name__ == "__main__":
    queue = Queue()

    p1 = Process(target=sender, args=(queue,))
    p2 = Process(target=receiver, args=(queue,))

    p1.start()
    p2.start()

    p1.join()
    p2.join()
```

---

### 4. Signals: The Emergency Intercom

**Analogy: Fire Alarm System**

Signals are like emergency notifications. When the fire alarm (SIGKILL) goes off, you drop everything and evacuate. No negotiation, no waiting.

```
    COMMON SIGNALS
    +------------------+--------------------------------+
    | Signal           | What it means                  |
    +------------------+--------------------------------+
    | SIGINT  (2)      | "Interrupt!" (Ctrl+C)          |
    | SIGKILL (9)      | "DIE NOW!" (cannot be ignored) |
    | SIGTERM (15)     | "Please terminate gracefully"  |
    | SIGSTOP (19)     | "Freeze! Don't move!"          |
    | SIGCONT (18)     | "Okay, continue..."            |
    | SIGSEGV (11)     | "You touched bad memory!"      |
    +------------------+--------------------------------+
```

**Characteristics:**
- **Asynchronous notifications** - Can arrive at any time
- **Limited information** - Just a number (signal type)
- **Can be caught** - Most signals can be handled (except SIGKILL and SIGSTOP)

**Code Example (C - Signal Handling):**

```c
#include <stdio.h>
#include <signal.h>
#include <unistd.h>

void handle_sigint(int sig) {
    printf("\nCaught signal %d (SIGINT)! Cleaning up...\n", sig);
    // Perform cleanup here
    _exit(0);
}

int main() {
    // Register signal handler
    signal(SIGINT, handle_sigint);

    printf("Running... Press Ctrl+C to interrupt\n");

    while(1) {
        printf("Working...\n");
        sleep(1);
    }

    return 0;
}
```

---

### IPC Methods Comparison

```
+----------------+----------+------------+-------------+---------------+
| Method         | Speed    | Complexity | Data Size   | Best For      |
+----------------+----------+------------+-------------+---------------+
| Pipes          | Medium   | Low        | Stream      | Parent-child  |
| Shared Memory  | Fastest  | High       | Large       | High-speed    |
| Message Queues | Medium   | Medium     | Structured  | Async msgs    |
| Signals        | Fast     | Low        | Tiny (int)  | Notifications |
+----------------+----------+------------+-------------+---------------+
```

---

## Race Conditions: The Last Cookie Problem

### The Analogy

You and your roommate both see ONE cookie left in the jar. You both reach for it at the same time...

```
    THE LAST COOKIE SCENARIO

    Time 0:  Cookie Jar has 1 cookie

             You                          Roommate
              |                              |
              v                              v
    Time 1:  "I see 1 cookie!"         "I see 1 cookie!"
              |                              |
              v                              v
    Time 2:  *reaches for cookie*      *reaches for cookie*
              |                              |
              v                              v
    Time 3:  "Got it!"                 "Got it!"
              |                              |
              v                              v

    RESULT: Someone gets a cookie, someone gets disappointment,
            and both think the jar should be empty but WHO KNOWS
            what the actual state is!
```

### Definition

A **race condition** occurs when:
- Two or more processes access shared data simultaneously
- At least one process modifies the data
- The final result depends on the timing/order of execution

### The Classic Bank Account Example

```
    Initial Balance: $100

    You (Process 1): Deposit $50
    ATM (Process 2): Withdraw $30

    Expected Final Balance: $100 + $50 - $30 = $120

    BUT WHAT ACTUALLY HAPPENS?
```

**Without synchronization:**

```
         TIMELINE OF DISASTER

    Time    Process 1 (Deposit)     Process 2 (Withdraw)     Actual Balance
    ----    -------------------     --------------------     --------------
     0                                                           $100

     1      Read balance: $100                                   $100

     2                              Read balance: $100           $100

     3      Calculate: 100+50=150                                $100

     4                              Calculate: 100-30=70         $100

     5      Write balance: $150                                  $150

     6                              Write balance: $70           $70  <-- WRONG!

    FINAL: $70 instead of $120! You lost $50!
```

### Code Example: Race Condition in Action

```python
import threading
import time

# Shared resource
balance = 100

def deposit(amount):
    global balance
    # Simulating read-modify-write (non-atomic operation)
    current = balance          # READ
    time.sleep(0.001)          # Simulate some processing (allows race)
    balance = current + amount # WRITE
    print(f"Deposited {amount}, balance is now {balance}")

def withdraw(amount):
    global balance
    current = balance          # READ
    time.sleep(0.001)          # Simulate some processing
    balance = current - amount # WRITE
    print(f"Withdrew {amount}, balance is now {balance}")

# Create threads that will race
threads = []
for i in range(5):
    threads.append(threading.Thread(target=deposit, args=(10,)))
    threads.append(threading.Thread(target=withdraw, args=(10,)))

# Start all threads
for t in threads:
    t.start()

# Wait for completion
for t in threads:
    t.join()

print(f"\nFinal balance: {balance}")
print("Expected balance: 100 (5 deposits and 5 withdrawals of $10 each)")
print("If they don't match, you witnessed a RACE CONDITION!")
```

**Run this multiple times - you'll get different results!**

### ASCII Diagram: Race Condition Step by Step

```
    PROCESS A                    SHARED DATA                    PROCESS B
    (counter++)                  counter = 5                    (counter++)

    +-----------+               +------------+                +-----------+
    | 1. READ   |<--------------|   [  5  ]  |                |           |
    | temp = 5  |               +------------+                |           |
    +-----------+                                             +-----------+
         |                                                         |
         |                      +------------+                     |
         |                      |   [  5  ]  |--------------->| 2. READ   |
         |                      +------------+                | temp = 5  |
         |                                                    +-----------+
         v                                                         |
    +-----------+                                                  |
    | 3. temp++ |                                                  v
    | temp = 6  |                                             +-----------+
    +-----------+                                             | 4. temp++ |
         |                                                    | temp = 6  |
         v                                                    +-----------+
    +-----------+               +------------+                     |
    | 5. WRITE  |-------------->|   [  6  ]  |                     |
    +-----------+               +------------+                     v
                                                              +-----------+
                                +------------+                | 6. WRITE  |
                                |   [  6  ]  |<---------------+-----------+
                                +------------+

    EXPECTED: counter = 7
    ACTUAL:   counter = 6
    LOST UPDATE!
```

### Consequences of Race Conditions

| Problem | Example |
|---------|---------|
| **Data Corruption** | Bank balance becomes incorrect |
| **Inconsistent State** | Database shows conflicting information |
| **Security Vulnerabilities** | Authentication bypassed (TOCTOU attacks) |
| **System Crashes** | Critical data structures corrupted |
| **Heisenbugs** | Bugs that disappear when you try to debug them |

---

## The Critical Section Problem

### The Analogy: The Shared Bathroom

Your apartment has one bathroom (shared resource). Multiple roommates (processes) need to use it. The rules:

1. **Only one person in the bathroom at a time** (mutual exclusion)
2. **If it's free and someone needs it, they can enter** (progress)
3. **No one should wait forever while others keep cutting in line** (bounded waiting)

```
    THE BATHROOM PROTOCOL

    +------------------+
    |    BATHROOM      |
    |   (Critical      |
    |    Section)      |
    |                  |
    |   [Occupied]     |
    +--------+---------+
             |
             | Door (Entry Section)
             |
    +--------+---------+
    |  WAITING AREA    |
    |                  |
    |  [A] [B] [C]     |  <-- Processes waiting
    |                  |
    +------------------+

    RULES:
    1. Check if occupied (Entry Section)
    2. Use bathroom (Critical Section)
    3. Signal you're done (Exit Section)
    4. Go about your day (Remainder Section)
```

### Structure of the Critical Section

```
    +------------------------------------------+
    |           ENTRY SECTION                  |
    |   - Request permission to enter          |
    |   - Acquire lock/semaphore               |
    |   - Wait if someone else is inside       |
    +------------------------------------------+
                      |
                      v
    +------------------------------------------+
    |         CRITICAL SECTION                 |
    |   - Access shared resources              |
    |   - Modify shared variables              |
    |   - ONLY ONE PROCESS HERE AT A TIME      |
    +------------------------------------------+
                      |
                      v
    +------------------------------------------+
    |           EXIT SECTION                   |
    |   - Release lock/semaphore               |
    |   - Signal others can enter              |
    +------------------------------------------+
                      |
                      v
    +------------------------------------------+
    |         REMAINDER SECTION                |
    |   - Everything else                      |
    |   - Non-critical code                    |
    +------------------------------------------+
```

### Code Template

```c
do {
    // =====================================
    // ENTRY SECTION
    // =====================================
    acquire_lock();  // Request permission

    // =====================================
    // CRITICAL SECTION
    // =====================================
    // Access shared resources here
    // Only ONE process can be here!
    shared_counter++;

    // =====================================
    // EXIT SECTION
    // =====================================
    release_lock();  // Let others in

    // =====================================
    // REMAINDER SECTION
    // =====================================
    // Do other non-critical work

} while (TRUE);
```

---

## The Three Golden Rules

To solve the critical section problem, your solution MUST satisfy ALL THREE requirements:

### 1. Mutual Exclusion (Safety)

> **"Only one in the bathroom at a time!"**

```
    MUTUAL EXCLUSION REQUIREMENT

    CORRECT:                         VIOLATION:

    +----------+                     +----------+
    | CRITICAL |                     | CRITICAL |
    | SECTION  |                     | SECTION  |
    |          |                     |          |
    |   [P1]   |  Only one!          | [P1][P2] |  TWO AT ONCE!
    |          |                     |          |
    +----------+                     +----------+
         OK                              BAD!
```

**Rule:** If process Pi is executing in its critical section, no other process can be executing in their critical section.

### 2. Progress (Liveness)

> **"If nobody's using it and someone wants in, let them in!"**

```
    PROGRESS REQUIREMENT

    CORRECT:                         VIOLATION:

    +----------+  Empty!             +----------+  Empty!
    | CRITICAL |                     | CRITICAL |
    | SECTION  |                     | SECTION  |
    |          |                     |          |
    |  (free)  |                     |  (free)  |
    +----------+                     +----------+
         ^                                X
         |                                |
        [P1] "I want in!"            [P1] "I want in but..."
         |                                |
         v                                | (stuck forever)
      ENTERS!                          BLOCKED!
         OK                              BAD!
```

**Rule:** If no process is in the critical section and some processes wish to enter, the selection of the next process cannot be postponed indefinitely.

### 3. Bounded Waiting (Fairness)

> **"You can't keep cutting in line forever!"**

```
    BOUNDED WAITING REQUIREMENT

    CORRECT:                         VIOLATION:

    Waiting Queue:                   Waiting Queue:

    [P1] -> [P2] -> [P3]             [P1] (been waiting 999 times!)
      |                                |
      v                                | (P2, P3 keep jumping ahead)
    Each gets a turn!                  v
                                     [P1] never gets in!
         OK                              BAD! (Starvation)
```

**Rule:** There must be a bound on the number of times other processes are allowed to enter their critical sections after a process has made a request and before that request is granted.

### All Three Together

```
    +------------------------------------------------------------------+
    |                  SOLVING THE CRITICAL SECTION                     |
    +------------------------------------------------------------------+
    |                                                                   |
    |   Requirement        Question to Ask              Ensures         |
    |   -----------        ---------------              -------         |
    |                                                                   |
    |   1. MUTUAL          "Can two processes be       No data          |
    |      EXCLUSION        in CS at same time?"       corruption       |
    |                       Answer: NO!                                 |
    |                                                                   |
    |   2. PROGRESS        "If CS is free, can a       No deadlock      |
    |                       process enter?"                             |
    |                       Answer: YES!                                |
    |                                                                   |
    |   3. BOUNDED         "Will every waiting         No starvation    |
    |      WAITING          process eventually                          |
    |                       get in?"                                    |
    |                       Answer: YES!                                |
    |                                                                   |
    +------------------------------------------------------------------+
```

### Solution Example: Using a Mutex

```python
import threading

# Shared resource
counter = 0
lock = threading.Lock()  # Our mutex

def safe_increment():
    global counter

    # ENTRY SECTION
    lock.acquire()  # Wait until lock is available

    # CRITICAL SECTION (protected!)
    temp = counter
    temp = temp + 1
    counter = temp

    # EXIT SECTION
    lock.release()  # Let others in

    # REMAINDER SECTION
    # (other non-critical work here)

# Create many threads
threads = [threading.Thread(target=safe_increment) for _ in range(1000)]

# Start all threads
for t in threads:
    t.start()

# Wait for all to complete
for t in threads:
    t.join()

print(f"Final counter: {counter}")
print("Expected: 1000")
print("With mutex, it's ALWAYS 1000!")
```

---

## Real-World Analogy Summary

| Concept | Analogy |
|---------|---------|
| **Process** | Person/worker |
| **Shared Resource** | Bathroom, printer, cookie jar |
| **Race Condition** | Two people grabbing last cookie |
| **Critical Section** | Bathroom while in use |
| **Mutual Exclusion** | "Occupied" sign on bathroom |
| **Progress** | "If bathroom is free, you can enter" |
| **Bounded Waiting** | "Maximum 5 people can cut ahead" |
| **Mutex** | Bathroom lock |
| **Semaphore** | Bathroom with n stalls |

---

## Test Yourself

### Question 1: IPC Methods

What IPC method would be best for a high-speed video processing pipeline where one process decodes frames and another applies filters?

<details>
<summary>Click to reveal answer</summary>

**Answer: Shared Memory**

Shared memory is the fastest IPC method because after the initial setup, there's no kernel involvement. For video processing where you're passing large frames (potentially megabytes per frame at high frame rates), shared memory avoids the overhead of copying data through the kernel.

However, you'll need to implement synchronization (like semaphores) to ensure the filter process doesn't read a frame while the decoder is still writing it.

</details>

---

### Question 2: Race Condition Identification

```python
balance = 1000

# Thread A
def withdraw_100():
    global balance
    if balance >= 100:
        balance = balance - 100

# Thread B
def withdraw_100():
    global balance
    if balance >= 100:
        balance = balance - 100
```

Can a race condition occur? What could go wrong?

<details>
<summary>Click to reveal answer</summary>

**Answer: Yes, a race condition can occur!**

Scenario: balance = 100, both threads run

1. Thread A checks: `balance >= 100`? Yes (100 >= 100)
2. Thread B checks: `balance >= 100`? Yes (still 100 >= 100)
3. Thread A executes: `balance = 100 - 100 = 0`
4. Thread B executes: `balance = 0 - 100 = -100`

**Result:** Balance becomes -100, which should be impossible!

This is a **Time-of-Check to Time-of-Use (TOCTOU)** vulnerability. The check (if statement) and the use (withdrawal) are not atomic.

**Fix:** Use a mutex to make the check and withdrawal atomic:
```python
lock = threading.Lock()

def withdraw_100():
    global balance
    with lock:  # Atomic block
        if balance >= 100:
            balance = balance - 100
```

</details>

---

### Question 3: Critical Section Requirements

A solution uses a simple turn-taking approach:

```c
// Shared variable
int turn = 0;

// Process 0
while (turn != 0);  // Wait
// Critical section
turn = 1;

// Process 1
while (turn != 1);  // Wait
// Critical section
turn = 0;
```

Which of the three requirements does this violate?

<details>
<summary>Click to reveal answer</summary>

**Answer: This solution violates PROGRESS**

Here's why:
- Process 0 runs, enters CS, sets turn = 1
- Process 0 wants to enter CS again
- Process 0 waits for turn == 0
- BUT Process 1 is not interested in entering the CS!
- Process 0 waits FOREVER even though CS is free

The problem is that Process 0 needs Process 1's "permission" (turn change) to enter, even when Process 1 doesn't want to use the resource.

**Progress rule states:** If no process is in the CS and some process wants to enter, the selection cannot be postponed indefinitely. Here, P0 is postponed indefinitely because P1 isn't participating.

This solution DOES satisfy:
- Mutual Exclusion: Only one process can have turn match their ID
- Bounded Waiting: Strict alternation means each waits at most one turn

</details>

---

### Question 4: Signal Scenarios

Match each scenario with the appropriate signal:

1. User presses Ctrl+C
2. Process tries to access invalid memory
3. Administrator needs to forcefully terminate a hung process
4. Parent process wants to pause a child process

<details>
<summary>Click to reveal answer</summary>

**Answers:**

1. **Ctrl+C** -> `SIGINT` (Signal 2)
   - Interrupt signal, can be caught and handled

2. **Invalid memory access** -> `SIGSEGV` (Signal 11)
   - Segmentation fault, indicates memory violation

3. **Force terminate** -> `SIGKILL` (Signal 9)
   - Cannot be caught or ignored, immediately terminates

4. **Pause child** -> `SIGSTOP` (Signal 19)
   - Cannot be caught, suspends the process until SIGCONT

</details>

---

### Question 5: Design Challenge

You're designing a print spooler system where:
- Multiple applications can submit print jobs
- Only one job can print at a time
- Jobs should print in the order they were submitted

What IPC mechanisms would you use and why?

<details>
<summary>Click to reveal answer</summary>

**Answer: Message Queue + Mutex**

**Design:**

1. **Message Queue** for job submission:
   - Applications send print jobs to a message queue
   - Jobs include: document data, priority, timestamp
   - FIFO ordering naturally preserves submission order
   - Asynchronous: applications don't wait for printing to complete

2. **Mutex** for printer access:
   - Print spooler daemon holds mutex while printing
   - Ensures only one job prints at a time
   - Provides mutual exclusion for the printer hardware

**Why not just shared memory?**
- Would need complex synchronization for the job queue
- Message queues already provide FIFO ordering
- Easier to handle variable-size documents

**Architecture:**
```
[App 1] --\
[App 2] ----> [Message Queue] ---> [Spooler Daemon] ---> [Printer]
[App 3] --/                              |
                                    [Mutex Lock]
```

</details>

---

### Question 6: True or False

Mark each statement as True or False:

1. Shared memory is slower than message passing because it requires kernel involvement.
2. A race condition always causes incorrect results.
3. SIGKILL can be caught and handled by a process.
4. Mutual exclusion alone is sufficient to solve the critical section problem.
5. Pipes provide bidirectional communication by default.

<details>
<summary>Click to reveal answers</summary>

1. **FALSE** - Shared memory is FASTER because after setup, it doesn't require kernel involvement. Message passing involves the kernel for every message.

2. **FALSE** - Race conditions CAN cause incorrect results, but don't ALWAYS. Sometimes the execution order happens to be correct by luck. This is what makes them dangerous - they're intermittent and hard to reproduce (heisenbugs).

3. **FALSE** - SIGKILL (signal 9) CANNOT be caught, blocked, or ignored. It immediately terminates the process. SIGTERM can be caught.

4. **FALSE** - Mutual exclusion is ONE of THREE requirements. You also need Progress (no deadlock) and Bounded Waiting (no starvation). A solution with only mutual exclusion could cause processes to wait forever.

5. **FALSE** - Standard pipes are UNIDIRECTIONAL (one-way). For bidirectional communication, you need two pipes or use named pipes (FIFOs) or other mechanisms like sockets.

</details>

---

## Quick Reference Card

```
+================================================================+
|          IPC & SYNCHRONIZATION CHEAT SHEET                     |
+================================================================+

IPC METHODS
-----------
Pipes:          Unidirectional, parent-child, streaming data
Shared Memory:  Fastest, needs synchronization, large data
Message Queues: Async, structured messages, persistent
Signals:        Notifications, limited info, asynchronous

RACE CONDITION
--------------
Definition:     Multiple processes + shared data + timing dependency
Prevention:     Mutex, Semaphores, Atomic operations, Locks

CRITICAL SECTION STRUCTURE
--------------------------
1. Entry Section    -> Acquire lock
2. Critical Section -> Access shared resource (PROTECTED!)
3. Exit Section     -> Release lock
4. Remainder Section -> Non-critical code

THREE REQUIREMENTS
------------------
1. Mutual Exclusion -> Only one in CS at a time
2. Progress         -> If CS free, let someone in
3. Bounded Waiting  -> Everyone eventually gets a turn

COMMON MISTAKES
---------------
- Forgetting to release locks (causes deadlock)
- Assuming operations are atomic when they're not
- Not protecting ALL accesses to shared data
- Using the wrong IPC method for the use case

+================================================================+
```

---

## Further Reading

- Peterson's Algorithm - A classic solution for two-process mutual exclusion
- Semaphores (Dijkstra) - Generalized synchronization primitive
- Monitors - High-level synchronization construct
- Deadlock Detection and Prevention
- The Dining Philosophers Problem

---

*Happy coding, and may your processes always synchronize correctly!*
