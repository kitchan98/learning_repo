# Disk Management and File Systems: A Fun Guide

> **The Grand Library Analogy**: Imagine your computer's storage as a massive library. The **file system** is the organizational system (Dewey Decimal), **directories** are the sections and shelves, **files** are the books, and the **disk head** is the librarian walking through aisles to fetch your books!

---

## Table of Contents
1. [File System Fundamentals](#1-file-system-fundamentals)
2. [Directory Structures](#2-directory-structures)
3. [File Allocation Methods](#3-file-allocation-methods)
4. [Disk Scheduling Algorithms](#4-disk-scheduling-algorithms)
5. [Free Space Management](#5-free-space-management)
6. [Spooling and Buffering](#6-spooling-and-buffering)
7. [SSD vs HDD](#7-ssd-vs-hdd)
8. [Test Yourself](#8-test-yourself)

---

## 1. File System Fundamentals

### What is a File System?

Think of a file system as the **master organization system** of a library. Without it, books (files) would be scattered randomly on the floor. The file system provides:

- **Structure**: How files are organized
- **Naming**: How files are identified
- **Access Control**: Who can read/modify what
- **Storage Management**: Where files physically live

### The Library Architecture (File System Layers)

```
+------------------------------------------+
|        User Application (You)            |  <-- "I want to read Harry Potter"
+------------------------------------------+
                    |
+------------------------------------------+
|     Logical File System (Card Catalog)   |  <-- Looks up book metadata
+------------------------------------------+
                    |
+------------------------------------------+
|   Virtual File System (Universal Index)  |  <-- Works with different systems
+------------------------------------------+
                    |
+------------------------------------------+
|    Physical File System (Shelf Manager)  |  <-- Knows exact shelf locations
+------------------------------------------+
                    |
+------------------------------------------+
|        Disk (The Actual Shelves)         |  <-- Where books physically sit
+------------------------------------------+
```

### Popular File Systems (Different Library Systems)

| File System | Used By | Special Features |
|-------------|---------|------------------|
| **FAT32** | USB drives, older Windows | Simple, universal compatibility |
| **NTFS** | Modern Windows | Encryption, permissions, large files |
| **ext4** | Linux | Journaling, fast, reliable |
| **APFS** | macOS/iOS | Snapshots, encryption, SSD-optimized |
| **HFS+** | Older macOS | Legacy Apple support |

### File Attributes (Book Properties)

Every file has metadata, like a library book has a catalog card:

```
+--------------------------------+
|     FILE: vacation_photo.jpg   |
+--------------------------------+
| Name:       vacation_photo     |
| Extension:  .jpg               |
| Size:       2.4 MB             |
| Created:    2024-01-15         |
| Modified:   2024-01-16         |
| Owner:      alice              |
| Permissions: rw-r--r--         |
| Location:   Block 1024         |
+--------------------------------+
```

---

## 2. Directory Structures

Directories are like **sections in a library**. Let's explore how they evolved!

### 2.1 Single-Level Directory

**Analogy**: One giant room with ALL books on ONE shelf. Chaos!

```
+--------------------------------------------------+
|                   ROOT DIRECTORY                  |
+--------------------------------------------------+
| file1.txt | file2.txt | report.doc | photo.jpg  |
| data.csv  | notes.txt | game.exe   | music.mp3  |
+--------------------------------------------------+
```

| Pros | Cons |
|------|------|
| Simple to implement | No organization possible |
| Fast for few files | Name collisions (two "notes.txt"?) |
| Easy operations | Slow search with many files |

### 2.2 Two-Level Directory

**Analogy**: Each library member gets their own private shelf!

```
+--------------------------------------------------+
|              MASTER FILE DIRECTORY               |
+--------------------------------------------------+
          |              |              |
    +-----+-----+  +-----+-----+  +-----+-----+
    |   ALICE   |  |    BOB    |  |   CAROL   |
    +-----------+  +-----------+  +-----------+
    | notes.txt |  | notes.txt |  | notes.txt |
    | data.csv  |  | game.exe  |  | photo.jpg |
    +-----------+  +-----------+  +-----------+
```

| Pros | Cons |
|------|------|
| Same filenames OK (per user) | No subdirectories |
| User isolation/security | No file sharing between users |
| Faster searching | Limited organization |

### 2.3 Tree-Structured Directory (Most Common!)

**Analogy**: A library with sections, subsections, and shelves - like a family tree!

```
                        [ROOT /]
                           |
         +-----------------+-----------------+
         |                 |                 |
      [home]            [etc]            [var]
         |                 |                 |
    +----+----+         [config]         [log]
    |         |                             |
 [alice]   [bob]                      [system.log]
    |         |
 +--+--+   [docs]
 |     |      |
[docs][pics][report.pdf]
 |
[essay.txt]

Path to essay: /home/alice/docs/essay.txt
```

| Pros | Cons |
|------|------|
| Hierarchical organization | Still no sharing |
| Absolute & relative paths | Deep nesting = slow |
| Most intuitive structure | Complex path management |

### 2.4 Acyclic Graph Directory

**Analogy**: Library books that can appear in MULTIPLE sections via "linking"!

```
                        [ROOT]
                          |
              +-----------+-----------+
              |                       |
          [alice]                   [bob]
              |                       |
         +----+----+             +----+----+
         |         |             |         |
      [docs]    [shared] <------[shared]  [code]
         |         |                       |
   [essay.txt] [project.txt]          [main.py]
```

The `shared` folder is accessible from BOTH alice's and bob's directories!

**Implementation Methods**:
- **Hard Links**: Multiple directory entries point to same file
- **Symbolic Links**: A "shortcut" file pointing to original

| Pros | Cons |
|------|------|
| File sharing enabled! | Complex implementation |
| Flexibility | Deletion is tricky (dangling links) |
| Collaboration support | Must track reference counts |

### 2.5 General Graph Directory

**Analogy**: A library where sections can reference each other in CYCLES!

```
              [ROOT]
                |
        +-------+-------+
        |               |
     [dir_A] <-------> [dir_B]
        |       cycle!    |
     [file1]          [file2]
        |                 |
        +--------+--------+
                 |
              [dir_C]
```

| Pros | Cons |
|------|------|
| Maximum flexibility | Cycles cause infinite loops! |
| Any reference pattern | Requires garbage collection |
| | Expensive to implement |

**Danger Zone**: Without careful management, searching could loop forever!

---

## 3. File Allocation Methods

**The Big Question**: How do we store file data on disk blocks?

Think of disk blocks as **numbered parking spots** in a parking garage.

### 3.1 Contiguous Allocation

**Analogy**: Reserved parking - your car and your friends' cars get ADJACENT spots!

```
File: movie.mp4 (needs 4 blocks)
Starting block: 5
Length: 4

Disk Blocks:
+---+---+---+---+---+---+---+---+---+---+---+---+
| 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10| 11|
+---+---+---+---+---+---+---+---+---+---+---+---+
                    |   MOVIE.MP4   |
                    +---------------+

Directory Entry:
+-------------+---------------+--------+
| File Name   | Start Block   | Length |
+-------------+---------------+--------+
| movie.mp4   |      5        |   4    |
+-------------+---------------+--------+
```

**Direct Access Formula**: To access block `k` of file starting at block `b`:
```
Block Address = b + k
Example: 3rd block of movie.mp4 = 5 + 2 = Block 7
```

| Pros | Cons |
|------|------|
| Super fast sequential access | External fragmentation |
| Easy direct access | Hard to grow files |
| Minimal seeks | Must know size in advance |

### 3.2 Linked Allocation

**Analogy**: A treasure hunt! Each parking spot has a note pointing to the next one.

```
File: document.txt (5 blocks scattered)
Starting block: 2

Disk Blocks (each block has data + pointer):
+---+   +---+   +---+   +---+   +---+
| 2 |-->| 7 |-->| 4 |-->| 15|-->| 9 |-->NULL
+---+   +---+   +---+   +---+   +---+

Block Detail:
+------------------+
|   Data Area      |  (actual file content)
|   (508 bytes)    |
+------------------+
| Next Block: 7    |  (pointer to next - 4 bytes)
+------------------+

Directory Entry:
+-------------+---------------+-----------+
| File Name   | Start Block   | End Block |
+-------------+---------------+-----------+
| document.txt|      2        |     9     |
+-------------+---------------+-----------+
```

| Pros | Cons |
|------|------|
| No external fragmentation | No direct access (must traverse) |
| Files can grow easily | Pointer overhead in each block |
| Simple to implement | Slow random access |
| | Pointer damage = lost file! |

**FAT (File Allocation Table)**: Improvement that stores all pointers in a separate table!

```
FAT Table:
+-------+------+
| Block | Next |
+-------+------+
|   2   |   7  |
|   4   |  15  |
|   7   |   4  |
|   9   |  -1  | (-1 = end of file)
|  15   |   9  |
+-------+------+
```

### 3.3 Indexed Allocation

**Analogy**: A directory of parking spots! One "index card" lists ALL your spots.

```
File: photos.zip (data in blocks 4, 7, 2, 10, 15)
Index Block: 12

Index Block (12):
+-------------------+
| Index Block #12   |
+-------------------+
| Pointer 0 --> 4   |
| Pointer 1 --> 7   |
| Pointer 2 --> 2   |
| Pointer 3 --> 10  |
| Pointer 4 --> 15  |
| Pointer 5 --> -1  |
|       ...         |
+-------------------+

Directory Entry:
+-------------+---------------+
| File Name   | Index Block   |
+-------------+---------------+
| photos.zip  |      12       |
+-------------+---------------+
```

**Direct Access**: To get block `k`, just read `IndexBlock[k]`!

| Pros | Cons |
|------|------|
| Direct access supported | Index block overhead |
| No external fragmentation | Wasted space for small files |
| Files can grow | Limited file size per index block |

### Handling LARGE Files (Multi-Level Indexing)

For huge files, one index block isn't enough!

```
Unix Inode Structure (Simplified):
+---------------------------+
|     INODE (Metadata)      |
+---------------------------+
| Direct Blocks (12)        |-->  [Data] [Data] ... (small files)
+---------------------------+
| Single Indirect           |-->  [Index Block] --> [Data] [Data]...
+---------------------------+
| Double Indirect           |-->  [Index] --> [Index] --> [Data]...
+---------------------------+
| Triple Indirect           |-->  [Index] --> [Index] --> [Index] --> [Data]
+---------------------------+
```

---

## 4. Disk Scheduling Algorithms

### The Librarian Problem

Imagine you're a librarian and readers request books from different aisles. How do you walk to minimize total distance traveled?

```
                    Disk Geometry

    Track 0                                  Track 199
    |                                              |
    v                                              v
    +----------------------------------------------+
    |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
    +----------------------------------------------+
         ^
         |
     Disk Head (Librarian's current position)
```

**Key Formula**:
```
Total Seek Time = Total Head Movement x Seek Time per Track
```

### Working Example Setup

For ALL examples below, we'll use:
- **Request Queue**: 82, 170, 43, 140, 24, 16, 190
- **Initial Head Position**: 50
- **Disk Range**: 0 to 199

---

### 4.1 FCFS (First Come First Serve)

**Analogy**: The librarian serves requests in exact order received - fair but inefficient!

```
Request Order: 82 -> 170 -> 43 -> 140 -> 24 -> 16 -> 190

Head Movement:
50 --> 82 --> 170 --> 43 --> 140 --> 24 --> 16 --> 190

ASCII Visualization:
Track:  0    16  24    43  50      82         140       170      190  199
        |    |   |     |   |       |           |         |        |    |
        +----+---+-----+---+-------+-----------+---------+--------+----+
             ^   ^     ^   ^       ^           ^         ^        ^
             6   5     3   START   1           4         2        7

Movement Calculation:
50 -> 82  = |82 - 50|   =  32
82 -> 170 = |170 - 82|  =  88
170 -> 43 = |43 - 170|  = 127
43 -> 140 = |140 - 43|  =  97
140 -> 24 = |24 - 140|  = 116
24 -> 16  = |16 - 24|   =   8
16 -> 190 = |190 - 16|  = 174
                        ------
Total Head Movement     = 642 tracks
```

| Pros | Cons |
|------|------|
| Fair (no starvation) | Wild back-and-forth movement |
| Simple to implement | Highest seek time |
| Predictable | Not optimized at all |

---

### 4.2 SSTF (Shortest Seek Time First)

**Analogy**: Librarian always walks to the NEAREST requested book first!

```
From position 50, find nearest request each time:

Step 1: At 50, nearest is 43 (distance 7)
Step 2: At 43, nearest is 24 (distance 19)
Step 3: At 24, nearest is 16 (distance 8)
Step 4: At 16, nearest is 82 (distance 66)
Step 5: At 82, nearest is 140 (distance 58)
Step 6: At 140, nearest is 170 (distance 30)
Step 7: At 170, nearest is 190 (distance 20)

Order Served: 43 -> 24 -> 16 -> 82 -> 140 -> 170 -> 190

ASCII Visualization:
Track:  0    16  24    43  50      82         140       170      190  199
        |    |   |     |   |       |           |         |        |    |
        +----+---+-----+---+-------+-----------+---------+--------+----+
             3<--2<----1<--START-->4---------->5-------->6------->7

Movement Calculation:
50 -> 43  = 7
43 -> 24  = 19
24 -> 16  = 8
16 -> 82  = 66
82 -> 140 = 58
140 -> 170 = 30
170 -> 190 = 20
            ----
Total     = 208 tracks  (MUCH better than FCFS's 642!)
```

| Pros | Cons |
|------|------|
| Much better than FCFS | Starvation possible (far requests) |
| Low average seek time | Overhead calculating distances |
| Good throughput | Unpredictable response times |

---

### 4.3 SCAN (Elevator Algorithm)

**Analogy**: The librarian is an elevator - goes all the way to one end, then reverses!

```
Starting at 50, moving toward 199 (right):

Phase 1: Go RIGHT, serve everything in path until disk end
50 -> 82 -> 140 -> 170 -> 190 -> 199 (end)

Phase 2: Reverse LEFT, serve remaining
199 -> 43 -> 24 -> 16

ASCII Visualization:
Track:  0    16  24    43  50      82         140       170      190  199
        |    |   |     |   |       |           |         |        |    |
        +----+---+-----+---+-------+-----------+---------+--------+----+
             7<--6<----5   START-->1---------->2-------->3------->4-->END
                       ^                                              |
                       +<---------------------------------------------+
                                    REVERSE

Movement Calculation:
50 -> 199 (going right to end) = 149
199 -> 16 (going left to last request) = 183
                                        ----
Total                                 = 332 tracks
```

| Pros | Cons |
|------|------|
| No starvation | Goes to disk end (wasteful) |
| Better than SSTF for heavy load | Uneven wait times |
| Uniform wait distribution | |

---

### 4.4 C-SCAN (Circular SCAN)

**Analogy**: The librarian goes one direction only, then "teleports" back to start!

```
Starting at 50, moving toward 199:

Phase 1: Go RIGHT, serve until end
50 -> 82 -> 140 -> 170 -> 190 -> 199

Phase 2: Jump to beginning (0), go RIGHT again
0 -> 16 -> 24 -> 43

ASCII Visualization:
Track:  0    16  24    43  50      82         140       170      190  199
        |    |   |     |   |       |           |         |        |    |
        +----+---+-----+---+-------+-----------+---------+--------+----+
        JUMP>5-->6---->7   START-->1---------->2-------->3------->4-->END
        ^                                                             |
        +<-------------------(teleport back)---------------------------+

Movement Calculation:
50 -> 199 = 149
199 -> 0  = 199 (jump counts as movement)
0 -> 43   = 43
           ----
Total    = 391 tracks
```

| Pros | Cons |
|------|------|
| Very uniform wait times | More movement than SCAN |
| No starvation | Jump overhead |
| Fair for all requests | |

---

### 4.5 LOOK

**Analogy**: Smart elevator - only goes as far as the last floor requested, not to the building's end!

```
Starting at 50, moving toward 199:

Phase 1: Go RIGHT, but only to last request (190, not 199!)
50 -> 82 -> 140 -> 170 -> 190

Phase 2: Reverse LEFT to remaining requests
190 -> 43 -> 24 -> 16

ASCII Visualization:
Track:  0    16  24    43  50      82         140       170      190  199
        |    |   |     |   |       |           |         |        |    |
        +----+---+-----+---+-------+-----------+---------+--------+----+
             7<--6<----5   START-->1---------->2-------->3------->4 STOP
                       ^                                          |
                       +<-----------------------------------------+
                           (reverse at 190, not 199!)

Movement Calculation:
50 -> 190 = 140
190 -> 16 = 174
           ----
Total    = 314 tracks  (Better than SCAN's 332!)
```

| Pros | Cons |
|------|------|
| Saves unnecessary travel | Still variable wait times |
| Better than SCAN | |
| Practical and efficient | |

---

### 4.6 C-LOOK (Circular LOOK)

**Analogy**: One-way smart elevator that goes to last request, then jumps to first request on other side!

```
Starting at 50, moving toward 199:

Phase 1: Go RIGHT to last request (190)
50 -> 82 -> 140 -> 170 -> 190

Phase 2: Jump to smallest request (16), continue right
16 -> 24 -> 43

ASCII Visualization:
Track:  0    16  24    43  50      82         140       170      190  199
        |    |   |     |   |       |           |         |        |    |
        +----+---+-----+---+-------+-----------+---------+--------+----+
             5-->6---->7   START-->1---------->2-------->3------->4 STOP
             ^                                                    |
             +<---------------(jump to 16, not 0!)----------------+

Movement Calculation:
50 -> 190 = 140
190 -> 16 = 174
16 -> 43  = 27
           ----
Total    = 341 tracks
```

Wait, let me recalculate C-LOOK properly:

```
Correct C-LOOK Calculation:
50 -> 82 -> 140 -> 170 -> 190 (serve going right)
Jump to 16 (lowest remaining)
16 -> 24 -> 43 (serve going right)

50 -> 190 = 140
190 -> 16 = 174 (jump)
16 -> 43 = 27
          ---
Total = 341 tracks
```

### Algorithm Comparison Summary

| Algorithm | Total Seek (our example) | Best For |
|-----------|-------------------------|----------|
| FCFS | 642 | Fairness, light load |
| SSTF | 208 | Minimum seeks, light load |
| SCAN | 332 | Heavy load, no starvation |
| C-SCAN | 391 | Very heavy load, fairness |
| LOOK | 314 | General purpose |
| C-LOOK | 341 | Uniform service, heavy load |

---

## 5. Free Space Management

When you delete a file, those blocks become free. How do we track them?

### 5.1 Bitmap (Bit Vector)

**Analogy**: A checklist where each parking spot is marked "taken" or "free"!

```
Disk has 16 blocks (0-15)
Blocks 2, 4, 8, 9, 14 are FREE

Bitmap:
Block:   0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15
         |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
Bit:     1  1  0  1  0  1  1  1  0  0  1  1  1  1  0  1
         ^     ^     ^           ^  ^              ^
       used  FREE  FREE       FREE FREE          FREE

1 = Allocated
0 = Free
```

**Finding Free Block**:
```
Scan bitmap for first 0:
11010111 00111101
      ^-- First 0 found at position 2!
```

| Pros | Cons |
|------|------|
| Simple concept | Large bitmap for big disks |
| Fast to find free blocks | Must scan entire bitmap |
| Compact representation | |

**Size Calculation**:
```
1 TB disk with 4 KB blocks = 256 million blocks
Bitmap size = 256 million bits = 32 MB
```

### 5.2 Linked List

**Analogy**: Free parking spots form a chain, each pointing to the next free one!

```
Free Space Linked List:
HEAD -> [Block 2] -> [Block 4] -> [Block 8] -> [Block 9] -> [Block 14] -> NULL

Visual:
+---+    +---+    +---+    +---+    +---+
| 2 |--->| 4 |--->| 8 |--->| 9 |--->| 14|--->NULL
+---+    +---+    +---+    +---+    +---+
```

| Pros | Cons |
|------|------|
| No wasted space for bitmap | Slow to find contiguous blocks |
| Easy allocation (take from head) | Must traverse for searching |
| Dynamic size | |

### 5.3 Grouping

**Analogy**: Store addresses of multiple free blocks in the first free block!

```
First Free Block (Block 2) contains:
+---------------------------+
|  Block 2 (Index Block)    |
+---------------------------+
| Free Block Addresses:     |
|   -> 4                    |
|   -> 8                    |
|   -> 9                    |
|   -> 14                   |
|   -> 23 (next index block)|
+---------------------------+

Block 23 contains more addresses...
```

| Pros | Cons |
|------|------|
| Faster than simple linked list | Complexity |
| Group allocations possible | |

### 5.4 Counting

**Analogy**: Instead of listing each free spot, note "starting spot + count"!

```
Instead of: 4, 5, 6, 7, 8, 9, 10, 25, 26, 27

Store: (4, 7)  meaning "7 blocks starting at 4"
       (25, 3) meaning "3 blocks starting at 25"

Free Space Table:
+-------+-------+
| Start | Count |
+-------+-------+
|   4   |   7   |
|  25   |   3   |
+-------+-------+
```

| Pros | Cons |
|------|------|
| Very compact for contiguous free space | Extra logic needed |
| Fast contiguous allocation | Less efficient if fragmented |

---

## 6. Spooling and Buffering

### Buffering

**Analogy**: A water bucket between a fast tap and a slow drain!

```
Without Buffer:                    With Buffer:
CPU ----> Slow Printer             CPU ----> [BUFFER] ----> Printer
(CPU waits for printer)            (CPU fills buffer, continues work)

Double Buffering:
While Buffer A is being emptied to printer,
Buffer B is being filled by CPU!

+----------+     +----------+
| Buffer A | <-- | CPU      |
+----------+     +----------+
     |                |
     v                |
+---------+     +----------+
| Printer |     | Buffer B | <-- being filled
+---------+     +----------+
```

**Types of Buffering**:
- **Single Buffer**: One buffer between producer/consumer
- **Double Buffer**: Two buffers alternate (one fills, one empties)
- **Circular Buffer**: Multiple buffers in a ring

### Spooling (Simultaneous Peripheral Operations On-Line)

**Analogy**: A print queue! Jobs wait in line on disk while printer is busy.

```
Multiple users want to print:

User A: Print document1.pdf ----+
User B: Print report.doc -------+----> [SPOOL on Disk] ----> Printer
User C: Print photo.jpg --------+          Queue:
                                           1. document1.pdf
                                           2. report.doc
                                           3. photo.jpg

The printer processes one at a time while users continue working!
```

### Buffering vs Spooling

| Aspect | Buffering | Spooling |
|--------|-----------|----------|
| **Location** | Main memory (RAM) | Disk storage |
| **Size** | Limited (KB to MB) | Large (GB) |
| **Purpose** | Speed matching | Job queuing |
| **Example** | Keyboard buffer | Print queue |
| **Concurrency** | One job at a time | Multiple jobs queued |

---

## 7. SSD vs HDD

### The Physical Difference

```
HDD (Hard Disk Drive):               SSD (Solid State Drive):
+------------------+                 +------------------+
|  Spinning Platter|                 |  Flash Chips     |
|    +---------+   |                 |  [##] [##] [##]  |
|   /           \  |                 |  [##] [##] [##]  |
|  |   _____     | |                 |  [##] [##] [##]  |
|  |  /     \    | |                 +------------------+
|  | |  ●   |<---+-+-- Read/Write    |  No moving parts!
|  |  \_____/    | |      Head       +------------------+
|   \           /  |
|    +---------+   |
+------------------+
   Mechanical arm moves!
```

### Key Differences

| Feature | HDD | SSD |
|---------|-----|-----|
| **Speed** | ~100 MB/s | ~500-7000 MB/s |
| **Seek Time** | 5-10 ms | ~0.1 ms |
| **Moving Parts** | Yes (fragile) | No (durable) |
| **Power** | Higher | Lower |
| **Cost/GB** | Cheaper | More expensive |
| **Lifespan** | Mechanical wear | Write cycle limits |
| **Noise** | Audible spinning | Silent |

### Why Disk Scheduling Matters Less for SSDs

```
HDD: Head must physically move
     Track 0 ---[=========]---> Track 199
                    ^
              Takes TIME!

SSD: Electronic access, no movement
     Any block accessible in ~same time
     Track 0 ⚡ Track 199 ⚡ Track 42
              (nearly instant)
```

**SSDs still benefit from**:
- Sequential access (better than random for write amplification)
- Wear leveling algorithms
- TRIM commands for free space management

---

## 8. Test Yourself

### Question 1: Directory Structures
What directory structure allows cycles and requires garbage collection?

<details>
<summary>Click to reveal answer</summary>

**Answer**: General Graph Directory

The general graph directory structure allows cycles where directories can reference each other in loops. This requires garbage collection to clean up unreachable nodes and prevent infinite loops during traversal. It's the most flexible but most complex structure.

</details>

---

### Question 2: File Allocation
A file uses indexed allocation with its index block at block 100. The index block contains: [5, 12, 8, 20, 15]. What block contains the 3rd data block of the file?

<details>
<summary>Click to reveal answer</summary>

**Answer**: Block 8

In indexed allocation, the index block contains pointers to all data blocks. The pointers are 0-indexed:
- Block 0: 5
- Block 1: 12
- Block 2: 8 (3rd block, index 2)
- Block 3: 20
- Block 4: 15

The 3rd data block is at physical block 8.

</details>

---

### Question 3: Disk Scheduling Calculation
Given requests: 98, 183, 37, 122, 14, 124, 65, 67
Head starts at: 53
Direction: Moving toward 0 first

Calculate total head movement for LOOK algorithm.

<details>
<summary>Click to reveal answer</summary>

**Answer**: 236 tracks

LOOK moving toward 0 first:
1. From 53, go left to lowest request (14): 53 -> 37 -> 14
2. Reverse at 14 (not at 0!), go right: 14 -> 65 -> 67 -> 98 -> 122 -> 124 -> 183

Calculation:
- 53 -> 14 = 39
- 14 -> 183 = 169
- Total = 39 + 169 = **208 tracks**

Wait, let me recalculate step by step:
- 53 -> 37 = 16
- 37 -> 14 = 23
- 14 -> 65 = 51
- 65 -> 67 = 2
- 67 -> 98 = 31
- 98 -> 122 = 24
- 122 -> 124 = 2
- 124 -> 183 = 59

Total = 16 + 23 + 51 + 2 + 31 + 24 + 2 + 59 = **208 tracks**

</details>

---

### Question 4: Free Space Management
A disk has 1000 blocks. Using a bitmap for free space management, how many bytes are needed for the bitmap?

<details>
<summary>Click to reveal answer</summary>

**Answer**: 125 bytes

Each block needs 1 bit in the bitmap.
- 1000 blocks = 1000 bits
- 1000 bits / 8 bits per byte = 125 bytes

</details>

---

### Question 5: Contiguous Allocation
File A starts at block 10 with length 5. File B starts at block 20 with length 8. If we delete file B, what type of fragmentation occurs?

<details>
<summary>Click to reveal answer</summary>

**Answer**: External Fragmentation

When File B (blocks 20-27) is deleted, those 8 contiguous blocks become free. This creates a "hole" in the disk. If a new file needs 10 contiguous blocks, it cannot use this space even though enough total free space might exist (external fragmentation - unusable gaps between allocated regions).

Internal fragmentation would occur if space was wasted WITHIN an allocated block.

</details>

---

### Question 6: Compare and Contrast
Why might SSTF cause starvation while SCAN does not?

<details>
<summary>Click to reveal answer</summary>

**Answer**:

**SSTF (Shortest Seek Time First)** always serves the nearest request. If new requests keep arriving near the head position, distant requests may wait indefinitely - this is starvation.

Example: Head at track 50, serving 48, 52, 49, 51, 53...
A request at track 180 keeps waiting as closer requests arrive!

**SCAN (Elevator)** moves in one direction until the end, then reverses. Every request is guaranteed to be served within two sweeps of the disk. The systematic movement prevents any request from waiting forever.

</details>

---

### Question 7: SSD Considerations
Why is FCFS sometimes preferred for SSDs over more complex algorithms like SCAN?

<details>
<summary>Click to reveal answer</summary>

**Answer**:

SSDs have no mechanical seek time - accessing any block takes nearly the same time (microseconds) regardless of "position." The primary benefit of algorithms like SCAN and SSTF is minimizing physical head movement, which doesn't exist in SSDs.

For SSDs:
- FCFS provides fairness and simplicity
- Complex algorithms add CPU overhead without significant benefit
- The focus shifts to minimizing write amplification and wear leveling
- Queue optimization for parallelism becomes more important than seek optimization

</details>

---

### Question 8: Worked Problem - Full Disk Scheduling
Request queue: 55, 58, 39, 18, 90, 160, 150, 38, 184
Initial head position: 100
Disk range: 0-199

Calculate total head movement for: FCFS, SSTF, and SCAN (starting toward 199)

<details>
<summary>Click to reveal answer</summary>

**FCFS**:
```
100 -> 55 -> 58 -> 39 -> 18 -> 90 -> 160 -> 150 -> 38 -> 184
Movements: 45 + 3 + 19 + 21 + 72 + 70 + 10 + 112 + 146 = 498 tracks
```

**SSTF** (always pick nearest):
```
From 100: nearest is 90 (distance 10)
From 90: nearest is 58 (distance 32)
From 58: nearest is 55 (distance 3)
From 55: nearest is 39 (distance 16)
From 39: nearest is 38 (distance 1)
From 38: nearest is 18 (distance 20)
From 18: nearest is 150 (distance 132)
From 150: nearest is 160 (distance 10)
From 160: nearest is 184 (distance 24)

Order: 90 -> 58 -> 55 -> 39 -> 38 -> 18 -> 150 -> 160 -> 184
Movements: 10 + 32 + 3 + 16 + 1 + 20 + 132 + 10 + 24 = 248 tracks
```

**SCAN** (toward 199 first):
```
From 100 toward 199: serve 150, 160, 184, then hit 199
From 199 toward 0: serve 90, 58, 55, 39, 38, 18

100 -> 150 -> 160 -> 184 -> 199 -> 90 -> 58 -> 55 -> 39 -> 38 -> 18

Movements:
100 -> 199 = 99
199 -> 18 = 181
Total = 280 tracks
```

**Summary**:
- FCFS: 498 tracks
- SSTF: 248 tracks
- SCAN: 280 tracks

SSTF wins for minimum seeks in this example!

</details>

---

## Quick Reference Card

```
+------------------------------------------------------------------+
|                    DISK & FILE SYSTEMS CHEAT SHEET               |
+------------------------------------------------------------------+
| DIRECTORY STRUCTURES:                                            |
| Single-Level -> Two-Level -> Tree -> Acyclic Graph -> Gen Graph  |
| (simple)        (users)     (hierarchy) (sharing)    (cycles)    |
+------------------------------------------------------------------+
| FILE ALLOCATION:                                                 |
| Contiguous: Fast access, fragmentation issues                    |
| Linked: No fragmentation, slow random access                     |
| Indexed: Direct access, overhead for small files                 |
+------------------------------------------------------------------+
| DISK SCHEDULING (best to worst seek time, typically):            |
| SSTF < LOOK < C-LOOK < SCAN < C-SCAN < FCFS                     |
+------------------------------------------------------------------+
| FREE SPACE MANAGEMENT:                                           |
| Bitmap: Simple, good for finding free blocks                     |
| Linked List: Space efficient, slow traversal                     |
| Grouping/Counting: Optimized for contiguous allocation           |
+------------------------------------------------------------------+
| SSD vs HDD:                                                      |
| SSD: Fast, no seeks, expensive, limited writes                   |
| HDD: Slower, mechanical, cheap, good for bulk storage            |
+------------------------------------------------------------------+
```

---

*Happy learning! Remember: The disk head is just a librarian trying to minimize their steps!*
