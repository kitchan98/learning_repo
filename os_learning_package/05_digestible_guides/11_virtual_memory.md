# Virtual Memory and Page Replacement: A Fun Guide

> "Virtual memory is like having an infinite bookshelf, even though your desk can only hold a few books at a time."

---

## Table of Contents

1. [What is Virtual Memory?](#what-is-virtual-memory)
2. [Demand Paging](#demand-paging)
3. [Page Faults](#page-faults-when-the-book-isnt-on-your-desk)
4. [Page Replacement Algorithms](#page-replacement-algorithms)
5. [Belady's Anomaly](#beladys-anomaly-the-weird-paradox)
6. [Working Set Model](#working-set-model)
7. [Thrashing](#thrashing-when-everything-falls-apart)
8. [Swap Space](#swap-space)
9. [Test Yourself](#test-yourself)

---

## What is Virtual Memory?

### The Library Analogy

Imagine you're a student with a small desk that can only hold **3 books** at a time. But you need to write a paper that requires **20 different books**. What do you do?

```
Your Library System:

    YOUR DESK (Physical RAM)              THE LIBRARY (Disk/Swap)
    +---+---+---+                         +---+---+---+---+---+
    | A | B | C |  <-- Only 3 fit!        | D | E | F | G | H |...
    +---+---+---+                         +---+---+---+---+---+
         |                                       |
         +----------- You can SWAP! ------------+

    Need book D? Return book A to library, get D!
```

**Virtual Memory works the same way:**
- Your **desk** = Physical RAM (fast but limited)
- The **library** = Disk storage (slow but huge)
- **You** = The Memory Management Unit (MMU)

### Why Do We Need It?

| Problem Without VM | Solution With VM |
|-------------------|------------------|
| Programs limited to physical RAM size | Programs can be larger than RAM! |
| Only one big program at a time | Multiple programs run together |
| Programs must know exact memory addresses | Each program thinks it has all the memory |
| No isolation between programs | Programs can't mess with each other's memory |

### How It Works

```
                    Virtual Address Space              Physical Memory
Process A sees:     +------------------+              +------------------+
                    |  0x0000 - Code   | ----+        |  Frame 0: A's Code|
                    |  0x1000 - Data   | --+ |        |  Frame 1: B's Code|
                    |  0x2000 - Stack  |   | +------> |  Frame 2: A's Data|
                    +------------------+   |          |  Frame 3: [FREE]  |
                                           +--------> |  Frame 4: A's Stack|
Process B sees:     +------------------+              |  Frame 5: B's Data|
(same addresses!)   |  0x0000 - Code   | -----------> |  ..................|
                    |  0x1000 - Data   | -----------> +------------------+
                    +------------------+

    The MMU translates virtual -> physical addresses using PAGE TABLES
```

---

## Demand Paging

### The "Just In Time" Strategy

Instead of loading an entire program into memory at once, **demand paging** loads pages only when they're actually needed.

```
Traditional Loading:                  Demand Paging:

"Load EVERYTHING first!"             "Load only what you NEED!"

+--------+  All pages    +------+    +--------+  Only used  +------+
| Program| ============> | RAM  |    | Program| ===========> | RAM  |
| on Disk|   at start    |      |    | on Disk|   pages     |      |
+--------+               +------+    +--------+             +------+
                                              |
Time to start: SLOW                           v  Rest stay on disk
Memory used: A LOT                   Time to start: FAST
                                     Memory used: MINIMAL
```

### The Page Table with Valid/Invalid Bits

```
Page Table for Process X:
+-------+--------+-------+------------------+
| Page# | Frame# | Valid | Where is it?     |
+-------+--------+-------+------------------+
|   0   |   5    |   1   | In RAM (Frame 5) |
|   1   |   -    |   0   | On Disk          | <-- Not loaded yet!
|   2   |   8    |   1   | In RAM (Frame 8) |
|   3   |   -    |   0   | On Disk          | <-- Not loaded yet!
|   4   |   2    |   1   | In RAM (Frame 2) |
+-------+--------+-------+------------------+

Valid = 1: Page is in physical memory
Valid = 0: Page is NOT in memory (will cause PAGE FAULT if accessed!)
```

---

## Page Faults: When the Book Isn't on Your Desk

A **page fault** occurs when a program tries to access a page that isn't currently in physical memory.

### Types of Page Faults

```
+------------------+----------------------------------------+----------------+
| Type             | What Happened                          | Severity       |
+------------------+----------------------------------------+----------------+
| Minor (Soft)     | Page is in memory, just not mapped     | Quick fix!     |
|                  | to this process's page table           |                |
+------------------+----------------------------------------+----------------+
| Major (Hard)     | Page must be fetched from DISK         | SLOW! Disk I/O |
+------------------+----------------------------------------+----------------+
| Invalid          | Illegal memory access (SEGFAULT!)      | Process killed |
+------------------+----------------------------------------+----------------+
```

### Step-by-Step: What Happens During a Page Fault?

```
Timeline of a Major Page Fault:
==============================

Step 1: CPU tries to access virtual address 0x5000
        +-----+
        | CPU |---> "I need page 5!"
        +-----+
           |
           v
Step 2: MMU checks page table
        +------------+
        | Page Table |---> Page 5: Valid = 0  (NOT IN MEMORY!)
        +------------+
           |
           v
Step 3: TRAP! Hardware interrupt to OS
        +----+
        | OS |<--- "Help! Page fault at 0x5000!"
        +----+
           |
           v
Step 4: OS saves process state (registers, PC, etc.)

           |
           v
Step 5: OS finds the page on disk
        +------+
        | Disk |---> "Found it in swap at sector 1234"
        +------+
           |
           v
Step 6: Is there a free frame in RAM?

        YES --> Use it! Go to Step 8
        NO  --> Must REPLACE a page (Step 7)
           |
           v
Step 7: Run PAGE REPLACEMENT ALGORITHM
        - Pick a victim page
        - If modified (dirty), write to disk first
        - Mark victim's page table entry as invalid
           |
           v
Step 8: Load the needed page from disk to the free frame
        +------+                    +-----+
        | Disk |====================>| RAM |
        +------+  (This is SLOW!)   +-----+
           |
           v
Step 9: Update page table
        +------------+
        | Page Table |---> Page 5: Frame = 7, Valid = 1
        +------------+
           |
           v
Step 10: Resume the process from where it stopped
         +-----+
         | CPU |---> Continues executing happily!
         +-----+
```

### Performance Impact

```
Effective Access Time (EAT) = (1 - p) * memory_access_time + p * page_fault_time

Where: p = page fault rate (probability of a fault)

Example:
- Memory access time = 100 nanoseconds
- Page fault service time = 8 milliseconds = 8,000,000 nanoseconds

If p = 0.001 (1 fault per 1000 accesses):
EAT = (0.999 * 100) + (0.001 * 8,000,000)
    = 99.9 + 8,000
    = 8,099.9 nanoseconds  <-- 80x slower than no faults!

LESSON: Even a small fault rate has HUGE performance impact!
```

---

## Page Replacement Algorithms

When memory is full and we need to bring in a new page, which page do we kick out?

### The Coffee Shop Analogy

```
Imagine a coffee shop with only 3 tables (frames).
All tables are full. A new customer (page) arrives.
Who do you ask to leave?

FIFO:    "Whoever has been here LONGEST must go!"
LRU:     "Whoever hasn't ordered anything for the LONGEST time must go!"
Optimal: "Whoever won't order anything for the LONGEST time must go!"
         (Requires psychic powers!)
Clock:   "Let me check who's been active recently... *spins wheel*"
```

---

### 1. FIFO (First-In, First-Out)

**Rule:** The page that arrived first gets replaced first.

```
Simple Queue Structure:

    FRONT                      BACK
    (oldest)                   (newest)
    +---+---+---+---+---+
    | A | B | C | D | E | ---> New pages enter here
    +---+---+---+---+---+
      ^
      |
      Victim (gets replaced)
```

#### Worked Example: FIFO

```
Reference String: 7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1
Frames: 3

Step-by-step:
+------+----------+----------+----------+-------+
| Ref  | Frame 0  | Frame 1  | Frame 2  | Fault?|
+------+----------+----------+----------+-------+
|  7   |    7     |    -     |    -     |  Yes  | <- 7 enters
|  0   |    7     |    0     |    -     |  Yes  | <- 0 enters
|  1   |    7     |    0     |    1     |  Yes  | <- 1 enters
|  2   |    2     |    0     |    1     |  Yes  | <- 7 out, 2 in (7 was oldest)
|  0   |    2     |    0     |    1     |  No   | <- 0 already in memory!
|  3   |    2     |    3     |    1     |  Yes  | <- 0 out, 3 in (0 was oldest)
|  0   |    2     |    3     |    0     |  Yes  | <- 1 out, 0 in (1 was oldest)
|  4   |    4     |    3     |    0     |  Yes  | <- 2 out, 4 in
|  2   |    4     |    2     |    0     |  Yes  | <- 3 out, 2 in
|  3   |    4     |    2     |    3     |  Yes  | <- 0 out, 3 in
|  0   |    0     |    2     |    3     |  Yes  | <- 4 out, 0 in
|  3   |    0     |    2     |    3     |  No   |
|  2   |    0     |    2     |    3     |  No   |
|  1   |    0     |    1     |    3     |  Yes  | <- 2 out, 1 in
|  2   |    0     |    1     |    2     |  Yes  | <- 3 out, 2 in
|  0   |    0     |    1     |    2     |  No   |
|  1   |    0     |    1     |    2     |  No   |
|  7   |    7     |    1     |    2     |  Yes  | <- 0 out, 7 in
|  0   |    7     |    0     |    2     |  Yes  | <- 1 out, 0 in
|  1   |    7     |    0     |    1     |  Yes  | <- 2 out, 1 in
+------+----------+----------+----------+-------+

Total Page Faults: 15
```

**Pros:** Simple to implement!
**Cons:** Doesn't consider how often a page is used. Can replace frequently-used pages!

---

### 2. Optimal (OPT) - The Theoretical Best

**Rule:** Replace the page that will NOT be used for the longest time in the future.

```
Future Knowledge Required:

Current memory: [A, B, C]
Need to load: D

Future references: ... X, B, A, Y, Z, C, ...
                          ^     ^     ^
                          |     |     |
                     B used  A used  C used
                      soon   soon    LATER

Decision: Replace C (used furthest in future)
```

#### Worked Example: Optimal

```
Reference String: 7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1
Frames: 3

+------+----------+----------+----------+-------+--------------------------------+
| Ref  | Frame 0  | Frame 1  | Frame 2  | Fault?| Decision Logic                 |
+------+----------+----------+----------+-------+--------------------------------+
|  7   |    7     |    -     |    -     |  Yes  |                                |
|  0   |    7     |    0     |    -     |  Yes  |                                |
|  1   |    7     |    0     |    1     |  Yes  |                                |
|  2   |    2     |    0     |    1     |  Yes  | Future: 7 never, 0 at pos 5,   |
|      |          |          |          |       | 1 at pos 14 -> Replace 7       |
|  0   |    2     |    0     |    1     |  No   |                                |
|  3   |    2     |    0     |    3     |  Yes  | 2 at pos 9, 0 at pos 7,        |
|      |          |          |          |       | 1 at pos 14 -> Replace 1       |
|  0   |    2     |    0     |    3     |  No   |                                |
|  4   |    2     |    4     |    3     |  Yes  | 2 at pos 9, 0 at pos 11,       |
|      |          |          |          |       | 3 at pos 10 -> Replace 0       |
|  2   |    2     |    4     |    3     |  No   |                                |
|  3   |    2     |    4     |    3     |  No   |                                |
|  0   |    2     |    0     |    3     |  Yes  | 2 at pos 13, 4 never,          |
|      |          |          |          |       | 3 at pos 12 -> Replace 4       |
|  3   |    2     |    0     |    3     |  No   |                                |
|  2   |    2     |    0     |    3     |  No   |                                |
|  1   |    2     |    1     |    3     |  Yes  | Future refs: 2,0,1,7,0,1       |
|      |          |          |          |       | 0 at pos 16, 3 never -> Rep. 3 |
|      |          |          |          |       | Actually replace 0 (soonest)   |
+------+----------+----------+----------+-------+--------------------------------+

Total Page Faults: 9 (BEST POSSIBLE!)
```

**Pros:** Minimum possible page faults - the gold standard!
**Cons:** IMPOSSIBLE to implement (requires future knowledge). Used only for comparison.

---

### 3. LRU (Least Recently Used)

**Rule:** Replace the page that hasn't been used for the longest time.

```
Intuition: "If you haven't used it recently, you probably won't need it soon."

Access History (most recent on right):
Time: -------------------------------------------->
      |   C   |   A   |   B   |   A   |   C   |

Current priority: B (oldest access) < A < C (most recent)

If we need to replace: B gets kicked out!
```

#### Worked Example: LRU

```
Reference String: 7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2
Frames: 3

We track "last used time" for each page:

+------+--------+--------+--------+-------+----------------------------------+
| Ref  | Frame0 | Frame1 | Frame2 | Fault?| Last Used Times (1=oldest)       |
+------+--------+--------+--------+-------+----------------------------------+
|  7   |   7    |   -    |   -    |  Yes  | 7:1                              |
|  0   |   7    |   0    |   -    |  Yes  | 7:1, 0:2                         |
|  1   |   7    |   0    |   1    |  Yes  | 7:1, 0:2, 1:3                    |
|  2   |   2    |   0    |   1    |  Yes  | 7 is LRU (time 1) -> Replace 7   |
|      |        |        |        |       | 0:2, 1:3, 2:4                    |
|  0   |   2    |   0    |   1    |  No   | 2:4, 1:3, 0:5 (0 refreshed!)     |
|  3   |   2    |   0    |   3    |  Yes  | 1 is LRU (time 3) -> Replace 1   |
|      |        |        |        |       | 2:4, 0:5, 3:6                    |
|  0   |   2    |   0    |   3    |  No   | 2:4, 3:6, 0:7                    |
|  4   |   4    |   0    |   3    |  Yes  | 2 is LRU (time 4) -> Replace 2   |
|      |        |        |        |       | 0:7, 3:6, 4:8                    |
|  2   |   4    |   2    |   3    |  Yes  | 0 is LRU (time 7) -> Replace 0   |
|      |        |        |        |       | 3:6, 4:8, 2:9                    |
|  3   |   4    |   2    |   3    |  No   | 4:8, 2:9, 3:10                   |
|  0   |   0    |   2    |   3    |  Yes  | 4 is LRU (time 8) -> Replace 4   |
|      |        |        |        |       | 2:9, 3:10, 0:11                  |
|  3   |   0    |   2    |   3    |  No   | 2:9, 0:11, 3:12                  |
|  2   |   0    |   2    |   3    |  No   | 0:11, 3:12, 2:13                 |
|  1   |   1    |   2    |   3    |  Yes  | 0 is LRU (time 11) -> Replace 0  |
|      |        |        |        |       | 3:12, 2:13, 1:14                 |
|  2   |   1    |   2    |   3    |  No   | 3:12, 1:14, 2:15                 |
+------+--------+--------+--------+-------+----------------------------------+

Total Page Faults: 12
```

**Pros:** Good approximation of Optimal in practice!
**Cons:** Requires tracking access times - can be expensive.

#### LRU Implementation Options

```
Option 1: Counter-Based
+-------+--------+-----------+
| Page  | Frame  | Timestamp |
+-------+--------+-----------+
|   A   |   0    |   1045    |
|   B   |   1    |   1099    | <- Most recent
|   C   |   2    |   1023    | <- LRU (lowest timestamp)
+-------+--------+-----------+

Option 2: Stack-Based
Every access moves page to TOP:

       +---+
 TOP   | B | <- Most recently used
       +---+
       | A |
       +---+
BOTTOM | C | <- Least recently used (victim!)
       +---+
```

---

### 4. Clock (Second Chance) Algorithm

**Rule:** Give pages a "second chance" before replacing them. Uses a reference bit.

```
The Clock Analogy:

Imagine pages arranged in a circle with a clock hand.
Each page has a "reference bit" (0 or 1).

      Reference bit = 1 means "I was used recently!"
      Reference bit = 0 means "I haven't been used"

           12
            |
     +------+------+
     |  A(1)       |  B(0)
  9--+      *      +--3    (* = clock hand position)
     |  D(1)       |  C(1)
     +------+------+
            |
           6

When we need a victim:
1. Check page at clock hand
2. If reference bit = 1: Set to 0, move hand (second chance!)
3. If reference bit = 0: This is our victim!
```

#### Worked Example: Clock Algorithm

```
Reference String: 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5
Frames: 3

Legend: Page(Reference Bit), ^ = Clock hand position

+-----+-------------------+-------+--------------------------------+
| Ref | Frames            | Fault?| Action                         |
+-----+-------------------+-------+--------------------------------+
|  1  | [1(1), -, -]^     |  Yes  | Load 1, set ref=1              |
|  2  | [1(1), 2(1)^, -]  |  Yes  | Load 2, set ref=1              |
|  3  | [1(1), 2(1), 3(1)]^| Yes  | Load 3, set ref=1              |
+-----+-------------------+-------+--------------------------------+
Memory full! Clock at position after 3.

|  4  | Need to replace!  |  Yes  | Hand at 1(1): set to 1(0), move|
|     |                   |       | Hand at 2(1): set to 2(0), move|
|     |                   |       | Hand at 3(1): set to 3(0), move|
|     |                   |       | Hand at 1(0): VICTIM! Replace  |
|     | [4(1), 2(0), 3(0)]|       |                                |
+-----+-------------------+-------+--------------------------------+
|  1  | Need to replace!  |  Yes  | Hand at 2(0): VICTIM! Replace  |
|     | [4(1), 1(1), 3(0)]|       |                                |
+-----+-------------------+-------+--------------------------------+
|  2  | Need to replace!  |  Yes  | Hand at 3(0): VICTIM! Replace  |
|     | [4(1), 1(1), 2(1)]|       |                                |
+-----+-------------------+-------+--------------------------------+
|  5  | Need to replace!  |  Yes  | Hand at 4(1): set to 4(0), move|
|     |                   |       | Hand at 1(1): set to 1(0), move|
|     |                   |       | Hand at 2(1): set to 2(0), move|
|     |                   |       | Hand at 4(0): VICTIM! Replace  |
|     | [5(1), 1(0), 2(0)]|       |                                |
+-----+-------------------+-------+--------------------------------+
|  1  | [5(1), 1(1), 2(0)]|  No   | Hit! Set ref=1                 |
|  2  | [5(1), 1(1), 2(1)]|  No   | Hit! Set ref=1                 |
+-----+-------------------+-------+--------------------------------+
|  3  | Need to replace!  |  Yes  | Hand at 5(1): set to 5(0), move|
|     |                   |       | Hand at 1(1): set to 1(0), move|
|     |                   |       | Hand at 2(1): set to 2(0), move|
|     |                   |       | Hand at 5(0): VICTIM!          |
|     | [3(1), 1(0), 2(0)]|       |                                |
+-----+-------------------+-------+--------------------------------+
|  4  | Need to replace!  |  Yes  | Hand at 1(0): VICTIM!          |
|     | [3(1), 4(1), 2(0)]|       |                                |
+-----+-------------------+-------+--------------------------------+
|  5  | Need to replace!  |  Yes  | Hand at 2(0): VICTIM!          |
|     | [3(1), 4(1), 5(1)]|       |                                |
+-----+-------------------+-------+--------------------------------+

Total Page Faults: 10
```

**Pros:** Efficient approximation of LRU with low overhead!
**Cons:** Can cycle through all pages on heavy load.

---

### Algorithm Comparison Summary

```
+------------+--------+-------------+------------------+----------------+
| Algorithm  | Faults | Complexity  | Belady's Anomaly | Practical?     |
+------------+--------+-------------+------------------+----------------+
| FIFO       | Most   | O(1)        | YES!             | Yes, but poor  |
| Optimal    | Least  | N/A         | No               | No (theory)    |
| LRU        | Good   | O(n) or O(1)| No               | Yes, preferred |
| Clock      | Good   | O(1)        | YES!             | Yes, efficient |
+------------+--------+-------------+------------------+----------------+

Performance (Best to Worst): Optimal > LRU > Clock > FIFO

Reality Check:
- Use LRU when you can afford the overhead
- Use Clock when you need efficiency
- Avoid FIFO unless simplicity is paramount
```

---

## Belady's Anomaly: The Weird Paradox

### What Is It?

**Belady's Anomaly:** The counterintuitive situation where adding MORE memory frames causes MORE page faults!

```
Normal Expectation:          Belady's Anomaly:

More frames = Fewer faults   More frames = MORE faults?!
      |                            |
      v                            v
    +---+                        +---+
    |   |                        |   |
    | 9 | faults with 3 frames   | 9 | faults with 3 frames
    |   |                        |   |
    +---+                        +---+
      |                            |
      v                            v
    +---+                        +---+
    |   |                        |   |
    | 7 | faults with 4 frames   | 10| faults with 4 frames  <-- WHAT?!
    |   |                        |   |
    +---+                        +---+
```

### Example Demonstrating Belady's Anomaly

```
Reference String: 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5

FIFO with 3 frames:
+-----+--------+--------+--------+-------+
| Ref | Frame0 | Frame1 | Frame2 | Fault |
+-----+--------+--------+--------+-------+
|  1  |   1    |   -    |   -    |  Yes  |
|  2  |   1    |   2    |   -    |  Yes  |
|  3  |   1    |   2    |   3    |  Yes  |
|  4  |   4    |   2    |   3    |  Yes  | <- 1 out
|  1  |   4    |   1    |   3    |  Yes  | <- 2 out
|  2  |   4    |   1    |   2    |  Yes  | <- 3 out
|  5  |   5    |   1    |   2    |  Yes  | <- 4 out
|  1  |   5    |   1    |   2    |  No   |
|  2  |   5    |   1    |   2    |  No   |
|  3  |   5    |   3    |   2    |  Yes  | <- 1 out
|  4  |   5    |   3    |   4    |  Yes  | <- 2 out
|  5  |   5    |   3    |   4    |  No   |
+-----+--------+--------+--------+-------+
Total with 3 frames: 9 faults

FIFO with 4 frames:
+-----+--------+--------+--------+--------+-------+
| Ref | Frame0 | Frame1 | Frame2 | Frame3 | Fault |
+-----+--------+--------+--------+--------+-------+
|  1  |   1    |   -    |   -    |   -    |  Yes  |
|  2  |   1    |   2    |   -    |   -    |  Yes  |
|  3  |   1    |   2    |   3    |   -    |  Yes  |
|  4  |   1    |   2    |   3    |   4    |  Yes  |
|  1  |   1    |   2    |   3    |   4    |  No   |
|  2  |   1    |   2    |   3    |   4    |  No   |
|  5  |   5    |   2    |   3    |   4    |  Yes  | <- 1 out
|  1  |   5    |   1    |   3    |   4    |  Yes  | <- 2 out
|  2  |   5    |   1    |   2    |   4    |  Yes  | <- 3 out
|  3  |   5    |   1    |   2    |   3    |  Yes  | <- 4 out
|  4  |   4    |   1    |   2    |   3    |  Yes  | <- 5 out
|  5  |   4    |   5    |   2    |   3    |  Yes  | <- 1 out
+-----+--------+--------+--------+--------+-------+
Total with 4 frames: 10 faults  <-- ONE MORE FAULT!
```

### Which Algorithms Suffer?

```
+------------------------+------------------+
| SUFFERS from Belady's  | IMMUNE to Belady |
+------------------------+------------------+
| FIFO                   | Optimal          |
| Second Chance (Clock)  | LRU              |
| Random                 | LFU              |
+------------------------+------------------+

Why are some immune? They have the "Stack Property":
- Pages in memory with N frames are a SUBSET of pages with N+1 frames
- FIFO doesn't have this: order of arrival doesn't equal order of usefulness!
```

---

## Working Set Model

### The Concept

A process's **working set** is the set of pages it actively uses during a time window.

```
Locality of Reference:

Programs don't access memory randomly. They have "localities" -
sets of pages used together during a phase of execution.

Time ---->
+--------+--------+--------+--------+--------+
| Phase1 | Phase2 | Phase3 | Phase2 | Phase4 |
+--------+--------+--------+--------+--------+
    |        |        |        |        |
    v        v        v        v        v
 {A,B,C}  {D,E,F}  {G,H}   {D,E,F}  {I,J,K}

Each phase uses different pages (the "working set" for that phase)
```

### Working Set Definition

```
Working Set at time t with window delta:

WS(t, delta) = { pages referenced in the interval [t - delta, t] }

Example:
Time:        1  2  3  4  5  6  7  8  9  10
References:  A  B  A  C  B  D  D  E  E  F

If delta = 4 (window of last 4 references):

At t=10: WS = {D, E, F} (refs at t=7,8,9,10)
At t=6:  WS = {B, C, D} (refs at t=3,4,5,6)
```

### Using Working Set for Frame Allocation

```
+----------+------------------+----------------+
| Process  | Working Set Size | Frames Needed  |
+----------+------------------+----------------+
|    P1    |        5         |       5        |
|    P2    |        3         |       3        |
|    P3    |        7         |       7        |
+----------+------------------+----------------+
            Total Demand:           15 frames

Available Physical Frames: 12

PROBLEM! Demand (15) > Supply (12)
SOLUTION: Suspend one process or face THRASHING!
```

---

## Thrashing: When Everything Falls Apart

### What Is Thrashing?

**Thrashing** occurs when the system spends more time swapping pages than actually executing processes.

```
The Death Spiral:

    CPU Utilization
          ^
          |     /\
          |    /  \
          |   /    \   <-- Sweet spot
          |  /      \
          | /        \
          |/          \________   <-- Thrashing zone!
          +-------------------->
            Degree of Multiprogramming
            (# of processes in memory)

As you add more processes:
1. Initially: More processes = Better CPU utilization
2. Sweet spot: Optimal balance
3. Thrashing: Too many processes = Everything slows down!
```

### The Thrashing Cycle

```
+------------------+
| Too many         |
| processes loaded |
+--------+---------+
         |
         v
+------------------+
| Each process     |
| gets few frames  |
+--------+---------+
         |
         v
+------------------+
| Processes can't  |
| hold working set |
+--------+---------+
         |
         v
+------------------+
| Frequent page    |
| faults occur     |
+--------+---------+
         |
         v
+------------------+
| CPU waits for    |
| disk I/O         |
+--------+---------+
         |
         v
+------------------+
| CPU utilization  |
| drops            |
+--------+---------+
         |
         v
+------------------+
| OS thinks: "CPU  |
| idle? Load more  |
| processes!"      |
+--------+---------+
         |
         +--------> Back to the top! DOOM LOOP!
```

### Solutions to Thrashing

#### 1. Working Set Strategy

```
Rule: Only run processes if their working sets fit in memory

Total Working Set Sizes = Sum of all WSSi
If Total > Available Memory:
    Suspend a process!

+----------+------+
| Process  | WSS  |
+----------+------+
|    A     |  4   |
|    B     |  3   |
|    C     |  5   |
|    D     |  4   |
+----------+------+
     Total = 16 frames needed

Available: 12 frames

Action: Suspend D (or another), run A, B, C with 12 frames.
```

#### 2. Page Fault Frequency (PFF)

```
Monitor page fault rate and adjust dynamically:

Fault Rate
    ^
    |         UPPER BOUND (too many faults!)
    |---------*****************---------
    |        *                 *
    |       *                   *
    |      *    Acceptable      *
    |     *       Zone           *
    |---------*****************---------
    |         LOWER BOUND (wasting frames!)
    +---------------------------------->
                                    Time

Actions:
- Fault rate > Upper: GIVE more frames to process
- Fault rate < Lower: TAKE frames from process
- Can't give more frames: SUSPEND a process
```

#### 3. Load Control

```
Simply limit the number of active processes:

                        Admission Control
                              |
                              v
New Process --> [Queue] --> [Can we fit its working set?]
                                   |
                    +--------------+--------------+
                    |                             |
                   YES                           NO
                    |                             |
                    v                             v
              [Admit to memory]            [Wait in queue]
```

---

## Swap Space

### What Is Swap Space?

**Swap space** is a dedicated area on disk used to hold pages that have been swapped out of physical memory.

```
Memory Hierarchy with Swap:

+------------------+  Fastest, smallest, most expensive
|   CPU Registers  |
+------------------+
        |
        v
+------------------+
|   CPU Cache      |
+------------------+
        |
        v
+------------------+
|   Physical RAM   | <-- Pages actively in use
+------------------+
        |
        v
+------------------+
|   SWAP SPACE     | <-- Overflow parking lot for RAM
|   (on SSD/HDD)   |
+------------------+
        |
        v
+------------------+
|   File System    | <-- Program executables, data files
+------------------+  Slowest, largest, cheapest
```

### Swap Space Organization

```
Option 1: Swap Partition (Dedicated)
+--------------------------------------------------+
|     DISK                                         |
|  +---------------+  +-------------------------+  |
|  | Swap Partition|  |    File System          |  |
|  |   (8 GB)      |  |   (Rest of disk)        |  |
|  +---------------+  +-------------------------+  |
+--------------------------------------------------+
Pros: Fast, no fragmentation
Cons: Fixed size, wastes space if unused

Option 2: Swap File (Flexible)
+--------------------------------------------------+
|     DISK (File System)                           |
|  +----------------------------------------------+|
|  | ... | swapfile | ... | mydata.txt | ...     ||
|  +----------------------------------------------+|
+--------------------------------------------------+
Pros: Flexible size, easy to add/remove
Cons: May fragment, slightly slower
```

### Page Lifecycle with Swap

```
A page's journey:

1. Process created, pages allocated (not in RAM yet)

2. First access -> Page Fault -> Load from executable file

3. Page modified? Marked as "dirty"

4. Memory pressure -> Page must be evicted:
   - Clean page: Just discard (can reload from file)
   - Dirty page: MUST write to swap first!

5. Page needed again -> Load from swap (if dirty) or file (if clean)

      +----------+
      |  Process |
      |  Virtual |
      |  Memory  |
      +----+-----+
           |
     Page Fault!
           |
           v
   +-------+-------+
   |  Is it in     |
   |  swap space?  |
   +-------+-------+
       |       |
      YES     NO
       |       |
       v       v
   +-------+ +-------+
   | Load  | | Load  |
   | from  | | from  |
   | SWAP  | | FILE  |
   +-------+ +-------+
```

---

## Test Yourself

Test your understanding with these questions!

### Question 1: Basic Concepts

**What is the main benefit of virtual memory?**

<details>
<summary>Click to reveal answer</summary>

Virtual memory allows:
1. Programs to run even if they're larger than physical RAM
2. Multiple programs to run simultaneously, each thinking they have full memory
3. Memory isolation between processes for security
4. Simplified memory management for programmers

The key insight: Virtual memory creates an abstraction where each process believes it has a large, contiguous address space, while the OS maps it to physical RAM (and disk) behind the scenes.

</details>

---

### Question 2: Page Fault Handling

**A process accesses a page that has valid=0 in its page table. List the steps the OS takes to handle this.**

<details>
<summary>Click to reveal answer</summary>

1. **Trap to OS** - Hardware detects invalid bit, triggers interrupt
2. **Save state** - OS saves registers, program counter
3. **Determine page needed** - Analyze the faulting address
4. **Validate access** - Check if address is legal for this process
5. **Find free frame** - Or use page replacement if memory is full
6. **Disk I/O** - Schedule read of page from disk
7. **Update page table** - Set frame number, set valid=1
8. **Restart instruction** - Resume process at the faulting instruction

</details>

---

### Question 3: FIFO Algorithm

**Given reference string: 4, 7, 6, 1, 7, 6, 1, 2, 7, 2 with 3 frames, calculate page faults using FIFO.**

<details>
<summary>Click to reveal answer</summary>

```
+-----+--------+--------+--------+-------+
| Ref | Frame0 | Frame1 | Frame2 | Fault |
+-----+--------+--------+--------+-------+
|  4  |   4    |   -    |   -    |  Yes  |
|  7  |   4    |   7    |   -    |  Yes  |
|  6  |   4    |   7    |   6    |  Yes  |
|  1  |   1    |   7    |   6    |  Yes  | <- 4 out (oldest)
|  7  |   1    |   7    |   6    |  No   |
|  6  |   1    |   7    |   6    |  No   |
|  1  |   1    |   7    |   6    |  No   |
|  2  |   1    |   2    |   6    |  Yes  | <- 7 out (oldest)
|  7  |   1    |   2    |   7    |  Yes  | <- 6 out (oldest)
|  2  |   1    |   2    |   7    |  No   |
+-----+--------+--------+--------+-------+

Total Page Faults: 6
```

</details>

---

### Question 4: LRU Algorithm

**Using the same reference string (4, 7, 6, 1, 7, 6, 1, 2, 7, 2) with 3 frames, calculate page faults using LRU.**

<details>
<summary>Click to reveal answer</summary>

```
+-----+--------+--------+--------+-------+--------------------------+
| Ref | Frame0 | Frame1 | Frame2 | Fault | LRU Order (right=recent) |
+-----+--------+--------+--------+-------+--------------------------+
|  4  |   4    |   -    |   -    |  Yes  | 4                        |
|  7  |   4    |   7    |   -    |  Yes  | 4, 7                     |
|  6  |   4    |   7    |   6    |  Yes  | 4, 7, 6                  |
|  1  |   1    |   7    |   6    |  Yes  | 7, 6, 1 (4 was LRU)      |
|  7  |   1    |   7    |   6    |  No   | 6, 1, 7                  |
|  6  |   1    |   7    |   6    |  No   | 1, 7, 6                  |
|  1  |   1    |   7    |   6    |  No   | 7, 6, 1                  |
|  2  |   1    |   2    |   6    |  Yes  | 6, 1, 2 (7 was LRU)      |
|  7  |   1    |   2    |   7    |  Yes  | 1, 2, 7 (6 was LRU)      |
|  2  |   1    |   2    |   7    |  No   | 1, 7, 2                  |
+-----+--------+--------+--------+-------+--------------------------+

Total Page Faults: 6 (same as FIFO in this case)
```

</details>

---

### Question 5: Belady's Anomaly

**Which page replacement algorithm(s) can suffer from Belady's Anomaly? Why?**

<details>
<summary>Click to reveal answer</summary>

**Algorithms that CAN suffer from Belady's Anomaly:**
- FIFO
- Second Chance (Clock)
- Random

**Why they suffer:**
These algorithms don't have the "stack property." The stack property means that the set of pages in memory with N frames is always a subset of pages with N+1 frames.

FIFO replaces based on arrival order, not usage. This means a page that arrived early but is frequently used might be replaced, while adding more frames changes which pages get replaced in ways that can hurt performance.

**Algorithms that are IMMUNE:**
- Optimal, LRU, LFU

These maintain the stack property - if a page would be kept with fewer frames, it will definitely be kept with more frames.

</details>

---

### Question 6: Thrashing

**A system has 100 frames of physical memory. Process A has working set size 40, B has 35, C has 30. What happens if we try to run all three?**

<details>
<summary>Click to reveal answer</summary>

Total working set demand: 40 + 35 + 30 = **105 frames**
Available: 100 frames

**Result: THRASHING will occur!**

The system cannot fit all working sets in memory (105 > 100). Processes will constantly page fault as they fight for frames, leading to:
- Extremely high page fault rate
- CPU spending most time waiting for disk I/O
- Minimal actual process execution

**Solutions:**
1. Suspend one process (e.g., suspend C to leave A+B = 75 frames, which fits)
2. Reduce working set sizes (optimize programs)
3. Add more physical memory

</details>

---

### Question 7: Optimal Algorithm (Calculation)

**Reference string: 2, 3, 4, 2, 1, 3, 7, 5, 4, 3 with 3 frames. Calculate faults using Optimal algorithm.**

<details>
<summary>Click to reveal answer</summary>

```
+-----+--------+--------+--------+-------+--------------------------------+
| Ref | Frame0 | Frame1 | Frame2 | Fault | Future Usage Analysis          |
+-----+--------+--------+--------+-------+--------------------------------+
|  2  |   2    |   -    |   -    |  Yes  |                                |
|  3  |   2    |   3    |   -    |  Yes  |                                |
|  4  |   2    |   3    |   4    |  Yes  |                                |
|  2  |   2    |   3    |   4    |  No   |                                |
|  1  |   2    |   3    |   1    |  Yes  | 2 at pos 6(never), 3 at pos 6, |
|     |        |        |        |       | 4 at pos 9 -> Replace 4(furthest)|
|     |        |        |        |       | Wait, 2 never used again.      |
|     |        |        |        |       | 3 at pos 6, 4 at pos 9.        |
|     |        |        |        |       | 2 not used -> Replace 2        |
|     |   1    |   3    |   4    |       | Actually: 2->never, 3->pos6,   |
|     |        |        |        |       | 4->pos9. Replace 2!            |
|  3  |   1    |   3    |   4    |  No   |                                |
|  7  |   7    |   3    |   4    |  Yes  | 1->never, 3->pos10, 4->pos9    |
|     |        |        |        |       | Replace 1 (never used again)   |
|  5  |   7    |   5    |   4    |  Yes  | 7->never, 3->pos10, 4->pos9    |
|     |        |        |        |       | Replace 7 (never used again)   |
|     |        |        |        |       | Wait, need to recheck...       |
+-----+--------+--------+--------+-------+--------------------------------+

Let me redo this more carefully:

Position: 1  2  3  4  5  6  7  8  9  10
String:   2  3  4  2  1  3  7  5  4  3

+-----+--------+--------+--------+-------+
| Pos | Frame0 | Frame1 | Frame2 | Fault |
+-----+--------+--------+--------+-------+
|  1  |   2    |   -    |   -    |  Yes  |
|  2  |   2    |   3    |   -    |  Yes  |
|  3  |   2    |   3    |   4    |  Yes  |
|  4  |   2    |   3    |   4    |  No   | (2 is in memory)
|  5  |   2    |   3    |   1    |  Yes  | Future: 2->never, 3->pos6, 4->pos9
|     |        |        |        |       | Replace 2 (furthest/never)
|     |   1    |   3    |   4    |       |
|  6  |   1    |   3    |   4    |  No   | (3 is in memory)
|  7  |   7    |   3    |   4    |  Yes  | 1->never, 3->pos10, 4->pos9
|     |        |        |        |       | Replace 1 (never used)
|  8  |   7    |   3    |   5    |  Yes  | 7->never, 3->pos10, 4->pos9
|     |        |        |        |       | Replace 7 (never used)
|     |   5    |   3    |   4    |       |
|  9  |   5    |   3    |   4    |  No   | (4 is in memory)
| 10  |   5    |   3    |   4    |  No   | (3 is in memory)
+-----+--------+--------+--------+-------+

Total Page Faults: 7
```

</details>

---

### Question 8: Working Set

**What is a "working set" and why is it important for preventing thrashing?**

<details>
<summary>Click to reveal answer</summary>

**Working Set Definition:**
The working set of a process is the set of pages that the process has referenced within a recent time window (delta). It represents the pages the process actively needs.

**Importance for Preventing Thrashing:**

1. **Frame Allocation:** If we allocate at least as many frames as a process's working set size, that process will have minimal page faults.

2. **Admission Control:** Before admitting a new process, check:
   - Sum of all working set sizes <= Available frames
   - If not, don't admit the process (or suspend one)

3. **Dynamic Adjustment:** As a process moves through different phases, its working set changes. The OS can adjust frame allocation accordingly.

**Formula:**
- Total Demand D = Sum of all WSS (Working Set Sizes)
- If D > Available Frames m, thrashing will occur
- Solution: Suspend processes until D <= m

</details>

---

## Quick Reference Card

```
+------------------------------------------------------------------+
|                    VIRTUAL MEMORY CHEAT SHEET                     |
+------------------------------------------------------------------+

FORMULAS:
---------
Effective Access Time = (1-p)*m + p*f
  where: p = page fault rate, m = memory access time, f = fault time

Working Set Demand = Sum of all process working set sizes
Thrashing if: Total Demand > Available Frames

ALGORITHM COMPARISON:
--------------------
| Algorithm | Complexity | Belady's? | Performance |
|-----------|------------|-----------|-------------|
| FIFO      | O(1)       | YES       | Poor        |
| Optimal   | N/A        | No        | Best        |
| LRU       | O(n)       | No        | Good        |
| Clock     | O(1)       | YES       | Good        |

PAGE FAULT HANDLING (9 Steps):
-----------------------------
1. Trap -> 2. Save State -> 3. Find Page -> 4. Validate
5. Get Frame -> 6. Handle Dirty Page -> 7. Load Page
8. Update Table -> 9. Resume Process

THRASHING SOLUTIONS:
-------------------
1. Working Set Model - only run what fits
2. Page Fault Frequency - monitor and adjust
3. Load Control - limit multiprogramming degree

+------------------------------------------------------------------+
```

---

## Summary

Virtual memory is one of the most important abstractions in operating systems. It allows programs to:
- Run even when they're larger than physical memory
- Be isolated from each other for security
- Share memory efficiently when appropriate

The key concepts to remember:
1. **Demand Paging:** Load pages only when needed
2. **Page Faults:** Handled by the OS, expensive but necessary
3. **Page Replacement:** Choose victims wisely (LRU > FIFO)
4. **Thrashing:** Too many processes = everyone suffers
5. **Working Set:** Keep track of what each process truly needs

Happy learning!
