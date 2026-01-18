# Deep Dive: File Systems - The Art of Organized Chaos

*How your OS keeps a trillion bytes from becoming a trillion-piece puzzle*

---

## The Big Picture

A file system transforms a raw disk (just a giant array of blocks) into the organized hierarchy you know and love. It answers three deceptively hard questions:

1. **Where does each file's data live on disk?** (Allocation)
2. **How do we find files by name?** (Directories)
3. **Which blocks are available?** (Free Space)

```
What you see:                          What actually exists:

/home/alice/                           Disk (linear array of blocks):
    |-- documents/                     ┌───┬───┬───┬───┬───┬───┬───┬───┬───┬───┐
    |   |-- thesis.pdf                 │ 0 │ 1 │ 2 │ 3 │ 4 │ 5 │ 6 │ 7 │ 8 │...│
    |   `-- notes.txt                  └───┴───┴───┴───┴───┴───┴───┴───┴───┴───┘
    |-- photos/                            │   │       │   │
    |   |-- vacation.jpg                   │   │       │   └── thesis.pdf (part 2)
    |   `-- family.png                     │   │       └────── vacation.jpg
    `-- .bashrc                            │   └────────────── notes.txt
                                           └──────────────────── thesis.pdf (part 1)

The file system creates this illusion!
```

---

## Chapter 1: File Allocation Methods

How does the file system decide where to put a file's blocks on disk?

### 1.1 Contiguous Allocation

**The idea:** Store each file in a contiguous sequence of blocks.

```
Directory Entry:
┌──────────────┬─────────────┬────────┐
│ File Name    │ Start Block │ Length │
├──────────────┼─────────────┼────────┤
│ thesis.pdf   │     5       │   4    │
│ notes.txt    │     10      │   2    │
│ photo.jpg    │     14      │   3    │
└──────────────┴─────────────┴────────┘

Disk Layout:
Block:  0   1   2   3   4   5   6   7   8   9   10  11  12  13  14  15  16
      ┌───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┐
      │   │   │   │   │   │ T │ T │ T │ T │   │ N │ N │   │   │ P │ P │ P │
      │   │   │   │   │   │ h │ h │ h │ h │   │ o │ o │   │   │ h │ h │ h │
      │   │   │   │   │   │ e │ e │ e │ e │   │ t │ t │   │   │ o │ o │ o │
      └───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┘
                        └─────thesis.pdf─────┘ └notes┘       └──photo.jpg──┘
```

**Advantages:**
- **Blazing fast sequential access** - read the whole file in one sweep
- **Fast random access** - block i of file is at (start + i)
- **Simple implementation** - just store start and length

**Disadvantages:**
- **External fragmentation** - holes develop as files are deleted

```
After deleting notes.txt and thesis.pdf:

Block:  0   1   2   3   4   5   6   7   8   9   10  11  12  13  14  15  16
      ┌───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┐
      │   │   │   │   │   │ H │ H │ H │ H │   │ H │ H │   │   │ P │ P │ P │
      │   │   │ F │ R │ E │ O │ O │ O │ O │ F │ O │ O │ F │ R │ h │ h │ h │
      │   │   │   │   │   │ L │ L │ L │ L │   │ L │ L │   │   │ o │ o │ o │
      └───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┘
                        └────4 block hole────┘ └2 hole┘

Problem: Can't fit a new 5-block file even though we have 6 free blocks!
```

- **File growth is hard** - what if the next block is occupied?
- **Need to know file size at creation**

**Real-world use:** CD-ROMs, DVDs (write-once, so fragmentation doesn't matter)

---

### 1.2 Linked Allocation

**The idea:** Each block contains a pointer to the next block. File becomes a linked list.

```
Directory Entry:
┌──────────────┬─────────────┬───────────┐
│ File Name    │ Start Block │ End Block │
├──────────────┼─────────────┼───────────┤
│ thesis.pdf   │      5      │    17     │
└──────────────┴─────────────┴───────────┘

Disk Layout (each block has data + next pointer):

Block 5:            Block 9:            Block 3:            Block 17:
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│ Data part 1 │     │ Data part 2 │     │ Data part 3 │     │ Data part 4 │
├─────────────┤     ├─────────────┤     ├─────────────┤     ├─────────────┤
│ Next: 9     │────►│ Next: 3     │────►│ Next: 17    │────►│ Next: -1    │
└─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘

Following the chain: 5 → 9 → 3 → 17 → END
```

**Advantages:**
- **No external fragmentation** - any free block can be used
- **Files can grow easily** - just add another block to the chain
- **No need to declare size upfront**

**Disadvantages:**
- **Terrible random access** - to read block N, must traverse N blocks!
- **Pointer overhead** - each block loses space for the next pointer
- **Reliability** - one bad pointer breaks the entire chain

```
Random Access Horror:

To read byte 30,000 of a file (assuming 4KB blocks):
Block number = 30,000 / 4096 = block 7 of the file

With contiguous: disk_block = start + 7    (ONE calculation)
With linked:     must follow 7 pointers    (SEVEN disk reads!)

┌─────┐    ┌─────┐    ┌─────┐    ┌─────┐    ┌─────┐    ┌─────┐    ┌─────┐    ┌─────┐
│  0  │───►│  1  │───►│  2  │───►│  3  │───►│  4  │───►│  5  │───►│  6  │───►│  7  │
└─────┘    └─────┘    └─────┘    └─────┘    └─────┘    └─────┘    └─────┘    └─────┘
read 1     read 2     read 3     read 4     read 5     read 6     read 7     FINALLY!
```

---

### 1.3 File Allocation Table (FAT)

**The idea:** Move all the pointers to a separate table in memory!

```
FAT (File Allocation Table) - kept in memory:
┌───────┬────────────────────────────────────────────────────────────────────┐
│ Block │  0    1    2    3    4    5    6    7    8    9   10   11   12     │
├───────┼────────────────────────────────────────────────────────────────────┤
│ Value │ FREE  7   EOF  FREE FREE  9   FREE  2   FREE  3  FREE FREE FREE   │
└───────┴────────────────────────────────────────────────────────────────────┘
             │              ▲    │         ▲    │    ▲
             │              │    │         │    │    │
             │              │    └─────────┘    │    │
             │              └──────────────────┘    │
             └──────────────────────────────────────┘

File starting at block 5: 5 → 9 → 3 → EOF
File starting at block 1: 1 → 7 → 2 → EOF
```

**How random access works now:**

```
To find block 7 of file starting at block 5:
1. FAT[5] = 9   (block 1 of file is at disk block 9)
2. FAT[9] = 3   (block 2 of file is at disk block 3)
3. FAT[3] = EOF
Wait, file only has 3 blocks!

For a longer file, we traverse the FAT in memory (fast!)
instead of reading disk blocks (slow!)
```

**Advantages:**
- Random access only requires memory accesses (FAT cached in RAM)
- No fragmentation
- Simple and proven (used since MS-DOS)

**Disadvantages:**
- FAT must be kept in memory - gets large for big disks
- FAT32 with 4KB clusters on 2TB disk = 500 million entries!

**Real-world use:** FAT12/FAT16/FAT32, exFAT (USB drives, SD cards)

---

### 1.4 Indexed Allocation

**The idea:** Give each file its own index block listing all its data blocks.

```
Directory Entry:
┌──────────────┬─────────────┐
│ File Name    │ Index Block │
├──────────────┼─────────────┤
│ thesis.pdf   │      5      │
└──────────────┴─────────────┘

Index Block (Block 5):           Data Blocks:
┌───────────────────────┐
│ [0] → Block 9         │───────► Block 9:  Data part 1
│ [1] → Block 3         │───────► Block 3:  Data part 2
│ [2] → Block 17        │───────► Block 17: Data part 3
│ [3] → Block 8         │───────► Block 8:  Data part 4
│ [4] → -1 (unused)     │
│ [5] → -1 (unused)     │
│ ...                   │
└───────────────────────┘
```

**Advantages:**
- **Fast random access** - to read block N, look up index[N]
- **No external fragmentation**
- **Supports sparse files** - only allocate blocks that are written

**Disadvantages:**
- **Index block overhead** - even tiny files need an index block
- **Limited file size** - index block can only hold so many pointers
- With 4KB blocks and 4-byte pointers: max file = 1024 * 4KB = 4MB

---

### 1.5 Multi-Level Indexed Allocation (Unix Inode)

**The idea:** Combine direct pointers for small files with indirect pointers for large files.

```
Inode Structure (ext4 style):
┌─────────────────────────────────────────────────────────────────────────────┐
│ Inode                                                                        │
├────────────────────────────────────┬────────────────────────────────────────┤
│ Metadata:                          │ Block Pointers:                         │
│   - File size                      │                                         │
│   - Owner (UID/GID)                │   Direct[0]  ──────────►  Data Block 0  │
│   - Permissions (rwxr-xr-x)        │   Direct[1]  ──────────►  Data Block 1  │
│   - Timestamps (atime/mtime/ctime) │   Direct[2]  ──────────►  Data Block 2  │
│   - Link count                     │   ...                                   │
│   - File type                      │   Direct[11] ──────────►  Data Block 11 │
│                                    │                                         │
│                                    │   Single Indirect ─┐                    │
│                                    │   Double Indirect ─┼─► (see below)      │
│                                    │   Triple Indirect ─┘                    │
└────────────────────────────────────┴────────────────────────────────────────┘

For small files (≤ 48KB with 4KB blocks): Direct pointers only
┌────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│  Inode                                                                  │
│  ┌──────────┐                                                          │
│  │Direct[0] │──────────► Data Block                                    │
│  │Direct[1] │──────────► Data Block                                    │
│  │  ...     │                                                          │
│  │Direct[11]│──────────► Data Block                                    │
│  └──────────┘                                                          │
│                                                                         │
│  Total: 12 * 4KB = 48KB (fast access - one lookup!)                    │
└────────────────────────────────────────────────────────────────────────┘

For medium files: Single indirect
┌────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│  Inode              Indirect Block         Data Blocks                  │
│  ┌──────────┐      ┌──────────────┐                                    │
│  │Direct[0] │─────►│              │                                    │
│  │  ...     │      │              │                                    │
│  │Direct[11]│─────►│              │                                    │
│  ├──────────┤      └──────────────┘                                    │
│  │ Single   │      ┌──────────────┐      ┌──────────────┐              │
│  │ Indirect │─────►│  Ptr to 0    │─────►│ Data Block   │              │
│  └──────────┘      │  Ptr to 1    │─────►│ Data Block   │              │
│                    │  ...         │      │ ...          │              │
│                    │  Ptr to 1023 │─────►│ Data Block   │              │
│                    └──────────────┘      └──────────────┘              │
│                                                                         │
│  Additional: 1024 * 4KB = 4MB (two lookups)                            │
└────────────────────────────────────────────────────────────────────────┘

For large files: Double indirect
┌────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│  Inode           1st Level          2nd Level         Data              │
│  ┌──────────┐   ┌──────────┐      ┌──────────┐    ┌──────────┐         │
│  │ Double   │   │ Ptr ─────┼─────►│ Ptr ─────┼───►│ Data Blk │         │
│  │ Indirect │──►│ Ptr ─────┼──┐   │ Ptr      │    │          │         │
│  └──────────┘   │ ...      │  │   │ ...      │    └──────────┘         │
│                 │ (1024)   │  │   │ (1024)   │                         │
│                 └──────────┘  │   └──────────┘                         │
│                               │   ┌──────────┐    ┌──────────┐         │
│                               └──►│ Ptr ─────┼───►│ Data Blk │         │
│                                   │ ...      │    │          │         │
│                                   └──────────┘    └──────────┘         │
│                                                                         │
│  Additional: 1024 * 1024 * 4KB = 4GB (three lookups)                   │
└────────────────────────────────────────────────────────────────────────┘

For huge files: Triple indirect
┌────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│  Three levels of indirection:                                           │
│  1024 * 1024 * 1024 * 4KB = 4TB (four lookups)                         │
│                                                                         │
└────────────────────────────────────────────────────────────────────────┘
```

**Maximum file size calculation (traditional ext2/ext3):**

```
With 4KB blocks and 4-byte pointers:
Pointers per block = 4096 / 4 = 1024

Direct:          12 * 4KB                    =     48 KB
Single indirect: 1024 * 4KB                  =      4 MB
Double indirect: 1024 * 1024 * 4KB           =      4 GB
Triple indirect: 1024 * 1024 * 1024 * 4KB    =      4 TB
                                              ─────────────
Total maximum file size:                     ≈      4 TB
```

**Advantages:**
- Small files are fast (direct pointers only)
- Scales to very large files
- Supports sparse files efficiently

**Real-world use:** ext2/ext3/ext4 (Linux), UFS (BSD)

---

### Allocation Methods Comparison

```
┌─────────────────────┬────────────┬───────────┬────────────┬───────────────┐
│ Method              │ Sequential │ Random    │ Overhead   │ Fragmentation │
│                     │ Access     │ Access    │            │               │
├─────────────────────┼────────────┼───────────┼────────────┼───────────────┤
│ Contiguous          │ Excellent  │ Excellent │ Minimal    │ External      │
├─────────────────────┼────────────┼───────────┼────────────┼───────────────┤
│ Linked              │ Good       │ Terrible  │ 1 ptr/blk  │ None          │
├─────────────────────┼────────────┼───────────┼────────────┼───────────────┤
│ FAT                 │ Good       │ Good*     │ FAT table  │ None          │
├─────────────────────┼────────────┼───────────┼────────────┼───────────────┤
│ Indexed             │ Good       │ Good      │ Index blk  │ None          │
├─────────────────────┼────────────┼───────────┼────────────┼───────────────┤
│ Multi-level (inode) │ Good       │ Good      │ Variable   │ None          │
└─────────────────────┴────────────┴───────────┴────────────┴───────────────┘
* FAT random access is good only if FAT is cached in memory
```

---

## Chapter 2: Directory Structures

How do we go from `/home/alice/thesis.pdf` to the actual file data?

### 2.1 Single-Level Directory

**The idea:** One directory for all files in the system.

```
┌────────────────────────────────────────────────────────────────────────┐
│                         ROOT DIRECTORY                                  │
├──────────────────────────────────┬─────────────────────────────────────┤
│           File Name              │           Metadata/Pointer          │
├──────────────────────────────────┼─────────────────────────────────────┤
│  thesis.pdf                      │  → Inode 42                         │
│  notes.txt                       │  → Inode 17                         │
│  alice_photo.jpg                 │  → Inode 89                         │
│  bob_photo.jpg                   │  → Inode 90                         │
│  alice_budget.xls                │  → Inode 23                         │
│  bob_budget.xls                  │  → Inode 24                         │
└──────────────────────────────────┴─────────────────────────────────────┘

All files from all users in ONE directory!
```

**Problems:**
- **Naming collisions** - Alice and Bob both want `photo.jpg`
- **No organization** - thousands of files in one list
- **No privacy** - everyone sees everyone's files

**Used by:** Early systems (CP/M), embedded systems

---

### 2.2 Two-Level Directory

**The idea:** Each user gets their own directory.

```
                    ┌─────────────────────────┐
                    │   Master File Directory  │
                    │         (MFD)            │
                    └───────────┬─────────────┘
                                │
            ┌───────────────────┼───────────────────┐
            │                   │                   │
            ▼                   ▼                   ▼
    ┌───────────────┐   ┌───────────────┐   ┌───────────────┐
    │ alice's UFD   │   │  bob's UFD    │   │ charlie's UFD │
    ├───────────────┤   ├───────────────┤   ├───────────────┤
    │ thesis.pdf    │   │ thesis.pdf    │   │ code.py       │
    │ photo.jpg     │   │ photo.jpg     │   │ data.csv      │
    │ notes.txt     │   │ report.doc    │   │ notes.txt     │
    └───────────────┘   └───────────────┘   └───────────────┘

    UFD = User File Directory

    Path: /alice/thesis.pdf (user/filename)
```

**Advantages:**
- Different users can have same filename
- Better organization
- Basic isolation

**Disadvantages:**
- Users can't share files easily
- No subdirectories within a user's space

---

### 2.3 Tree-Structured Directory

**The idea:** Hierarchical structure - directories can contain subdirectories.

```
                              / (root)
                                 │
         ┌───────────────┬───────┴───────┬───────────────┐
         │               │               │               │
        bin            home            etc             var
         │               │               │               │
    ┌────┴────┐    ┌─────┴─────┐        │         ┌─────┴─────┐
   ls       cat  alice       bob     passwd      log       tmp
                   │          │                   │
              ┌────┴────┐     │              ┌────┴────┐
           docs      pics  budget.xls    syslog   auth.log
             │         │
        thesis.pdf  cat.jpg

Absolute path: /home/alice/docs/thesis.pdf
Relative path: (from /home/alice) docs/thesis.pdf
```

**Special entries:**
- `.` (dot) - current directory
- `..` (dot-dot) - parent directory

```
Directory Entry Structure:
┌────────────────────────────────────────────────────────────────────────┐
│ /home/alice/docs/ directory                                            │
├──────────────────────────┬─────────────────────────────────────────────┤
│        Name              │           Inode Number                       │
├──────────────────────────┼─────────────────────────────────────────────┤
│  .                       │  456  (this directory)                       │
│  ..                      │  123  (parent: /home/alice)                  │
│  thesis.pdf              │  789                                         │
│  notes.txt               │  790                                         │
│  draft/                  │  800  (subdirectory)                         │
└──────────────────────────┴─────────────────────────────────────────────┘
```

**Used by:** Most modern file systems (ext4, NTFS, APFS, etc.)

---

### 2.4 Acyclic Graph Directory

**The idea:** Allow files/directories to have multiple parents (sharing without copying).

```
                              / (root)
                                 │
              ┌──────────────────┴──────────────────┐
              │                                     │
           /home                                 /shared
              │                                     │
      ┌───────┴───────┐                            │
      │               │                            │
   /alice          /bob                            │
      │               │                            │
   ┌──┴──┐        ┌───┴───┐                       │
   │     │        │       │                       │
 docs  project  work   project                    │
         │               │                        │
         └───────┬───────┘                        │
                 │                                │
                 ▼                                │
          ┌─────────────┐                         │
          │ shared_code/│◄────────────────────────┘
          │  (inode 999)│
          └─────────────┘

Both /home/alice/project AND /home/bob/project
point to the SAME directory!
```

#### Hard Links

**Hard link:** Multiple directory entries pointing to the same inode.

```
$ ln /home/alice/thesis.pdf /home/bob/alice_thesis.pdf

Before:
/home/alice/thesis.pdf ──────► Inode 789 (link count: 1)
                                   │
                                   ▼
                              Data Blocks

After:
/home/alice/thesis.pdf ──────┬──► Inode 789 (link count: 2)
                             │        │
/home/bob/alice_thesis.pdf ──┘        ▼
                                 Data Blocks

Both paths lead to the SAME data!
Deleting one just decrements link count.
File deleted only when link count = 0.
```

**Hard link limitations:**
- Cannot span file systems (inodes are per-filesystem)
- Cannot link to directories (would create cycles)
- Cannot tell which is "original" (there isn't one)

#### Symbolic Links (Soft Links)

**Symbolic link:** A special file containing a path to another file.

```
$ ln -s /home/alice/thesis.pdf /home/bob/alice_thesis.pdf

/home/alice/thesis.pdf ──────► Inode 789 ──► Data Blocks
                                  │
                               (regular file)

/home/bob/alice_thesis.pdf ──► Inode 999 ──► "/home/alice/thesis.pdf"
                                  │
                               (symlink - contains path string!)

When you access the symlink:
1. Read inode 999 (it's a symlink)
2. Read its content: "/home/alice/thesis.pdf"
3. Follow that path
4. Arrive at inode 789
```

**Symbolic link advantages:**
- Can span file systems
- Can link to directories
- Easy to see what they point to

**Symbolic link disadvantages:**
- Can become "dangling" if target is deleted
- Slightly slower (extra lookup)
- Uses an inode and block for the link itself

```
Dangling symlink:
/home/bob/link ──► Inode 999 ──► "/home/alice/thesis.pdf"
                                         │
                                         ▼
                                    FILE DELETED!

$ cat /home/bob/link
cat: /home/bob/link: No such file or directory
```

---

### 2.5 General Graph Directory

**The idea:** Allow arbitrary links, including cycles.

```
                    ┌─────────────────────────────────────────┐
                    │                                         │
                    ▼                                         │
              ┌──────────┐         ┌──────────┐              │
              │   /a     │────────►│   /a/b   │              │
              └──────────┘         └────┬─────┘              │
                                        │                    │
                                        ▼                    │
                                  ┌──────────┐               │
                                  │  /a/b/c  │───────────────┘
                                  └──────────┘

Cycle: /a/b/c contains link back to /a!

Following paths naively:
/a/b/c/b/c/b/c/b/c/... (infinite loop!)
```

**Why cycles are dangerous:**

```
Deletion problem:

If we delete /a:
- Can we free /a/b? It's reachable from /a/b/c's link to /a
- But /a/b/c is only reachable through /a/b
- Classic reference cycle problem!

Traversal problem:

$ find / -name "*.txt"
# Would loop forever without cycle detection!
```

**Solutions:**

1. **Prohibit cycles** (most systems) - don't allow hard links to directories
2. **Garbage collection** - periodically scan for unreachable inodes
3. **Limit traversal depth** - give up after N levels
4. **Track visited nodes** - mark-and-sweep during traversal

```
Reference Counting vs. Garbage Collection:

Reference Counting (used by hard links):
┌─────────┐          ┌─────────┐
│ Inode A │◄────────►│ Inode B │
│ count=1 │          │ count=1 │
└─────────┘          └─────────┘
    │                     │
    └──────►Both point────┘
            to each other!

Neither can be freed because count never reaches 0!

Garbage Collection (if allowed):
Mark phase: Start from root, mark reachable inodes
Sweep phase: Free unmarked inodes
```

---

## Chapter 3: File Access Methods

How do applications read and write files?

### 3.1 Sequential Access

**The idea:** Read/write file from beginning to end, in order.

```
┌─────────────────────────────────────────────────────────────────────────┐
│ File: data.log                                                          │
├───────┬───────┬───────┬───────┬───────┬───────┬───────┬───────┬────────┤
│ Rec 0 │ Rec 1 │ Rec 2 │ Rec 3 │ Rec 4 │ Rec 5 │ Rec 6 │ Rec 7 │  ...   │
└───────┴───────┴───────┴───────┴───────┴───────┴───────┴───────┴────────┘
    ▲
    │
Current Position
    │
    └── read() advances position automatically

Operations:
  read()   - read next bytes, advance position
  write()  - write at position, advance position
  reset()  - return to beginning
```

**Example (C):**

```c
FILE *f = fopen("data.log", "r");
while (fgets(line, sizeof(line), f)) {  // Reads sequentially
    process(line);
}
fclose(f);
```

**When to use:**
- Log files
- Streaming media
- Compiler reading source code
- Backup/restore operations

---

### 3.2 Direct (Random) Access

**The idea:** Jump directly to any position in the file.

```
┌─────────────────────────────────────────────────────────────────────────┐
│ File: database.db                                                       │
├───────┬───────┬───────┬───────┬───────┬───────┬───────┬───────┬────────┤
│ Rec 0 │ Rec 1 │ Rec 2 │ Rec 3 │ Rec 4 │ Rec 5 │ Rec 6 │ Rec 7 │  ...   │
└───────┴───────┴───────┴───────┴───────┴───────┴───────┴───────┴────────┘
                          ▲
                          │
                    seek(3 * record_size)
                          │
                    read() from here

Operations:
  seek(position)  - move to arbitrary position
  read(n)         - read n bytes from current position
  write(data)     - write at current position
```

**Example (C):**

```c
int fd = open("database.db", O_RDWR);

// Read record #500 directly
lseek(fd, 500 * RECORD_SIZE, SEEK_SET);
read(fd, &record, RECORD_SIZE);

// Update record #300
lseek(fd, 300 * RECORD_SIZE, SEEK_SET);
write(fd, &new_record, RECORD_SIZE);
```

**When to use:**
- Databases
- Binary file formats (images, executables)
- Memory-mapped files
- Any fixed-size record access

---

### 3.3 Indexed Access

**The idea:** Use an index to find records by key, then do random access.

```
┌─────────────────────────────────────────────────────────────────────────┐
│ Index (sorted by key):                                                  │
├──────────────────────┬─────────────────────────────────────────────────┤
│       Key            │        File Position                             │
├──────────────────────┼─────────────────────────────────────────────────┤
│  "alice"             │  byte 5000                                       │
│  "bob"               │  byte 2000                                       │
│  "charlie"           │  byte 8000                                       │
│  "diana"             │  byte 1000                                       │
└──────────────────────┴─────────────────────────────────────────────────┘

Data File:
┌────────────────────────────────────────────────────────────────────────┐
│ ...diana's data... │ ...bob's data... │ ...alice's data... │ charlie  │
│        @1000       │      @2000       │       @5000        │  @8000   │
└────────────────────────────────────────────────────────────────────────┘

Lookup "bob":
1. Binary search index → position 2000
2. Seek to position 2000
3. Read bob's record
```

**Multi-level index (B-tree style):**

```
                        ┌──────────────────┐
                        │   Root Index     │
                        │  M: ptr1, Z: ptr2│
                        └────────┬─────────┘
                                 │
              ┌──────────────────┼──────────────────┐
              │                                     │
              ▼                                     ▼
     ┌────────────────────┐              ┌────────────────────┐
     │  A-L Index Block   │              │  M-Z Index Block   │
     │ A:100, G:300, L:500│              │ M:600, T:800, Z:900│
     └────────────────────┘              └────────────────────┘
              │                                     │
              ▼                                     ▼
         Data blocks                           Data blocks
```

**When to use:**
- Large datasets with keyed access
- Database systems
- File systems with extended attributes

---

### Access Methods Comparison

```
┌───────────────────┬──────────────────┬──────────────────┬──────────────────┐
│ Method            │ Best For         │ Worst For        │ Real Example     │
├───────────────────┼──────────────────┼──────────────────┼──────────────────┤
│ Sequential        │ Processing all   │ Finding specific │ Log analysis,    │
│                   │ records in order │ records          │ video streaming  │
├───────────────────┼──────────────────┼──────────────────┼──────────────────┤
│ Direct (Random)   │ Fixed-size       │ Variable records │ Database tables, │
│                   │ record access    │ by content       │ swap files       │
├───────────────────┼──────────────────┼──────────────────┼──────────────────┤
│ Indexed           │ Keyed lookups    │ Full scans       │ Database indexes,│
│                   │ in large files   │                  │ search engines   │
└───────────────────┴──────────────────┴──────────────────┴──────────────────┘
```

---

## Chapter 4: Free Space Management

How does the file system track which blocks are available?

### 4.1 Bit Vector (Bitmap)

**The idea:** One bit per block. 1 = free, 0 = allocated (or vice versa).

```
Disk has 16 blocks:
Block:    0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15
        ┌───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┐
Status: │ U │ U │ F │ U │ U │ F │ F │ F │ U │ U │ U │ F │ U │ F │ F │ U │
        └───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┘

Bitmap: 0 0 1 0 0 1 1 1 0 0 0 1 0 1 1 0
        ─────────────────────────────────
        = 0x0E D6 (in hex, packed into bytes)

Finding free block:
- Scan bitmap for first 1 bit
- Or use CPU instruction: find-first-set (ffs)
```

**Calculating bitmap size:**

```
For a 1TB disk with 4KB blocks:
  Total blocks = 1TB / 4KB = 256 million blocks
  Bitmap size = 256M bits = 32MB

For a 16TB disk with 4KB blocks:
  Total blocks = 4 billion blocks
  Bitmap size = 4G bits = 512MB
```

**Advantages:**
- Finding contiguous free blocks is easy (search for consecutive 1s)
- Efficient if kept in memory
- Simple implementation
- CPU has fast bit-scanning instructions

**Disadvantages:**
- Must keep bitmap in memory for efficiency
- Large for very large disks

**Real-world use:** ext4, NTFS, APFS

---

### 4.2 Linked List (Free List)

**The idea:** Link all free blocks together in a chain.

```
Free List Head → Block 2 → Block 5 → Block 6 → Block 7 → Block 11 → NULL

Each free block contains pointer to next free block:

Block 2:           Block 5:           Block 6:           Block 7:
┌────────────┐     ┌────────────┐     ┌────────────┐     ┌────────────┐
│ Next: 5    │────►│ Next: 6    │────►│ Next: 7    │────►│ Next: 11   │──►...
│            │     │            │     │            │     │            │
│  (unused   │     │  (unused   │     │  (unused   │     │  (unused   │
│   space)   │     │   space)   │     │   space)   │     │   space)   │
└────────────┘     └────────────┘     └────────────┘     └────────────┘
```

**Allocating a block:**

```
1. Take block from head of list
2. Update head to next block

Before: Head → 2 → 5 → 6 → ...
After:  Head → 5 → 6 → ...
Return: Block 2
```

**Advantages:**
- No wasted space (free blocks store the list)
- Works well with linked allocation

**Disadvantages:**
- Must traverse list to find block (unless you just take from head)
- Finding contiguous blocks is hard
- Disk I/O needed to traverse

---

### 4.3 Grouping

**The idea:** Store multiple free block addresses in a single block.

```
First free block contains addresses of many free blocks:

Block 2 (first free block):
┌────────────────────────────────────────────────┐
│ Count: 100                                      │
│ Next group: Block 500                           │
├────────────────────────────────────────────────┤
│ Free blocks: 5, 6, 7, 11, 13, 14, 15, 20, ... │
│              (up to ~1000 addresses)           │
└────────────────────────────────────────────────┘
         │
         ▼
Block 500 (next group):
┌────────────────────────────────────────────────┐
│ Count: 100                                      │
│ Next group: Block 800                           │
├────────────────────────────────────────────────┤
│ Free blocks: 501, 502, 510, 511, ...          │
└────────────────────────────────────────────────┘
```

**Advantages:**
- Get many free blocks with one disk read
- Better than simple linked list

**Disadvantages:**
- More complex than bitmap
- Still not great for finding contiguous blocks

---

### 4.4 Counting

**The idea:** Since blocks often become free in contiguous groups, store (start, count) pairs.

```
Free Space Table:
┌─────────────────┬─────────────────┐
│  Start Block    │  Count          │
├─────────────────┼─────────────────┤
│       2         │     1           │  (just block 2)
│       5         │     3           │  (blocks 5, 6, 7)
│      11         │     1           │  (just block 11)
│      13         │     3           │  (blocks 13, 14, 15)
└─────────────────┴─────────────────┘

Instead of storing: 2, 5, 6, 7, 11, 13, 14, 15  (8 entries)
We store: (2,1), (5,3), (11,1), (13,3)          (4 entries)
```

**Advantages:**
- Very compact when blocks are contiguous
- Easy to find contiguous free space
- Good for extent-based allocation

**Disadvantages:**
- Table can grow large if blocks are scattered
- Less efficient than bitmap for random allocation

---

### Free Space Management Comparison

```
┌─────────────────┬──────────────┬──────────────┬──────────────┬──────────────┐
│ Method          │ Space        │ Alloc Speed  │ Find Contig  │ Complexity   │
│                 │ Overhead     │              │ Blocks       │              │
├─────────────────┼──────────────┼──────────────┼──────────────┼──────────────┤
│ Bitmap          │ 1 bit/block  │ Fast         │ Easy         │ Simple       │
├─────────────────┼──────────────┼──────────────┼──────────────┼──────────────┤
│ Linked List     │ None (uses   │ O(1) head    │ Hard         │ Simple       │
│                 │ free blocks) │ O(n) other   │              │              │
├─────────────────┼──────────────┼──────────────┼──────────────┼──────────────┤
│ Grouping        │ None         │ Fast         │ Medium       │ Medium       │
├─────────────────┼──────────────┼──────────────┼──────────────┼──────────────┤
│ Counting        │ Variable     │ Fast         │ Easy         │ Medium       │
└─────────────────┴──────────────┴──────────────┴──────────────┴──────────────┘

Modern file systems often combine approaches:
- ext4: Bitmap + extent trees (like counting)
- NTFS: Bitmap
- ZFS: Space maps (counting with log structure)
```

---

## Chapter 5: Spooling and Buffering

How do we handle the mismatch between fast CPUs and slow I/O?

### 5.1 Spooling (Simultaneous Peripheral Operations On-Line)

**The idea:** Queue I/O operations to disk, let devices process them at their own speed.

```
Without Spooling:
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│   Process A                    Printer                                  │
│   ┌───────┐      WAIT...      ┌───────┐                                │
│   │ Print ├───────────────────► Print │  Takes 5 minutes!              │
│   │ Job 1 │     BLOCKED       │ Job 1 │                                │
│   └───────┘                   └───────┘                                │
│                                                                         │
│   Process A can't do ANYTHING until printing finishes!                  │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

With Spooling:
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│   Process A         Spool (Disk)           Printer                      │
│   ┌───────┐        ┌───────────┐          ┌───────┐                    │
│   │ Print │  fast  │  Job 1    │  slow    │Print  │                    │
│   │ Job 1 ├───────►│  Job 2    ├─────────►│Job 1  │                    │
│   └───────┘        │  Job 3    │          └───────┘                    │
│       │            └───────────┘              │                         │
│       │                                       │                         │
│       └── Process continues immediately!      │                         │
│                                              Takes 5 min (background)   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

**Why printers use spooling:**

```
Traditional Problem:
┌─────────────────────────────────────────────────────────────────────────┐
│ Process A starts printing 100-page document                             │
│ Process B wants to print 1-page document                                │
│                                                                         │
│ Without spooling:                                                       │
│   - Process A owns printer for 10 minutes                               │
│   - Process B waits 10 minutes for 1 page!                              │
│   - Pages interleave if not careful (garbled output!)                   │
│                                                                         │
│ With spooling:                                                          │
│   - A's job goes to spool queue → A continues                           │
│   - B's job goes to spool queue → B continues                           │
│   - Print daemon sends complete jobs to printer                         │
│   - No interleaving, fair scheduling                                    │
└─────────────────────────────────────────────────────────────────────────┘
```

**Spooling system structure:**

```
┌──────────────────────────────────────────────────────────────────────────┐
│                                                                          │
│   User Processes        Spooling System           Device                 │
│                                                                          │
│   ┌─────────┐          ┌──────────────────┐      ┌──────────┐           │
│   │Process A│─────────►│                  │      │          │           │
│   └─────────┘          │   Spool         │      │  Printer │           │
│                        │   Directory     │      │          │           │
│   ┌─────────┐          │  ┌───────────┐  │      └────▲─────┘           │
│   │Process B│─────────►│  │ Queue:    │  │           │                  │
│   └─────────┘          │  │  job1.spl │──┼───────────┘                  │
│                        │  │  job2.spl │  │     Spooler daemon           │
│   ┌─────────┐          │  │  job3.spl │  │     sends jobs               │
│   │Process C│─────────►│  └───────────┘  │                              │
│   └─────────┘          │                  │                              │
│                        └──────────────────┘                              │
│                               │                                          │
│                          Spool files                                     │
│                          on disk                                         │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘
```

**CUPS (Common Unix Printing System) architecture:**

```bash
$ lpstat -t          # View print queue
$ lp document.pdf    # Add to spool queue
$ cancel job-id      # Remove from queue

Spool directory: /var/spool/cups/
```

---

### 5.2 Buffering

**The idea:** Use memory as temporary storage to smooth out speed differences.

#### Single Buffering

```
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│   Producer              Buffer                  Consumer                │
│   (Disk)                                       (Process)                │
│                                                                         │
│   ┌──────┐           ┌──────────┐              ┌──────┐                │
│   │ Read │──────────►│  Buffer  │─────────────►│ Use  │                │
│   │ Data │           │          │              │ Data │                │
│   └──────┘           └──────────┘              └──────┘                │
│      │                    │                       │                     │
│      │                    │                       │                     │
│      └── Disk busy ───────┴── Process busy ──────┘                      │
│           reading              processing                               │
│                                                                         │
│   Problem: One must wait for the other!                                 │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

#### Double Buffering

```
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│   Producer              Buffers                Consumer                 │
│   (Disk)                                      (Process)                 │
│                                                                         │
│   ┌──────┐           ┌──────────┐             ┌──────┐                 │
│   │ Read │──────────►│ Buffer A │────────────►│ Use  │                 │
│   │      │           └──────────┘             │      │                 │
│   │ Next │           ┌──────────┐             │      │                 │
│   │ Read │──────────►│ Buffer B │  (waiting)  │      │                 │
│   └──────┘           └──────────┘             └──────┘                 │
│                                                                         │
│   Time:                                                                 │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │ T1: Fill A      │ T2: Fill B     │ T3: Fill A     │ T4: ...    │  │
│   │     -----           Process A        Process B        -----     │  │
│   └─────────────────────────────────────────────────────────────────┘  │
│                                                                         │
│   Disk and process work in PARALLEL!                                    │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

#### Circular Buffering

```
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│   Multiple buffers in a ring:                                           │
│                                                                         │
│            ┌─────────────────────────────────────────────┐              │
│            │                                             │              │
│            ▼                                             │              │
│        ┌───────┐   ┌───────┐   ┌───────┐   ┌───────┐   │              │
│        │ Buf 0 │──►│ Buf 1 │──►│ Buf 2 │──►│ Buf 3 │───┘              │
│        │ FULL  │   │ FULL  │   │ EMPTY │   │ EMPTY │                   │
│        └───────┘   └───────┘   └───────┘   └───────┘                   │
│            ▲                       ▲                                    │
│            │                       │                                    │
│         Consumer               Producer                                 │
│         (reading)              (writing)                                │
│                                                                         │
│   Producer fills empty buffers                                          │
│   Consumer empties full buffers                                         │
│   They chase each other around the ring!                                │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

**Implementation (ring buffer):**

```c
#define BUFSIZE 8
char buffer[BUFSIZE];
int head = 0;  // Producer writes here
int tail = 0;  // Consumer reads here

void produce(char c) {
    while ((head + 1) % BUFSIZE == tail)
        ; // Wait - buffer full
    buffer[head] = c;
    head = (head + 1) % BUFSIZE;
}

char consume() {
    while (head == tail)
        ; // Wait - buffer empty
    char c = buffer[tail];
    tail = (tail + 1) % BUFSIZE;
    return c;
}
```

---

### 5.3 Buffer Cache

**The idea:** Cache recently accessed disk blocks in memory.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│   Application                                                           │
│       │                                                                 │
│       │ read(fd, buf, 4096)                                            │
│       ▼                                                                 │
│   ┌────────────────────────────────────────────────────────────────┐   │
│   │                     Buffer Cache                                │   │
│   │                                                                 │   │
│   │   ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐             │   │
│   │   │ Block 5 │ │ Block 12│ │ Block 3 │ │ Block 89│    ...      │   │
│   │   │ (clean) │ │ (dirty) │ │ (clean) │ │ (dirty) │             │   │
│   │   └─────────┘ └─────────┘ └─────────┘ └─────────┘             │   │
│   │                                                                 │   │
│   │   Cache hit?  ──YES──►  Return cached data (FAST!)              │   │
│   │        │                                                        │   │
│   │        NO                                                       │   │
│   │        │                                                        │   │
│   │        ▼                                                        │   │
│   │   Read from disk, add to cache                                  │   │
│   │                                                                 │   │
│   └────────────────────────────────────────────────────────────────┘   │
│                        │                                                │
│                        ▼                                                │
│                   ┌─────────┐                                           │
│                   │  Disk   │                                           │
│                   └─────────┘                                           │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

Write strategies:
┌────────────────────┬───────────────────────────────────────────────────┐
│ Write-through      │ Write to cache AND disk immediately              │
│                    │ + Data safe if crash                              │
│                    │ - Slow writes                                     │
├────────────────────┼───────────────────────────────────────────────────┤
│ Write-back         │ Write to cache, mark dirty, flush later          │
│                    │ + Fast writes                                     │
│                    │ - Data loss if crash before flush                 │
└────────────────────┴───────────────────────────────────────────────────┘
```

**Linux buffer cache commands:**

```bash
$ free -h
              total        used        free      shared  buff/cache   available
Mem:           16Gi       4.2Gi       8.1Gi       312Mi       3.7Gi        11Gi
                                                             ^^^^
                                                        Buffer cache!

$ sync                    # Flush dirty buffers to disk
$ echo 3 > /proc/sys/vm/drop_caches  # Clear cache (careful!)
```

---

### 5.4 Spooling vs. Buffering

```
┌─────────────────────┬────────────────────────┬────────────────────────┐
│ Aspect              │ Spooling               │ Buffering              │
├─────────────────────┼────────────────────────┼────────────────────────┤
│ Storage             │ Disk                   │ Memory (RAM)           │
├─────────────────────┼────────────────────────┼────────────────────────┤
│ Size                │ Large (GB+)            │ Small (KB-MB)          │
├─────────────────────┼────────────────────────┼────────────────────────┤
│ Purpose             │ Queue jobs for slow    │ Smooth speed           │
│                     │ devices                │ differences            │
├─────────────────────┼────────────────────────┼────────────────────────┤
│ Persistence         │ Survives reboot        │ Lost on crash          │
├─────────────────────┼────────────────────────┼────────────────────────┤
│ Example             │ Print queue            │ Disk cache             │
├─────────────────────┼────────────────────────┼────────────────────────┤
│ Multiple jobs?      │ Yes (queue)            │ Usually one stream     │
├─────────────────────┼────────────────────────┼────────────────────────┤
│ Typical devices     │ Printers, batch jobs   │ All I/O devices        │
└─────────────────────┴────────────────────────┴────────────────────────┘
```

```
Visualization:

SPOOLING:
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│  Job1  Job2  Job3                                                       │
│    │     │     │        ┌────────────────┐       ┌────────┐            │
│    └─────┴─────┴───────►│  Spool (Disk)  │──────►│ Printer│            │
│                         │  Job Queue     │       │        │            │
│                         └────────────────┘       └────────┘            │
│                                                                         │
│  Multiple COMPLETE jobs waiting for SLOW device                         │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

BUFFERING:
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│  Data Stream            ┌──────────┐           ┌─────────┐             │
│  ────────────────────► │  Buffer  │ ─────────►│ Process │             │
│                         │  (RAM)   │           │         │             │
│                         └──────────┘           └─────────┘             │
│                                                                         │
│  Smoothing CONTINUOUS data flow between DIFFERENT speeds                │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Real-World File Systems

### ext4 (Linux)

```
┌─────────────────────────────────────────────────────────────────────────┐
│ ext4 Features:                                                          │
├─────────────────────────────────────────────────────────────────────────┤
│ Allocation:     Multi-level indexed (inode) + extents                   │
│ Directories:    Tree-structured, htree for large directories            │
│ Free space:     Bitmap + extent trees                                   │
│ Max file:       16 TB (4KB blocks)                                      │
│ Max volume:     1 EB (exabyte)                                          │
│ Journaling:     Metadata + optional data                                │
└─────────────────────────────────────────────────────────────────────────┘

ext4 extent (replaces indirect blocks for contiguous files):
┌────────────────────────────────────────────────────────────────────────┐
│ Extent: (logical_block: 0, physical_block: 1000, length: 500)          │
│                                                                         │
│ Instead of: 1000, 1001, 1002, ... 1499 (500 pointers)                  │
│ Just one extent covers all 500 blocks!                                  │
└────────────────────────────────────────────────────────────────────────┘
```

### NTFS (Windows)

```
┌─────────────────────────────────────────────────────────────────────────┐
│ NTFS Features:                                                          │
├─────────────────────────────────────────────────────────────────────────┤
│ Allocation:     Extents (runs)                                          │
│ Directories:    B+ tree                                                 │
│ Free space:     Bitmap ($Bitmap file)                                   │
│ Max file:       16 EB (theoretical)                                     │
│ Special:        Everything is a file (even metadata!)                   │
│ Journaling:     $LogFile for metadata                                   │
└─────────────────────────────────────────────────────────────────────────┘

Master File Table (MFT):
┌─────────────────────────────────────────────────────────────────────────┐
│ Every file/dir has an MFT record:                                       │
│                                                                         │
│ ┌───────────────────────────────────────────────────────────────────┐  │
│ │ MFT Record for "thesis.pdf"                                       │  │
│ ├───────────────────────────────────────────────────────────────────┤  │
│ │ $STANDARD_INFORMATION (timestamps, permissions)                   │  │
│ │ $FILE_NAME ("thesis.pdf")                                         │  │
│ │ $DATA (actual content OR pointers to extents)                     │  │
│ └───────────────────────────────────────────────────────────────────┘  │
│                                                                         │
│ Small files: Data stored INSIDE MFT record (resident)!                  │
└─────────────────────────────────────────────────────────────────────────┘
```

### FAT32 (Universal)

```
┌─────────────────────────────────────────────────────────────────────────┐
│ FAT32 Features:                                                         │
├─────────────────────────────────────────────────────────────────────────┤
│ Allocation:     FAT (linked via table)                                  │
│ Directories:    Linear list of 32-byte entries                          │
│ Free space:     FAT entries marked 0x00000000                           │
│ Max file:       4 GB (32-bit size field)                                │
│ Max volume:     2 TB (with 32KB clusters)                               │
│ Journaling:     None                                                    │
└─────────────────────────────────────────────────────────────────────────┘

Why FAT32 is still used:
- Universal compatibility (Windows, Mac, Linux, cameras, TVs)
- Simple implementation
- No permissions (good for removable media)
- Low overhead for small devices
```

---

## Key Takeaways

1. **Allocation methods trade off** access speed, fragmentation, and overhead
   - Small files? Direct pointers are fast
   - Large files? Need indirect/extent structures

2. **Directory structures evolved** from flat to hierarchical
   - Hard links share inodes, symlinks are path shortcuts
   - Cycles are dangerous - most systems prevent them

3. **Access patterns matter** - choose sequential, random, or indexed based on use case

4. **Free space tracking** affects allocation speed and fragmentation
   - Bitmaps dominate modern systems for their flexibility

5. **Spooling and buffering** bridge the CPU-I/O speed gap
   - Spooling: disk-based queuing for slow devices
   - Buffering: memory-based smoothing for all I/O

---

*Next deep dive: I/O Systems - The Art of Talking to Hardware*
