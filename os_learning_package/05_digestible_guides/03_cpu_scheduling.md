# CPU Scheduling Algorithms: A Fun, Digestible Guide

> **The Big Picture:** Imagine your CPU is a single cashier at a busy grocery store, and processes are customers waiting in line. CPU scheduling is how the store manager decides who gets served next!

---

## Table of Contents

1. [What is CPU Scheduling?](#what-is-cpu-scheduling)
2. [Key Metrics (How We Keep Score)](#key-metrics-how-we-keep-score)
3. [Preemptive vs Non-Preemptive Scheduling](#preemptive-vs-non-preemptive-scheduling)
4. [The Algorithms](#the-algorithms)
   - [FCFS (First Come First Serve)](#1-fcfs-first-come-first-serve)
   - [SJF (Shortest Job First)](#2-sjf-shortest-job-first)
   - [Round Robin](#3-round-robin)
   - [Priority Scheduling](#4-priority-scheduling)
   - [Multilevel Queue](#5-multilevel-queue)
   - [Multilevel Feedback Queue](#6-multilevel-feedback-queue)
5. [Starvation and Aging](#starvation-and-aging)
6. [Algorithm Comparison Cheat Sheet](#algorithm-comparison-cheat-sheet)
7. [Test Yourself](#test-yourself)

---

## What is CPU Scheduling?

**Definition:** CPU scheduling is how the operating system decides which process gets to use the CPU at any given moment.

### The Grocery Store Analogy

```
Think of it this way:

    CPU = Single Cashier (can only serve one customer at a time)
    Processes = Customers waiting in line
    Ready Queue = The line of customers waiting to be served
    Burst Time = How long each customer's checkout takes
    Scheduler = The store manager deciding who goes next

         +-----------+
         |  CASHIER  |  <-- CPU (only one!)
         |   (CPU)   |
         +-----------+
              |
    Customer being served: Process P1

    ==========================================
    Ready Queue (waiting line):

    [P2] --> [P3] --> [P4] --> [P5]

    Each customer has:
    - Arrival time (when they joined the line)
    - Burst time (how long their checkout takes)
    - Priority (VIP status?)
    ==========================================
```

### Why Does CPU Scheduling Matter?

- **Maximize CPU utilization** (keep the cashier busy!)
- **Minimize waiting time** (nobody likes long lines)
- **Ensure fairness** (everyone gets served eventually)
- **Meet deadlines** (some customers have urgent needs)

---

## Key Metrics (How We Keep Score)

Let's define our performance metrics using our grocery store analogy:

### 1. Arrival Time (AT)
**When did the customer join the line?**
```
Customer P1 arrives at the store at 2:00 PM --> Arrival Time = 0
Customer P2 arrives at 2:05 PM              --> Arrival Time = 5
```

### 2. Burst Time (BT)
**How long does the customer's checkout take?**
```
P1 has 10 items = 10 minutes checkout --> Burst Time = 10
P2 has 3 items  = 3 minutes checkout  --> Burst Time = 3
```

### 3. Completion Time (CT)
**When does the customer finish and leave?**
```
If P1 starts at 2:00 PM and takes 10 minutes:
Completion Time = 2:10 PM (or time unit 10)
```

### 4. Turnaround Time (TAT)
**Total time from joining the line to leaving the store**
```
Formula: TAT = Completion Time - Arrival Time

Example: P1 arrives at 0, completes at 10
TAT = 10 - 0 = 10 time units

"How long was the customer's ENTIRE experience?"
```

### 5. Waiting Time (WT)
**Time spent just WAITING (not being served)**
```
Formula: WT = Turnaround Time - Burst Time

Example: TAT = 10, Burst Time = 10
WT = 10 - 10 = 0 (lucky! no waiting!)

"How long did they stand around doing nothing?"
```

### 6. Response Time (RT)
**Time from arrival until first service begins**
```
Formula: RT = First CPU Time - Arrival Time

"How long until the cashier first acknowledges you?"
(Important for interactive systems!)
```

### Quick Reference Card

```
+------------------+----------------------------------------+
| Metric           | Formula                                |
+------------------+----------------------------------------+
| Turnaround Time  | Completion Time - Arrival Time         |
| Waiting Time     | Turnaround Time - Burst Time           |
| Response Time    | First CPU Time - Arrival Time          |
| Throughput       | Number of Processes / Total Time       |
| CPU Utilization  | (Busy Time / Total Time) x 100%        |
+------------------+----------------------------------------+
```

---

## Preemptive vs Non-Preemptive Scheduling

### The Two Schools of Thought

```
NON-PREEMPTIVE (Polite Cashier):
"I'll finish with this customer completely before helping anyone else."

    Customer P1: [==========]
    Customer P2:            [===]
    Customer P3:               [=====]

    Once you start, you finish. No interruptions!


PREEMPTIVE (Interruptible Cashier):
"A VIP just walked in! Sorry P1, you'll have to wait."

    Customer P1: [===]      [====]     [===]
    Customer P2:     [===]
    Customer P3:         [=====]

    Can pause a customer to serve someone more important!
```

### Side-by-Side Comparison

| Aspect | Non-Preemptive | Preemptive |
|--------|----------------|------------|
| **Analogy** | "Finish what you started" | "VIP can cut in line" |
| **Interruption** | Never | Yes, based on priority/time |
| **Context Switching** | Minimal (less overhead) | Frequent (more overhead) |
| **Response Time** | Can be high | Generally lower |
| **Starvation Risk** | Long jobs delay short ones | High-priority starves low |
| **Implementation** | Simple | Complex |
| **Examples** | FCFS, SJF | Round Robin, SRTF |

### When to Use Which?

```
Use NON-PREEMPTIVE when:
  - Simple batch processing systems
  - Minimal overhead is crucial
  - Jobs are relatively similar in length

Use PREEMPTIVE when:
  - Interactive systems (users expect quick response)
  - Real-time systems (deadlines matter!)
  - Multi-user environments (fairness required)
```

---

## The Algorithms

### 1. FCFS (First Come First Serve)

> **Analogy:** A basic grocery line. First person in line gets served first. No cutting!

#### How It Works

```
Simple rule: Whoever arrives first, gets served first.

Just like a normal queue at any store!
```

#### Characteristics

- **Type:** Non-Preemptive
- **Starvation:** No (everyone eventually gets served)
- **Convoy Effect:** Yes (short jobs stuck behind long ones)

#### Worked Example

**Given:**
| Process | Arrival Time | Burst Time |
|---------|--------------|------------|
| P1      | 0            | 8          |
| P2      | 1            | 4          |
| P3      | 2            | 2          |
| P4      | 3            | 1          |

**Execution Order:** P1 -> P2 -> P3 -> P4 (by arrival time)

**Gantt Chart:**
```
Time:     0    1    2    3    4    5    6    7    8    9   10   11   12   13   14   15
          |----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|
          |              P1               |      P2      |  P3  | P4 |
          |================================|==============|======|====|
          0                                8              12    14   15

Process Timeline:
P1: [========================================]
P2:          (waiting...)           [================]
P3:               (waiting...)                       [========]
P4:                    (waiting...)                           [====]
```

**Calculations:**
| Process | AT | BT | CT | TAT = CT-AT | WT = TAT-BT |
|---------|----|----|-------|-------------|-------------|
| P1      | 0  | 8  | 8     | 8 - 0 = 8   | 8 - 8 = 0   |
| P2      | 1  | 4  | 12    | 12 - 1 = 11 | 11 - 4 = 7  |
| P3      | 2  | 2  | 14    | 14 - 2 = 12 | 12 - 2 = 10 |
| P4      | 3  | 1  | 15    | 15 - 3 = 12 | 12 - 1 = 11 |

**Average Waiting Time:** (0 + 7 + 10 + 11) / 4 = **7 units**

**Average Turnaround Time:** (8 + 11 + 12 + 12) / 4 = **10.75 units**

#### The Convoy Effect Problem

```
Imagine this at a grocery store:

Customer with 100 items: [==================================================]
5 customers with 1 item each:      (waiting... waiting... waiting...)
                                                                      [=][=][=][=][=]

Everyone's waiting time suffers because of ONE slow customer!
This is the "Convoy Effect" - short jobs stuck behind long ones.
```

---

### 2. SJF (Shortest Job First)

> **Analogy:** Express lane for customers with fewer items. The person with the smallest order goes first!

#### Two Flavors

```
NON-PREEMPTIVE SJF:
"Once you start serving a customer, finish them completely."

PREEMPTIVE SJF (also called SRTF - Shortest Remaining Time First):
"If someone with fewer items arrives, pause current customer!"
```

#### Characteristics

- **Type:** Both preemptive and non-preemptive versions exist
- **Starvation:** Yes (long jobs may wait forever!)
- **Optimal:** Minimum average waiting time (for non-preemptive)

---

### 2a. Non-Preemptive SJF

**Given:**
| Process | Arrival Time | Burst Time |
|---------|--------------|------------|
| P1      | 0            | 7          |
| P2      | 2            | 4          |
| P3      | 4            | 1          |
| P4      | 5            | 4          |

**Execution Logic:**
1. At time 0: Only P1 available -> Run P1
2. At time 7: P2, P3, P4 all available. P3 has shortest burst (1) -> Run P3
3. At time 8: P2 and P4 available, both have burst 4. P2 arrived first -> Run P2
4. At time 12: Only P4 left -> Run P4

**Gantt Chart:**
```
Time:     0    1    2    3    4    5    6    7    8    9   10   11   12   13   14   15   16
          |----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|
          |              P1                   | P3 |         P2         |        P4        |
          |===================================|====|====================|==================|
          0                                   7    8                    12                 16

Decision points:
  @ t=0: Only P1 exists          -> Pick P1
  @ t=7: P2(4), P3(1), P4(4)    -> Pick P3 (shortest!)
  @ t=8: P2(4), P4(4)           -> Pick P2 (arrived first)
  @ t=12: Only P4               -> Pick P4
```

**Calculations:**
| Process | AT | BT | CT | TAT | WT |
|---------|----|----|----|----|-----|
| P1      | 0  | 7  | 7  | 7  | 0   |
| P2      | 2  | 4  | 12 | 10 | 6   |
| P3      | 4  | 1  | 8  | 4  | 3   |
| P4      | 5  | 4  | 16 | 11 | 7   |

**Average Waiting Time:** (0 + 6 + 3 + 7) / 4 = **4 units**

---

### 2b. Preemptive SJF (SRTF - Shortest Remaining Time First)

**Same Processes:**
| Process | Arrival Time | Burst Time |
|---------|--------------|------------|
| P1      | 0            | 7          |
| P2      | 2            | 4          |
| P3      | 4            | 1          |
| P4      | 5            | 4          |

**Execution Logic (with preemption):**
```
@ t=0: P1 starts (remaining: 7)
@ t=2: P2 arrives (BT=4). P1 remaining=5. Since 4 < 5, PREEMPT P1! Run P2.
@ t=4: P3 arrives (BT=1). P2 remaining=2. Since 1 < 2, PREEMPT P2! Run P3.
@ t=5: P3 done. P4 arrives (BT=4). Compare: P1(5), P2(2), P4(4). Run P2 (shortest).
@ t=7: P2 done. Compare: P1(5), P4(4). Run P4.
@ t=11: P4 done. Run P1.
@ t=16: P1 done. All complete!
```

**Gantt Chart:**
```
Time:     0    1    2    3    4    5    6    7    8    9   10   11   12   13   14   15   16
          |----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|
          |   P1   |   P2   | P3 |   P2   |         P4         |         P1              |
          |========|========|====|========|====================|=========================|
          0        2        4    5        7                    11                        16
                   ^        ^    ^        ^                    ^
                   |        |    |        |                    |
              P2 arrives  P3   P3 done   P2 done              P4 done
              (preempts!) arr  Run P2    Run P4               Run P1 finally
```

**Calculations:**
| Process | AT | BT | CT | TAT | WT |
|---------|----|----|----|----|-----|
| P1      | 0  | 7  | 16 | 16 | 9   |
| P2      | 2  | 4  | 7  | 5  | 1   |
| P3      | 4  | 1  | 5  | 1  | 0   |
| P4      | 5  | 4  | 11 | 6  | 2   |

**Average Waiting Time:** (9 + 1 + 0 + 2) / 4 = **3 units**

*(Better than non-preemptive for short jobs!)*

---

### 3. Round Robin

> **Analogy:** Musical chairs checkout! Everyone gets exactly 2 minutes at the register, then moves to the back of the line.

#### How It Works

```
Each process gets a fixed "time quantum" (time slice).
After the quantum expires, process goes to the back of the queue.

Like a pizza party where everyone gets ONE slice, then goes back in line!
```

#### Key Parameter: Time Quantum

```
Time Quantum too SMALL:
  - Too much context switching (overhead!)
  - Like changing cashiers every 10 seconds

Time Quantum too LARGE:
  - Degenerates into FCFS
  - Like giving everyone 2 hours at the register

Sweet Spot: Typically 10-100 milliseconds in real systems
```

#### Characteristics

- **Type:** Preemptive
- **Starvation:** No (everyone gets a turn!)
- **Best For:** Time-sharing systems, interactive users

#### Worked Example

**Given:** Time Quantum = 3
| Process | Arrival Time | Burst Time |
|---------|--------------|------------|
| P1      | 0            | 5          |
| P2      | 1            | 4          |
| P3      | 2            | 2          |
| P4      | 3            | 1          |

**Execution Trace:**
```
Ready Queue Evolution:

@ t=0:  Queue: [P1]           -> Run P1 for 3 units
@ t=1:  P2 arrives, added to queue
@ t=2:  P3 arrives, added to queue
@ t=3:  P4 arrives. P1 done with quantum (2 remaining). Queue: [P2, P3, P4, P1]
@ t=3:  Queue: [P2, P3, P4, P1] -> Run P2 for 3 units
@ t=6:  P2 done with quantum (1 remaining). Queue: [P3, P4, P1, P2]
@ t=6:  Queue: [P3, P4, P1, P2] -> Run P3 for 2 units (finishes early!)
@ t=8:  P3 DONE. Queue: [P4, P1, P2] -> Run P4 for 1 unit (finishes early!)
@ t=9:  P4 DONE. Queue: [P1, P2] -> Run P1 for 2 units (finishes!)
@ t=11: P1 DONE. Queue: [P2] -> Run P2 for 1 unit (finishes!)
@ t=12: P2 DONE. All complete!
```

**Gantt Chart:**
```
Time:     0    1    2    3    4    5    6    7    8    9   10   11   12
          |----|----|----|----|----|----|----|----|----|----|----|----|
          |    P1        |    P2        | P3    | P4 |  P1   | P2 |
          |==============|==============|=======|====|=======|====|
          0              3              6       8    9       11   12

          Time Quantum = 3 (but processes can finish early)

Visual of each process's execution chunks:
P1: [###]                          [##]           Total: 5 units
P2:      [###]                          [#]       Total: 4 units
P3:           [##]                                Total: 2 units
P4:                [#]                            Total: 1 unit
```

**Calculations:**
| Process | AT | BT | CT | TAT | WT |
|---------|----|----|----|----|-----|
| P1      | 0  | 5  | 11 | 11 | 6   |
| P2      | 1  | 4  | 12 | 11 | 7   |
| P3      | 2  | 2  | 8  | 6  | 4   |
| P4      | 3  | 1  | 9  | 6  | 5   |

**Average Waiting Time:** (6 + 7 + 4 + 5) / 4 = **5.5 units**

---

### 4. Priority Scheduling

> **Analogy:** VIP customers! People with higher priority (lower number often = higher priority) get served first.

#### How It Works

```
Each process is assigned a priority number.
Higher priority = served first.

Convention (varies by system):
  - Lower number = Higher priority (Unix style)
  - Higher number = Higher priority (some textbooks)

We'll use: Lower number = Higher priority
```

#### Two Flavors

```
NON-PREEMPTIVE:
Once a process starts, it runs to completion.

PREEMPTIVE:
If a higher priority process arrives, current process is paused!
```

#### Characteristics

- **Type:** Both preemptive and non-preemptive
- **Starvation:** YES! (Low priority may wait forever)
- **Solution:** Aging (increase priority over time)

#### Worked Example (Non-Preemptive)

**Given:** (Lower number = Higher priority)
| Process | Arrival Time | Burst Time | Priority |
|---------|--------------|------------|----------|
| P1      | 0            | 4          | 2        |
| P2      | 1            | 3          | 1        |
| P3      | 2            | 1          | 4        |
| P4      | 3            | 2          | 3        |

**Execution Logic:**
```
@ t=0: Only P1 available -> Run P1 (even though P2 with higher priority arrives at t=1)
@ t=4: P1 done. Available: P2(pri 1), P3(pri 4), P4(pri 3)
       P2 has highest priority (1) -> Run P2
@ t=7: P2 done. Available: P3(pri 4), P4(pri 3)
       P4 has higher priority (3 < 4) -> Run P4
@ t=9: P4 done. Run P3
@ t=10: P3 done. All complete!
```

**Gantt Chart:**
```
Time:     0    1    2    3    4    5    6    7    8    9   10
          |----|----|----|----|----|----|----|----|----|----|
          |         P1        |      P2      |   P4   | P3 |
          |===================|==============|========|====|
          0                   4              7        9    10

Priority order (1=highest): P2 > P1 > P4 > P3
But P1 started first (non-preemptive)
```

**Calculations:**
| Process | AT | BT | Pri | CT | TAT | WT |
|---------|----|----|-----|----|----|-----|
| P1      | 0  | 4  | 2   | 4  | 4  | 0   |
| P2      | 1  | 3  | 1   | 7  | 6  | 3   |
| P3      | 2  | 1  | 4   | 10 | 8  | 7   |
| P4      | 3  | 2  | 3   | 9  | 6  | 4   |

**Average Waiting Time:** (0 + 3 + 7 + 4) / 4 = **3.5 units**

---

### 5. Multilevel Queue

> **Analogy:** A grocery store with SEPARATE lines! VIP checkout, regular checkout, and self-checkout. Each line has its own rules!

#### How It Works

```
Multiple queues, each with its own scheduling algorithm.
Processes are PERMANENTLY assigned to a queue.

    +------------------+
    |  System Queue    |  <- Highest Priority (FCFS)
    +------------------+
           |
    +------------------+
    | Interactive Queue|  <- Medium Priority (Round Robin)
    +------------------+
           |
    +------------------+
    |   Batch Queue    |  <- Lowest Priority (FCFS)
    +------------------+

Higher queue must be empty before lower queue gets CPU!
```

#### Typical Queue Structure

```
+------------------------------------------+
|  FOREGROUND (Interactive/System)         |
|  Algorithm: Round Robin                  |
|  Gets: 80% of CPU time                   |
+------------------------------------------+
                    |
                    v
+------------------------------------------+
|  BACKGROUND (Batch/Computation)          |
|  Algorithm: FCFS                         |
|  Gets: 20% of CPU time                   |
+------------------------------------------+
```

#### Characteristics

- **Type:** Can be preemptive or non-preemptive
- **Starvation:** YES! (Lower queues may starve)
- **Flexibility:** Low (processes can't move between queues)

#### Visual Example

```
Scenario: System processes, Interactive users, Batch jobs

Queue 1 (System - Priority 1):
  +----+    +----+
  | S1 | -> | S2 |  [Runs with FCFS]
  +----+    +----+

Queue 2 (Interactive - Priority 2):
  +----+    +----+    +----+
  | I1 | -> | I2 | -> | I3 |  [Runs with Round Robin, TQ=4]
  +----+    +----+    +----+

Queue 3 (Batch - Priority 3):
  +----+    +----+
  | B1 | -> | B2 |  [Runs with FCFS]
  +----+    +----+

Execution:
1. First, exhaust Queue 1 (S1, S2)
2. Then, process Queue 2 (I1, I2, I3 in Round Robin)
   * But if S3 arrives -> preempt and handle S3 first!
3. Finally, Queue 3 gets the scraps (if ever!)
```

---

### 6. Multilevel Feedback Queue

> **Analogy:** A smart grocery store that promotes loyal customers! If you wait long enough in the regular line, you get bumped up to VIP!

#### How It Works

```
Like Multilevel Queue, BUT:
  - Processes can MOVE between queues!
  - Long-waiting processes get promoted (aging)
  - CPU-bound processes get demoted

This is the MOST flexible scheduling algorithm!
```

#### Queue Movement Rules

```
DEMOTION (moving DOWN):
  If a process uses its entire time quantum, it goes to a lower queue.
  "You're taking too long, go to the slow lane!"

PROMOTION (moving UP):
  If a process waits too long, it moves to a higher queue.
  "You've been patient, come to the express lane!"
```

#### Visual Structure

```
+------------------------------------------+
|  Queue 0 (Highest Priority)              |
|  Algorithm: Round Robin, TQ = 8          |
|  New processes start here                |
+------------------------------------------+
         |                    ^
    (demotion if             (promotion if
     uses full TQ)            waits too long)
         v                    |
+------------------------------------------+
|  Queue 1 (Medium Priority)               |
|  Algorithm: Round Robin, TQ = 16         |
+------------------------------------------+
         |                    ^
         v                    |
+------------------------------------------+
|  Queue 2 (Lowest Priority)               |
|  Algorithm: FCFS                         |
|  "Last resort" queue                     |
+------------------------------------------+
```

#### Worked Example

**Scenario:** 3 Queues, TQ = 4, 8, FCFS
| Process | Arrival | Burst Time |
|---------|---------|------------|
| P1      | 0       | 10         |
| P2      | 2       | 3          |

**Execution Trace:**
```
@ t=0:  P1 enters Queue 0 (highest priority)
        P1 runs for 4 units (time quantum)
@ t=4:  P1 didn't finish! Demoted to Queue 1. P2 now in Queue 0.
        P2 runs (only needs 3 units) - DONE!
@ t=7:  P2 complete. P1 runs from Queue 1 (TQ=8)
        P1 runs for 6 more units (only 6 remaining)
@ t=13: P1 complete!

Gantt Chart:
Time:     0    1    2    3    4    5    6    7    8    9   10   11   12   13
          |----|----|----|----|----|----|----|----|----|----|----|----|----|
          |      P1 (Q0)      |   P2 (Q0)  |         P1 (Q1)              |
          |===================|============|==============================|
          0                   4            7                              13

Queue movements:
P1: Q0 -> demoted to Q1 (used full quantum)
P2: Q0 -> completed (short job, never demoted)
```

#### Characteristics

- **Type:** Preemptive
- **Starvation:** No (aging prevents it!)
- **Flexibility:** Highest of all algorithms
- **Complexity:** Most complex to implement

#### MLFQ Parameters to Configure

```
1. Number of queues
2. Scheduling algorithm for each queue
3. Time quantum for each queue
4. Demotion rules (when to move down)
5. Promotion rules (when to move up)
6. Which queue new processes enter
```

---

## Starvation and Aging

### What is Starvation?

```
STARVATION: When a process waits INDEFINITELY for CPU time.

Like being in a grocery line where VIP customers keep cutting in front of you...
forever. You NEVER get served!

Common in:
  - Priority Scheduling (low priority never runs)
  - SJF (long jobs wait forever)
  - Multilevel Queue (lower queues ignored)
```

### Real Example of Starvation

```
Priority Scheduling Nightmare:

Time:     0    5   10   15   20   25   30   35   40  ...
          |----|----|----|----|----|----|----|----|----
High Pri: [===][===][===][===][===][===][===][===][===... (new high priority keep coming)
Low Pri:  (waiting... waiting... waiting... waiting... FOREVER!)

The low priority process NEVER gets the CPU!
```

### The Solution: Aging

```
AGING: Gradually increase a process's priority as it waits.

Like a loyalty program: "You've been waiting 30 minutes,
here's a priority boost!"

Example:
  - Initial priority: 100 (low)
  - Every 15 minutes of waiting: priority += 10
  - After 2 hours: priority = 180 (now competitive!)

Eventually, even low-priority processes become high-priority!
```

### Aging in Action

```
Priority scale: 0 (highest) to 127 (lowest)

Process P starts with priority 100.
P waits in ready queue...

@ +15 min: Priority 100 -> 99
@ +30 min: Priority 99  -> 98
@ +45 min: Priority 98  -> 97
...
@ +255 min: Priority becomes 0 (HIGHEST!)

Now P is GUARANTEED to run!

+-------------+----------+
|  Wait Time  | Priority |
+-------------+----------+
|    0 min    |   100    |
|   15 min    |    99    |
|   30 min    |    98    |
|   ...       |   ...    |
|  ~25 hours  |    0     |  <- Maximum priority!
+-------------+----------+
```

---

## Algorithm Comparison Cheat Sheet

```
+------------------+-------------+-----------+------------+-------------+------------+
|    Algorithm     |    Type     | Preemptive| Starvation | Best For    | Complexity |
+------------------+-------------+-----------+------------+-------------+------------+
| FCFS             | Non-Preempt |    No     |     No     | Simple      |    Low     |
|                  |             |           |            | batches     |            |
+------------------+-------------+-----------+------------+-------------+------------+
| SJF (Non-Pre)    | Non-Preempt |    No     |    Yes     | Known job   |   Medium   |
|                  |             |           |            | lengths     |            |
+------------------+-------------+-----------+------------+-------------+------------+
| SRTF (SJF Pre)   | Preemptive  |    Yes    |    Yes     | Min avg     |   Medium   |
|                  |             |           |            | wait time   |            |
+------------------+-------------+-----------+------------+-------------+------------+
| Round Robin      | Preemptive  |    Yes    |     No     | Time-share  |   Medium   |
|                  |             |           |            | interactive |            |
+------------------+-------------+-----------+------------+-------------+------------+
| Priority         | Both        |   Both    |    Yes     | Different   |   Medium   |
|                  |             |           |            | importance  |            |
+------------------+-------------+-----------+------------+-------------+------------+
| Multilevel       | Both        |   Both    |    Yes     | Distinct    |    High    |
| Queue            |             |           |            | process types|            |
+------------------+-------------+-----------+------------+-------------+------------+
| Multilevel       | Preemptive  |    Yes    |     No     | General     |  Highest   |
| Feedback Queue   |             |           | (w/ aging) | purpose     |            |
+------------------+-------------+-----------+------------+-------------+------------+
```

### Quick Selection Guide

```
"I need simple batch processing"           -> FCFS
"I know job lengths, want min wait time"   -> SJF/SRTF
"I need fair time-sharing"                 -> Round Robin
"Some jobs are more important"             -> Priority
"I have distinct job categories"           -> Multilevel Queue
"I want the smartest, most flexible"       -> Multilevel Feedback Queue
```

---

## Test Yourself

### Question 1: FCFS Calculation

<details>
<summary>Click to reveal question</summary>

**Given the following processes with FCFS scheduling:**

| Process | Arrival Time | Burst Time |
|---------|--------------|------------|
| P1      | 0            | 5          |
| P2      | 2            | 3          |
| P3      | 4            | 2          |

Calculate:
1. The Gantt chart
2. Completion time for each process
3. Average waiting time

</details>

<details>
<summary>Click to reveal answer</summary>

**Gantt Chart:**
```
Time:     0    1    2    3    4    5    6    7    8    9   10
          |----|----|----|----|----|----|----|----|----|----|
          |         P1        |      P2      |   P3   |
          |===================|==============|========|
          0                   5              8        10
```

**Calculations:**
| Process | AT | BT | CT | TAT = CT-AT | WT = TAT-BT |
|---------|----|----|----|----|-----|
| P1      | 0  | 5  | 5  | 5  | 0   |
| P2      | 2  | 3  | 8  | 6  | 3   |
| P3      | 4  | 2  | 10 | 6  | 4   |

**Average Waiting Time:** (0 + 3 + 4) / 3 = **2.33 units**

</details>

---

### Question 2: SJF vs SRTF

<details>
<summary>Click to reveal question</summary>

**Given:**
| Process | Arrival Time | Burst Time |
|---------|--------------|------------|
| P1      | 0            | 6          |
| P2      | 2            | 2          |
| P3      | 4            | 4          |

Compare the average waiting time for:
1. Non-Preemptive SJF
2. Preemptive SJF (SRTF)

Which is better?

</details>

<details>
<summary>Click to reveal answer</summary>

**Non-Preemptive SJF:**
```
@ t=0: Only P1 -> Run P1 to completion
@ t=6: P2(2), P3(4) available -> Run P2 (shortest)
@ t=8: Run P3

Gantt:
|      P1      |  P2  |    P3    |
0              6      8          12

WT: P1=0, P2=(6-2)=4, P3=(8-4)=4
Avg WT = (0+4+4)/3 = 2.67
```

**Preemptive SJF (SRTF):**
```
@ t=0: P1 starts (remaining=6)
@ t=2: P2 arrives (BT=2). P1 remaining=4. Since 2<4, preempt! Run P2.
@ t=4: P2 done. P3 arrives (BT=4). P1 remaining=4. Equal, run P1 (was here first).
@ t=8: P1 done. Run P3.
@ t=12: P3 done.

Gantt:
|  P1  |  P2  |    P1    |    P3    |
0      2      4          8          12

WT: P1=(8-6)-0=2, P2=0, P3=(8-4)=4
Avg WT = (2+0+4)/3 = 2.0
```

**SRTF is better!** Average WT: 2.0 vs 2.67

</details>

---

### Question 3: Round Robin

<details>
<summary>Click to reveal question</summary>

**Given:** Time Quantum = 2
| Process | Arrival Time | Burst Time |
|---------|--------------|------------|
| P1      | 0            | 5          |
| P2      | 1            | 3          |
| P3      | 2            | 4          |

Draw the Gantt chart and calculate average turnaround time.

</details>

<details>
<summary>Click to reveal answer</summary>

**Execution Trace:**
```
@ t=0: Queue=[P1]. Run P1 for 2. Remaining: P1(3)
@ t=1: P2 arrives
@ t=2: Queue=[P2,P1]. Run P2 for 2. Remaining: P2(1)
       P3 arrives at t=2, joins queue
@ t=4: Queue=[P1,P3,P2]. Run P1 for 2. Remaining: P1(1)
@ t=6: Queue=[P3,P2,P1]. Run P3 for 2. Remaining: P3(2)
@ t=8: Queue=[P2,P1,P3]. Run P2 for 1 (done!)
@ t=9: Queue=[P1,P3]. Run P1 for 1 (done!)
@ t=10: Queue=[P3]. Run P3 for 2 (done!)
```

**Gantt Chart:**
```
Time:     0    1    2    3    4    5    6    7    8    9   10   11   12
          |----|----|----|----|----|----|----|----|----|----|----|----|
          |   P1   |   P2   |   P1   |   P3   | P2 | P1 |   P3   |
          |========|========|========|========|====|====|========|
          0        2        4        6        8    9   10        12
```

**Calculations:**
| Process | AT | BT | CT | TAT = CT-AT |
|---------|----|----|----|----|
| P1      | 0  | 5  | 10 | 10 |
| P2      | 1  | 3  | 9  | 8  |
| P3      | 2  | 4  | 12 | 10 |

**Average Turnaround Time:** (10 + 8 + 10) / 3 = **9.33 units**

</details>

---

### Question 4: Priority Scheduling with Aging

<details>
<summary>Click to reveal question</summary>

In a priority scheduling system (lower number = higher priority), process P1 has initial priority 50 and has been waiting for 30 time units. The aging policy increases priority by 1 for every 10 units of waiting.

1. What is P1's current priority?
2. If a new process P2 arrives with priority 47, which process runs next?

</details>

<details>
<summary>Click to reveal answer</summary>

**Part 1: P1's Priority After Aging**
```
Initial priority: 50
Waiting time: 30 units
Aging rate: +1 priority per 10 units (remember: lower = higher priority)

Priority boost = 30 / 10 = 3

New priority = 50 - 3 = 47

P1's current priority: 47
```

**Part 2: Which Runs Next?**
```
P1 priority: 47 (after aging)
P2 priority: 47 (new arrival)

Both have equal priority!

Tie-breaker typically uses:
- FCFS (P1 was waiting longer) -> P1 runs next
- Or based on process ID (P1 < P2) -> P1 runs next

Answer: P1 runs next (was waiting longer)
```

</details>

---

### Question 5: Conceptual Understanding

<details>
<summary>Click to reveal question</summary>

Match each scenario to the best scheduling algorithm:

1. A web server handling many short requests
2. A batch processing system running overnight reports
3. An operating system with system processes, interactive users, and background jobs
4. A real-time system with strict process priorities
5. A system where process behavior changes over time

Options: FCFS, SJF, Round Robin, Priority, Multilevel Queue, MLFQ

</details>

<details>
<summary>Click to reveal answer</summary>

1. **Web server with many short requests** -> **Round Robin** or **SJF**
   - Round Robin ensures fair response for all requests
   - SJF minimizes average wait if request lengths are known

2. **Batch processing overnight reports** -> **FCFS**
   - Simple, no need for quick response
   - All jobs will eventually complete

3. **OS with system, interactive, and background jobs** -> **Multilevel Queue**
   - Different categories of processes
   - Each can have its own scheduling policy

4. **Real-time system with strict priorities** -> **Priority Scheduling**
   - Critical tasks must run first
   - Priorities reflect importance

5. **System where process behavior changes** -> **Multilevel Feedback Queue (MLFQ)**
   - Processes can be demoted/promoted based on behavior
   - Adapts to changing workloads

</details>

---

### Question 6: True or False

<details>
<summary>Click to reveal questions</summary>

1. FCFS can cause starvation.
2. Round Robin guarantees the shortest average waiting time.
3. Preemptive scheduling always has higher overhead than non-preemptive.
4. Aging can prevent starvation in priority scheduling.
5. In SRTF, a process with 1 unit remaining will always finish before a new process with 2 units.

</details>

<details>
<summary>Click to reveal answers</summary>

1. **FALSE** - FCFS does not cause starvation; every process eventually gets served. However, it does cause the "convoy effect."

2. **FALSE** - SJF (non-preemptive) gives the minimum average waiting time for a given set of processes. Round Robin is about fairness, not minimizing wait time.

3. **TRUE** - Preemptive scheduling requires context switching, saving/restoring process states, which adds overhead.

4. **TRUE** - Aging increases the priority of waiting processes, ensuring even low-priority processes eventually get high enough priority to run.

5. **TRUE** - SRTF always runs the process with the shortest remaining time. A process with 1 unit remaining will preempt or continue before a process needing 2 units.

</details>

---

## Summary

```
+------------------------------------------------------------------+
|                    CPU SCHEDULING SUMMARY                         |
+------------------------------------------------------------------+

The Big Picture:
- CPU = Single cashier at a grocery store
- Processes = Customers waiting to be served
- Goal = Serve everyone fairly and efficiently

Key Metrics:
- Turnaround Time = Total time in the system
- Waiting Time = Time spent NOT being served
- Response Time = Time until first service

Algorithm Quick Guide:
- FCFS: Simple line, first come first serve
- SJF: Express lane for shortest orders
- Round Robin: Everyone gets a time slice, then back of line
- Priority: VIP customers first
- MLQ: Separate lines for different customer types
- MLFQ: Smart system that promotes patient customers

Watch Out For:
- Convoy Effect (FCFS): Long jobs delay everyone
- Starvation (Priority, SJF): Some processes may never run
- Solution: Aging - reward waiting with priority boost

The "Best" Algorithm?
It depends on your goals! There is no universal winner.
That's why MLFQ exists - to adapt to different situations.

+------------------------------------------------------------------+
```

---

## References

- GeeksforGeeks: CPU Scheduling in Operating Systems
- GeeksforGeeks: Preemptive and Non-Preemptive Scheduling
- GeeksforGeeks: Starvation and Aging in Operating Systems

---

*Happy scheduling! May your processes never starve and your queues never convoy!*
