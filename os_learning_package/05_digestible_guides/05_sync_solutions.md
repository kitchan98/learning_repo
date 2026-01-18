# Synchronization Solutions: From Chaos to Coordination

> **The Big Picture:** Imagine a kitchen with multiple chefs. Without coordination, two chefs might grab the same knife, add salt to the same pot twice, or bump into each other constantly. Synchronization solutions are the "kitchen rules" that keep everything running smoothly.

---

## Table of Contents

1. [The Problem We're Solving](#the-problem-were-solving)
2. [Software Solutions](#software-solutions)
   - [Peterson's Algorithm](#petersons-algorithm)
   - [Dekker's Algorithm](#dekkers-algorithm)
   - [Bakery Algorithm](#bakery-algorithm)
3. [Hardware Solutions](#hardware-solutions)
   - [Test-and-Set](#test-and-set)
   - [Compare-and-Swap](#compare-and-swap)
4. [Semaphores](#semaphores)
5. [Mutex vs Semaphore](#mutex-vs-semaphore)
6. [Monitors](#monitors)
7. [Solution Comparison](#solution-comparison)
8. [Test Yourself](#test-yourself)

---

## The Problem We're Solving

### The Critical Section Problem

```
    Process A                    Process B
        |                            |
        v                            v
   [Entry Section]            [Entry Section]
        |                            |
        v                            v
  +--------------+            +--------------+
  |   CRITICAL   |            |   CRITICAL   |  <-- DANGER ZONE!
  |   SECTION    |            |   SECTION    |      Only ONE allowed!
  +--------------+            +--------------+
        |                            |
        v                            v
   [Exit Section]             [Exit Section]
        |                            |
        v                            v
  [Remainder Section]        [Remainder Section]
```

### Three Requirements for Any Solution

| Requirement | Analogy | What It Means |
|-------------|---------|---------------|
| **Mutual Exclusion** | Single-occupancy bathroom | Only ONE process in critical section at a time |
| **Progress** | No permanently "Out of Order" signs | If no one's inside, someone waiting MUST get in |
| **Bounded Waiting** | No cutting in line forever | Every process gets its turn eventually |

---

## Software Solutions

### Peterson's Algorithm

> **Analogy:** Two polite roommates sharing one bathroom. Each has a "I want to use it" flag, and there's a shared "After you!" sign.

#### The Setup

```
Shared Variables:
+------------------+
| flag[0] = false  |  <-- Process 0's "I want in" flag
| flag[1] = false  |  <-- Process 1's "I want in" flag
| turn = 0 or 1    |  <-- "After you" indicator
+------------------+
```

#### How It Works

```
PETERSON'S ALGORITHM - Process i (where j = 1 - i)
=====================================================

// ENTRY SECTION: "I want in, but you go first if you want"
flag[i] = true           // Raise your hand: "I want the bathroom!"
turn = j                 // Be polite: "But you can go first"
while (flag[j] && turn == j):
    // Wait patiently while roommate wants it AND it's their turn
    busy_wait()

// CRITICAL SECTION
use_the_bathroom()       // You're in! Do your business

// EXIT SECTION
flag[i] = false          // Lower your hand: "I'm done!"
```

#### Visual Walkthrough

```
Time    Process 0              Shared State           Process 1
----    ---------              ------------           ---------
 T1     flag[0] = true         flag=[T,F] turn=?      (idle)
 T2     turn = 1               flag=[T,F] turn=1      (idle)
 T3     Check: flag[1]?        flag=[T,F] turn=1      (idle)
        FALSE! Enter CS!
 T4     [IN CRITICAL]          flag=[T,F] turn=1      flag[1] = true
 T5     [IN CRITICAL]          flag=[T,T] turn=0      turn = 0
 T6     [IN CRITICAL]          flag=[T,T] turn=0      Waiting... (flag[0] && turn==0)
 T7     flag[0] = false        flag=[F,T] turn=0      Still checking...
 T8     (done)                 flag=[F,T] turn=0      flag[0] is FALSE! Enter!
```

#### Why It's Clever

```
The "After You" Dance:
+-------------------+     +-------------------+
|    Process 0      |     |    Process 1      |
+-------------------+     +-------------------+
| "I want in"       |     | "I want in"       |
| "But YOU go first"|     | "But YOU go first"|
+-------------------+     +-------------------+
          \                     /
           \                   /
            v                 v
         +---------------------+
         |   turn = ???        |
         | Last one to say     |
         | "after you" waits!  |
         +---------------------+
```

#### Limitations

- Only works for **2 processes**
- **Busy waiting** (wastes CPU cycles spinning)
- Assumes **sequential consistency** (modern CPUs may reorder instructions!)

---

### Dekker's Algorithm

> **Analogy:** The first-ever bathroom sharing protocol! It evolved through 5 versions, each fixing a bug from the previous one.

#### The Evolution Story

```
Version 1: "Take Turns"
=======================
Problem: Strict alternation - if Process 0 doesn't need the bathroom,
         Process 1 can't go twice in a row!

     P0: "Your turn!"  -->  P1: "But I just went..."
                           P0: "Rules are rules!"

Version 2: "Flags After Entry"
==============================
Problem: Both check, both enter!

     P0: "Nobody's flag is up..." (enters)
     P1: "Nobody's flag is up..." (enters)  // COLLISION!

Version 3: "Flags Before Entry"
===============================
Problem: DEADLOCK!

     P0: "Raising my flag!"    P1: "Raising my flag!"
     P0: "Waiting for P1..."   P1: "Waiting for P0..."
     (Forever...)              (Forever...)

Version 4: "Polite Retry"
=========================
Problem: LIVELOCK! Both keep lowering flags simultaneously

     P0: "I'll lower mine..."  P1: "I'll lower mine..."
     P0: "Raising again..."    P1: "Raising again..."
     (Forever...)              (Forever...)

Version 5: "The Final Solution"
===============================
Combines flags + turn variable = SUCCESS!
```

#### Final Dekker's Algorithm

```
DEKKER'S ALGORITHM - Process i
==============================

flag[i] = true                    // "I want in!"

while (flag[j]):                  // While other wants in too...
    if (turn == j):               // If it's their turn...
        flag[i] = false           // Back off politely
        while (turn == j):        // Wait for my turn
            busy_wait()
        flag[i] = true            // Try again

// CRITICAL SECTION
do_critical_work()

// EXIT SECTION
turn = j                          // Give them next turn
flag[i] = false                   // "I'm done!"
```

#### The Key Insight

```
+------------------------------------------+
|  Dekker's "Favored Thread" Concept       |
+------------------------------------------+
|                                          |
|  When BOTH processes want in:            |
|                                          |
|  turn == 0?  -->  P0 enters, P1 waits    |
|  turn == 1?  -->  P1 enters, P0 waits    |
|                                          |
|  After exiting, turn switches!           |
|  This guarantees bounded waiting.        |
|                                          |
+------------------------------------------+
```

---

### Bakery Algorithm

> **Analogy:** Like taking a number at a bakery! Everyone grabs a ticket, smallest number gets served first.

#### The Setup

```
For N processes:
+------------------------+
| choosing[N] = {false}  |  <-- "Am I picking a number right now?"
| number[N] = {0}        |  <-- Everyone's ticket number (0 = not waiting)
+------------------------+
```

#### How It Works

```
BAKERY ALGORITHM - Process i
============================

// DOORWAY: Pick a ticket
choosing[i] = true
number[i] = 1 + max(number[0], number[1], ..., number[N-1])
choosing[i] = false

// WAITING ROOM: Wait for your turn
for j = 0 to N-1:
    // Wait while they're picking a number
    while (choosing[j]):
        busy_wait()

    // Wait while they have priority
    // Priority = lower ticket, or same ticket but lower ID
    while (number[j] != 0 && (number[j], j) < (number[i], i)):
        busy_wait()

// CRITICAL SECTION
serve_customer()

// EXIT: Throw away ticket
number[i] = 0
```

#### Ticket Comparison Rule

```
Lexicographic ordering: (ticket, processID)

Example: Who goes first?

  Process 0: ticket = 5    -->  (5, 0)
  Process 1: ticket = 3    -->  (3, 1)  <-- WINNER! (3 < 5)
  Process 2: ticket = 3    -->  (3, 2)

  Between P1 and P2 (same ticket):
  (3, 1) vs (3, 2)  -->  P1 wins! (1 < 2)
```

#### Visual Example

```
Time   P0              P1              P2              Numbers
----   --              --              --              -------
T1     choosing=T      (idle)          (idle)          [0,0,0]
T2     number=1        choosing=T      (idle)          [1,0,0]
T3     choosing=F      number=2        choosing=T      [1,2,0]
T4     Checking...     choosing=F      number=3        [1,2,3]
T5     IN CRITICAL     Waiting...      Waiting...      [1,2,3]
T6     number=0        Checking...     Waiting...      [0,2,3]
T7     (done)          IN CRITICAL     Waiting...      [0,2,3]
T8     (done)          number=0        Checking...     [0,0,3]
T9     (done)          (done)          IN CRITICAL     [0,0,3]
```

#### Why "Choosing" Flag Matters

```
WITHOUT choosing flag:
    P0: number[0] = 1 + max(...) = 5  (mid-assignment)
    P1: reads number[0] as garbage!   (race condition!)

WITH choosing flag:
    P0: choosing[0] = true
    P0: number[0] = ... (safe)
    P0: choosing[0] = false
    P1: waits until choosing[0] == false, THEN reads
```

---

## Hardware Solutions

> **Why Hardware?** Software solutions have a fatal flaw on modern CPUs: instruction reordering. Hardware provides **atomic** operations that execute as a single, uninterruptible unit.

### Test-and-Set

> **Analogy:** A magical light switch that tells you the old position when you flip it, all in one unbreakable motion.

#### The Atomic Operation

```
HARDWARE INSTRUCTION: test_and_set(lock)
========================================
// ALL OF THIS happens ATOMICALLY (cannot be interrupted!)

temp = lock        // Read the current value
lock = true        // Set it to true
return temp        // Return what it WAS
```

#### Using Test-and-Set

```
MUTUAL EXCLUSION WITH TEST-AND-SET
==================================

Shared: lock = false

Process i:
    // ENTRY
    while (test_and_set(&lock)):     // Keep trying until we get it
        busy_wait()                   // (was false, now true = we got it!)

    // CRITICAL SECTION
    do_work()

    // EXIT
    lock = false                      // Release the lock
```

#### Visual Trace

```
lock = false initially

P0                          P1                          lock
--                          --                          ----
test_and_set()              (idle)                      false
  returns false (got it!)                               true
  ENTERS CS                 test_and_set()              true
                              returns true (locked!)    true
  IN CRITICAL                 spins...                  true
                              spins...                  true
  lock = false                spins...                  false
  (exits)                   test_and_set()              false
                              returns false (got it!)   true
                              ENTERS CS                 true
```

### Compare-and-Swap (CAS)

> **Analogy:** "I'll only flip this switch IF it's currently in the position I expect. Otherwise, tell me what position it's actually in."

#### The Atomic Operation

```
HARDWARE INSTRUCTION: compare_and_swap(addr, expected, new_value)
=================================================================
// ATOMICALLY:

temp = *addr
if (temp == expected):
    *addr = new_value
return temp
```

#### Using Compare-and-Swap

```
MUTUAL EXCLUSION WITH CAS
=========================

Shared: lock = 0

Process i:
    // ENTRY
    while (compare_and_swap(&lock, 0, 1) != 0):
        busy_wait()     // Keep trying until we swap 0 -> 1

    // CRITICAL SECTION
    do_work()

    // EXIT
    lock = 0            // Release
```

#### CAS is More Powerful!

```
CAS enables LOCK-FREE data structures:

// Lock-free counter increment
do {
    old_val = counter
    new_val = old_val + 1
} while (compare_and_swap(&counter, old_val, new_val) != old_val)

// If someone else modified counter, retry with new value!
```

### Hardware vs Software Comparison

```
+------------------+----------------------+----------------------+
|                  | Software Solutions   | Hardware Solutions   |
+------------------+----------------------+----------------------+
| Atomicity        | Assumed (dangerous!) | Guaranteed           |
| CPU Reordering   | Can break algorithm  | Handled by hardware  |
| Processes        | Usually 2 (or N)     | Any number           |
| Speed            | Slower (more checks) | Single instruction   |
| Portability      | Yes                  | CPU-dependent        |
| Busy Waiting     | Yes                  | Yes (still spins)    |
+------------------+----------------------+----------------------+
```

---

## Semaphores

> **Analogy:** A parking lot with a counter at the entrance. The counter shows available spots. When it hits 0, cars must wait!

### Two Types of Semaphores

```
BINARY SEMAPHORE (0 or 1)              COUNTING SEMAPHORE (0 to N)
=============================          =============================

Like a bathroom lock:                  Like a parking lot counter:

    +-------+                              +-------+
    |   1   |  = Available                 |   5   |  = 5 spots available
    +-------+                              +-------+
         |                                      |
      [Enter]                               [Car enters]
         v                                      v
    +-------+                              +-------+
    |   0   |  = Occupied                  |   4   |  = 4 spots left
    +-------+                              +-------+
         |                                      |
      [Leave]                               [Another car]
         v                                      v
    +-------+                              +-------+
    |   1   |  = Available again           |   3   |  = 3 spots left
    +-------+                              +-------+
```

### The Two Operations

```
WAIT (also called P, down, or acquire)
======================================
wait(S):
    while (S <= 0):
        block()         // Sleep until signaled
    S = S - 1           // Take a resource

SIGNAL (also called V, up, or release)
======================================
signal(S):
    S = S + 1           // Release a resource
    wake_one_waiting()  // Wake up a blocked process
```

### Semaphore Implementation

```
SEMAPHORE STRUCTURE
===================

struct Semaphore {
    int value;              // The counter
    Queue waiting_list;     // Processes waiting for this semaphore
}

wait(S):
    S.value--
    if (S.value < 0):
        add_to(S.waiting_list, current_process)
        block()

signal(S):
    S.value++
    if (S.value <= 0):
        P = remove_from(S.waiting_list)
        wakeup(P)
```

### Classic Use: Producer-Consumer

```
PRODUCER-CONSUMER WITH SEMAPHORES
=================================

Semaphores:
    mutex = 1           // Protect buffer access
    empty = N           // Count of empty slots
    full = 0            // Count of full slots

Buffer: +---+---+---+---+---+
        |   |   |   |   |   |   N = 5 slots
        +---+---+---+---+---+

PRODUCER:                       CONSUMER:
---------                       ---------
while (true):                   while (true):
    item = produce()                wait(full)      // Wait for item
    wait(empty)     // Wait for     wait(mutex)     // Lock buffer
                    // empty slot
    wait(mutex)     // Lock         item = buffer[out]
    buffer[in] = item               out = (out+1) % N
    in = (in+1) % N                 signal(mutex)   // Unlock
    signal(mutex)   // Unlock       signal(empty)   // One more empty
    signal(full)    // One more     consume(item)
                    // full
```

### Visual: Semaphore in Action

```
Time   Producer          full   empty   mutex   Consumer
----   --------          ----   -----   -----   --------
T1     produce item        0      5       1     (waiting on full)
T2     wait(empty)         0      4       1     (blocked: full=0)
T3     wait(mutex)         0      4       0     (blocked)
T4     add to buffer       0      4       0     (blocked)
T5     signal(mutex)       0      4       1     (blocked)
T6     signal(full)        1      4       1     WAKES UP!
T7     (loop)              1      4       1     wait(full) succeeds
T8     ...                 0      4       0     wait(mutex), in CS
T9     ...                 0      4       0     removes item
T10    ...                 0      5       1     signal(mutex), signal(empty)
```

---

## Mutex vs Semaphore

> **The Key Difference:** A mutex is like a **key to a single bathroom**. Only the person with the key can unlock it. A semaphore is like a **parking lot counter** - anyone can add or remove counts.

### Side-by-Side Comparison

```
                MUTEX                          SEMAPHORE
         (Bathroom Key)                    (Parking Counter)

+-----------------------------+     +-----------------------------+
|                             |     |                             |
|    "Only I can unlock       |     |    "Anyone can increment    |
|     what I locked"          |     |     or decrement"           |
|                             |     |                             |
|    +-------+                |     |    +-------+                |
|    | LOCK  | --> Owner: P1  |     |    |   3   | --> Count      |
|    +-------+                |     |    +-------+                |
|                             |     |                             |
|    P1: lock()   [OK]        |     |    P1: wait()   [3->2]      |
|    P2: unlock() [ERROR!]    |     |    P2: signal() [2->3]      |
|    P1: unlock() [OK]        |     |    P3: wait()   [3->2]      |
|                             |     |                             |
+-----------------------------+     +-----------------------------+
```

### Detailed Comparison Table

| Aspect | Mutex | Semaphore |
|--------|-------|-----------|
| **Type** | Locking object | Integer counter |
| **Values** | Locked / Unlocked | 0 to N |
| **Ownership** | YES - only owner unlocks | NO - any thread can signal |
| **Purpose** | Protect single resource | Coordinate multiple resources |
| **Operations** | lock() / unlock() | wait() / signal() |
| **Speed** | Faster (simpler) | Slightly slower |
| **Subtypes** | None | Binary, Counting |
| **Use Case** | "Only one at a time" | "Up to N at a time" |

### When to Use What

```
USE MUTEX WHEN:                     USE SEMAPHORE WHEN:
==============                      ==================

- Protecting a single resource      - Managing a pool of resources
- Need ownership tracking           - Signaling between threads
- Want simpler, faster locking      - Producer-consumer patterns
- Recursive locking needed          - Reader-writer scenarios

Example: Bank account balance       Example: Connection pool

    mutex.lock()                        // 5 database connections
    balance += deposit                  semaphore connections(5)
    mutex.unlock()
                                        connections.wait()  // get one
                                        use_connection()
                                        connections.signal() // return it
```

### The Ownership Difference (Visual)

```
MUTEX (Strict Ownership):
-------------------------

Thread A: mutex.lock()     --> A owns the lock
Thread B: mutex.unlock()   --> ERROR! B doesn't own it!
Thread A: mutex.unlock()   --> OK! A is the owner

    [Thread A]                [Thread B]
        |                         |
        | lock() +-------+        |
        +------->| MUTEX |        |
        |        +-------+        |
        |        Owner: A         |
        |                    unlock()?
        |                    DENIED!
        |                         |
   unlock()                       |
        +------->+-------+        |
                 | FREE  |        |
                 +-------+        |


SEMAPHORE (No Ownership):
-------------------------

Thread A: sem.wait()       --> Counter: 1 -> 0
Thread B: sem.signal()     --> Counter: 0 -> 1  (Totally OK!)

    [Thread A]                [Thread B]
        |                         |
        | wait()  +-------+       |
        +-------->|   0   |       |
        |         +-------+       |
        |                         |
        |                    signal()
        |         +-------+<------+
        |         |   1   |       |
        |         +-------+       |
```

---

## Monitors

> **Analogy:** A monitor is like a **VIP room with a bouncer**. The bouncer (language runtime) automatically ensures only one person is inside at a time. You don't need to manage locks yourself!

### Monitor Structure

```
MONITOR: A Self-Protecting Module
=================================

+--------------------------------------------------+
|                MONITOR: BankAccount               |
+--------------------------------------------------+
|  PRIVATE DATA (only accessible inside):           |
|  +--------------------------------------------+  |
|  | balance = 1000                             |  |
|  +--------------------------------------------+  |
|                                                  |
|  SYNCHRONIZED METHODS (auto-locked):             |
|  +--------------------------------------------+  |
|  | deposit(amount):                           |  |
|  |     balance += amount    <-- Only ONE      |  |
|  |                              thread here!  |  |
|  | withdraw(amount):                          |  |
|  |     if balance >= amount:                  |  |
|  |         balance -= amount                  |  |
|  +--------------------------------------------+  |
|                                                  |
|  CONDITION VARIABLES (for waiting):              |
|  +--------------------------------------------+  |
|  | hasFunds: wait() / signal()                |  |
|  +--------------------------------------------+  |
+--------------------------------------------------+
           ^
           | Only ONE thread inside at a time
           | (automatic mutual exclusion!)
```

### Condition Variables

```
THREE OPERATIONS:
=================

wait():    "I'll wait here. Wake me when something changes."
           - Releases the monitor lock
           - Puts thread to sleep
           - Re-acquires lock when woken

signal():  "Hey sleepyhead, check the condition again!"
           - Wakes ONE waiting thread

broadcast(): "EVERYBODY WAKE UP!"
             - Wakes ALL waiting threads
```

### Monitor Example: Bounded Buffer

```
MONITOR: BoundedBuffer
======================

monitor BoundedBuffer {
    private:
        buffer[N]
        count = 0
        in = 0, out = 0

    condition:
        notFull     // Producers wait here
        notEmpty    // Consumers wait here

    public:
        procedure insert(item):
            while (count == N):
                notFull.wait()      // Buffer full, wait
            buffer[in] = item
            in = (in + 1) % N
            count++
            notEmpty.signal()       // Wake a consumer

        procedure remove():
            while (count == 0):
                notEmpty.wait()     // Buffer empty, wait
            item = buffer[out]
            out = (out + 1) % N
            count--
            notFull.signal()        // Wake a producer
            return item
}
```

### Monitors in Java

```java
// Java uses 'synchronized' keyword for monitors
public class BankAccount {
    private int balance = 0;

    // Only ONE thread can be in ANY synchronized method at a time
    public synchronized void deposit(int amount) {
        balance += amount;
        notifyAll();  // Wake threads waiting for funds
    }

    public synchronized void withdraw(int amount)
            throws InterruptedException {
        while (balance < amount) {
            wait();   // Release lock and sleep
        }
        balance -= amount;
    }
}
```

### Monitor vs Semaphore

```
+------------------+------------------------+------------------------+
| Aspect           | Semaphore              | Monitor                |
+------------------+------------------------+------------------------+
| Abstraction      | Low-level primitive    | High-level construct   |
| Lock Management  | Manual (you call       | Automatic (language    |
|                  | wait/signal)           | handles it)            |
| Error Prone?     | YES (forget signal?)   | NO (can't forget!)     |
| Language Support | Any (OS provides)      | Specific languages     |
| Condition Vars   | Not built-in           | Integrated             |
| Flexibility      | More flexible          | More structured        |
+------------------+------------------------+------------------------+
```

---

## Solution Comparison

### The Evolution of Synchronization

```
COMPLEXITY & ABSTRACTION LEVEL
==============================

    High  |                                    +------------+
    Level |                                    |  MONITORS  |
          |                           +--------+------------+
          |                           |      SEMAPHORES     |
          |              +------------+---------------------+
          |              |    HARDWARE (TAS, CAS)           |
          |  +-----------+----------------------------------+
    Low   |  |  SOFTWARE (Peterson, Dekker, Bakery)         |
    Level |  +----------------------------------------------+
          +-------------------------------------------------->
                              Time / Evolution
```

### Complete Comparison Table

| Solution | Processes | Busy Wait? | Hardware Needed? | Complexity | Best For |
|----------|-----------|------------|------------------|------------|----------|
| **Peterson's** | 2 | Yes | No | Low | Learning concepts |
| **Dekker's** | 2 | Yes | No | Medium | Historical interest |
| **Bakery** | N | Yes | No | Medium | FCFS fairness |
| **Test-and-Set** | N | Yes | Yes | Low | Simple mutual exclusion |
| **Compare-and-Swap** | N | Yes | Yes | Low | Lock-free structures |
| **Binary Semaphore** | N | No* | No | Medium | Mutual exclusion |
| **Counting Semaphore** | N | No* | No | Medium | Resource pools |
| **Mutex** | N | No* | No | Medium | Single resource protection |
| **Monitor** | N | No* | No | High | Complex synchronization |

*With proper OS support, blocking replaces busy waiting

### When to Use What?

```
DECISION FLOWCHART
==================

Start: Need synchronization?
          |
          v
    How many processes?
         /    \
        /      \
     [2]        [N]
      |           |
      v           v
  Simple?    Need fairness?
   /    \       /    \
 [Y]    [N]   [Y]    [N]
  |      |     |      |
  v      v     v      v
Peterson Dekker Bakery  |
                       v
               Hardware available?
                  /        \
                [Y]        [N]
                 |          |
                 v          v
            TAS/CAS    Semaphore
                          |
                          v
                   Need high-level
                   abstraction?
                      /    \
                    [Y]    [N]
                     |      |
                     v      v
                  Monitor  Semaphore/Mutex
```

---

## Test Yourself

### Question 1: Peterson's Algorithm

**What happens if we remove the `turn` variable from Peterson's Algorithm?**

<details>
<summary>Click to reveal answer</summary>

**Answer:** Without the `turn` variable, both processes could set their flags to `true` simultaneously and then enter an infinite loop, each waiting for the other's flag to become `false`. This creates a **deadlock**.

The `turn` variable acts as a "tiebreaker" - when both want in, it determines who waits. The key insight is that the LAST process to set `turn` is the one who waits, ensuring someone always gets through.

```
Without turn:
P0: flag[0] = true; while(flag[1]) wait;  // Waits forever
P1: flag[1] = true; while(flag[0]) wait;  // Waits forever
     --> DEADLOCK!

With turn:
Last to set turn = i waits while (flag[j] && turn == j)
Since turn can only be 0 OR 1, at least one gets through!
```

</details>

---

### Question 2: Semaphore Operations

**In a Producer-Consumer problem with a buffer of size 5, what are the initial values of the semaphores `empty`, `full`, and `mutex`?**

<details>
<summary>Click to reveal answer</summary>

**Answer:**
- `empty = 5` (all 5 slots are initially empty)
- `full = 0` (no slots contain items yet)
- `mutex = 1` (binary semaphore for mutual exclusion)

**Why?**
- `empty` counts available slots for producers. Initially, all 5 are available.
- `full` counts items available for consumers. Initially, there are none.
- `mutex` protects the buffer during access. Only one process should modify it at a time.

```
Initial state:
Buffer: [empty][empty][empty][empty][empty]
         empty = 5, full = 0

After producer adds 2 items:
Buffer: [item1][item2][empty][empty][empty]
         empty = 3, full = 2
```

</details>

---

### Question 3: Mutex vs Semaphore

**Can Thread B release a mutex that Thread A acquired? Can Thread B signal a semaphore that Thread A waited on?**

<details>
<summary>Click to reveal answer</summary>

**Answer:**
- **Mutex:** NO! Thread B cannot release Thread A's mutex. Mutexes have strict ownership - only the thread that acquired the lock can release it. Attempting this would typically result in an error or undefined behavior.

- **Semaphore:** YES! Any thread can signal any semaphore. Semaphores don't have ownership - they're just counters. This is actually useful for signaling between threads!

```
Mutex (ownership):
Thread A: mutex.lock()   --> OK, A owns it
Thread B: mutex.unlock() --> ERROR! B doesn't own it

Semaphore (no ownership):
Thread A: sem.wait()     --> Counter decremented
Thread B: sem.signal()   --> Counter incremented (valid!)
```

This difference makes semaphores suitable for signaling patterns where one thread produces work and another consumes it.

</details>

---

### Question 4: Bakery Algorithm

**In the Bakery Algorithm, why do we need the `choosing` flag? What could go wrong without it?**

<details>
<summary>Click to reveal answer</summary>

**Answer:** The `choosing` flag prevents a race condition during ticket number assignment.

Without it, consider this scenario:
1. Process A starts calculating: `number[A] = max(all numbers) + 1`
2. Before A finishes writing the result, Process B reads `number[A]`
3. B sees a garbage/partial value and makes wrong decisions!

**Example of the bug:**
```
Without choosing flag:
P0: number[0] = 1 + max(...)   // Currently calculating...
P1: reads number[0]            // Sees undefined/partial value!
P1: Thinks "0 < my ticket, I go first!" // WRONG!

With choosing flag:
P0: choosing[0] = true
P0: number[0] = 1 + max(...)   // Safe calculation
P0: choosing[0] = false
P1: while(choosing[0]) wait;   // Waits for P0 to finish
P1: reads number[0]            // Now sees correct value!
```

The `choosing` flag ensures atomic ticket assignment.

</details>

---

### Question 5: Monitor Condition Variables

**What happens when a thread calls `wait()` on a condition variable inside a monitor?**

<details>
<summary>Click to reveal answer</summary>

**Answer:** Three things happen atomically:

1. **Release the monitor lock** - The thread gives up exclusive access to the monitor
2. **Block/Sleep** - The thread is suspended and added to the condition variable's wait queue
3. **Re-acquire the lock when woken** - When signaled, the thread must re-acquire the monitor lock before continuing

**Why release the lock?**
If the thread held the lock while sleeping, no other thread could enter the monitor to change the condition and call `signal()`! This would cause deadlock.

```
Thread A (in monitor):
    while (buffer.isEmpty()):
        notEmpty.wait()     // 1. Releases lock
                            // 2. Sleeps
                            // 3. (Later) Wakes & re-acquires lock
    item = buffer.get()

Thread B (waiting to enter):
    // Can now enter because A released the lock!
    buffer.add(item)
    notEmpty.signal()       // Wakes A
```

The "release-and-sleep" must be atomic to prevent missed wakeups!

</details>

---

### Question 6: Hardware Solutions

**Why are Test-and-Set and Compare-and-Swap implemented in hardware rather than software?**

<details>
<summary>Click to reveal answer</summary>

**Answer:** Two critical reasons:

1. **Atomicity Guarantee:** These operations must be indivisible. Software cannot guarantee that a read-modify-write sequence won't be interrupted by another CPU core. Hardware can execute these as single, uninterruptible instructions.

2. **Memory Ordering:** Modern CPUs aggressively reorder instructions for performance. Software solutions (Peterson's, Dekker's) assume sequential execution, which CPUs don't guarantee! Hardware instructions include proper memory barriers.

```
Software approach (BROKEN on modern CPUs):
    temp = lock        // These three operations
    lock = true        // can be reordered or
    return temp        // interrupted!

Hardware TAS instruction:
    [ATOMIC: read lock, set lock=true, return old value]
    // Single instruction, cannot be split!
    // Includes memory barriers for ordering
```

This is why Peterson's Algorithm works on paper but fails on real multi-core systems without additional memory barriers.

</details>

---

### Question 7: Putting It Together

**Design a solution for the following scenario: A print server manages 3 identical printers. Multiple processes can submit jobs, but each printer can only handle one job at a time. Use semaphores.**

<details>
<summary>Click to reveal answer</summary>

**Answer:**

```
// Semaphores
semaphore printers = 3     // Counting semaphore (3 printers available)
semaphore mutex = 1        // Binary semaphore (protect printer assignment)

// Shared data
boolean printer_free[3] = {true, true, true}

Process submitting a print job:
    wait(printers)         // Wait for ANY printer to be available

    wait(mutex)            // Lock to safely find free printer
    for i = 0 to 2:
        if printer_free[i]:
            printer_free[i] = false
            my_printer = i
            break
    signal(mutex)          // Unlock

    print_job(my_printer)  // Use the printer

    wait(mutex)            // Lock to release printer
    printer_free[my_printer] = true
    signal(mutex)          // Unlock

    signal(printers)       // Signal that a printer is now free
```

**Why this works:**
- `printers` semaphore ensures at most 3 processes are printing simultaneously
- `mutex` protects the `printer_free` array from race conditions
- The counting semaphore (`printers`) efficiently handles the "pool of resources" pattern

</details>

---

## Quick Reference Card

```
+------------------------------------------------------------------+
|                    SYNCHRONIZATION CHEAT SHEET                    |
+------------------------------------------------------------------+
| PETERSON'S: flag[i]=T, turn=j, wait while(flag[j] && turn==j)    |
| DEKKER'S: flag[i]=T, if(turn==j) back off, else enter            |
| BAKERY: Take ticket, wait for lower tickets, enter, ticket=0     |
+------------------------------------------------------------------+
| TEST-AND-SET: while(TAS(&lock)) spin; ... lock=false             |
| COMPARE-AND-SWAP: while(CAS(&lock,0,1)!=0) spin; ... lock=0      |
+------------------------------------------------------------------+
| SEMAPHORE: wait(S){while(S<=0)block; S--} signal(S){S++; wake}   |
| Binary (0/1) = mutex-like | Counting (0-N) = resource pool       |
+------------------------------------------------------------------+
| MUTEX: lock()/unlock() with OWNERSHIP (only owner can unlock)    |
| SEMAPHORE: wait()/signal() NO ownership (anyone can signal)      |
+------------------------------------------------------------------+
| MONITOR: Automatic mutual exclusion + condition variables        |
| wait(): release lock, sleep, re-acquire when woken               |
| signal(): wake one waiter | broadcast(): wake all waiters        |
+------------------------------------------------------------------+
```

---

## Summary: The Journey from Chaos to Order

```
Level 1: SOFTWARE SOLUTIONS
===========================
"Let's be polite and take turns"
- Peterson's, Dekker's, Bakery
- Work in theory, fragile on real hardware
- Good for learning, not for production

         |
         v

Level 2: HARDWARE SOLUTIONS
===========================
"One unbreakable atomic operation"
- Test-and-Set, Compare-and-Swap
- Actually work on real CPUs!
- Still use busy-waiting (CPU waste)

         |
         v

Level 3: SEMAPHORES
===================
"Sleep instead of spin, count resources"
- wait() blocks, signal() wakes
- Binary (mutex-like) or Counting (pools)
- Still manual: easy to make mistakes

         |
         v

Level 4: MUTEXES
================
"Semaphore + ownership tracking"
- Only owner can unlock
- Simpler, safer for single resources
- Many languages/OS provide built-in

         |
         v

Level 5: MONITORS
=================
"Let the language handle locking"
- Automatic mutual exclusion
- Condition variables for coordination
- Hardest to mess up, best abstraction!
```

**Remember:** As you go up the levels, solutions become safer and easier to use correctly, but you trade off some flexibility. For most applications, use the highest-level abstraction available (monitors in Java/C#, mutexes with condition variables in C/C++, or language-specific constructs like Go's channels or Rust's ownership system).

---

*Happy Synchronizing! May your processes never deadlock and your resources never race.*
