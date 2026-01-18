# Deep Dive: Memory Management - The Art of Illusion

*How your 4GB RAM runs ten 8GB programs*

---

## The Big Picture

Every process thinks it has the entire address space to itself. This is a lie. A beautiful, useful lie called **virtual memory**.

```
What each process sees:                 What actually exists:

Process A:        Process B:            Physical Memory:
┌──────────┐      ┌──────────┐          ┌───────────────┐
│ 0xFFFF.. │      │ 0xFFFF.. │          │ Frame 0       │
│   Stack  │      │   Stack  │          ├───────────────┤
│    ↓     │      │    ↓     │          │ Frame 1       │
│          │      │          │          ├───────────────┤
│    ↑     │      │    ↑     │     ┌───►│ Frame 2 (A's) │
│   Heap   │      │   Heap   │     │    ├───────────────┤
│          │      │          │     │ ┌─►│ Frame 3 (B's) │
│   Data   │      │   Data   │     │ │  ├───────────────┤
│   Code   │      │   Code   │     │ │  │ Frame 4 (A's) │
│ 0x0000.. │      │ 0x0000.. │     │ │  ├───────────────┤
└──────────┘      └──────────┘     │ │  │ ...           │
     │                 │           │ │  └───────────────┘
     │                 │           │ │
     └───────┬─────────┘           │ │
             │                     │ │
       ┌─────┴─────┐               │ │
       │ MMU (CPU) │───────────────┘ │
       │ Page Table│─────────────────┘
       └───────────┘
```

---

## Chapter 1: Address Space Layout

### The Classic x86-64 Layout

```
High addresses (e.g., 0x7FFFFFFFFFFF)
┌─────────────────────────────────────┐
│            Kernel Space             │  ← User can't access
├─────────────────────────────────────┤  0x7FFFFFFFFFFF (47-bit user space)
│             Stack                   │  ← Grows DOWN
│               ↓                     │
│            (grows)                  │
├─────────────────────────────────────┤
│                                     │
│         Unused / Unmapped           │
│                                     │
├─────────────────────────────────────┤
│               ↑                     │
│            (grows)                  │
│              Heap                   │  ← Grows UP
├─────────────────────────────────────┤
│            BSS (.bss)               │  ← Uninitialized globals (zeroed)
├─────────────────────────────────────┤
│            Data (.data)             │  ← Initialized globals
├─────────────────────────────────────┤
│            Code (.text)             │  ← Program instructions
└─────────────────────────────────────┘
Low addresses (e.g., 0x400000)
```

### Why this layout?

- **Stack grows down, heap grows up** → They can grow toward each other without predetermined sizes
- **Code at fixed low address** → Position-independent code (PIE) changes this for security
- **BSS separate from data** → Zeroed pages can be shared/lazy-allocated

### Viewing your process's memory map:

```bash
cat /proc/self/maps

# Output:
00400000-00401000 r-xp 00000000  /bin/cat     # Code (executable)
00600000-00601000 r--p 00000000  /bin/cat     # Read-only data
00601000-00602000 rw-p 00001000  /bin/cat     # Read-write data
01234000-01255000 rw-p 00000000  [heap]       # Heap
7fff12345000-7fff12366000 rw-p   [stack]      # Stack
7fff12367000-7fff12368000 r-xp   [vdso]       # Virtual syscall page
```

---

## Chapter 2: Paging - The Foundation

### How Paging Works

Virtual memory is divided into **pages** (typically 4KB). Physical memory is divided into **frames** (same size). The **page table** maps pages to frames.

```
Virtual Address (64-bit, but only 48 bits used):
┌────────────────┬───────────────┬──────────────┬──────────────┬─────────────┐
│   Sign extend  │   PML4 index  │  PDPT index  │   PD index   │  PT index   │ Page offset
│    (16 bits)   │   (9 bits)    │   (9 bits)   │   (9 bits)   │  (9 bits)   │  (12 bits)
└────────────────┴───────────────┴──────────────┴──────────────┴─────────────┘
                        ↓              ↓              ↓              ↓
                  ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐
           CR3───►│  PML4   │───►│  PDPT   │───►│   PD    │───►│   PT    │───► Frame #
                  │  Table  │    │  Table  │    │  Table  │    │  Table  │    + offset
                  └─────────┘    └─────────┘    └─────────┘    └─────────┘      = Physical
                                                                                 Address
```

### Page Table Entry (PTE) Contents:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ 63 │ 62-52 │ 51-12                     │ 11-9 │ 8 │ 7 │ 6 │ 5 │ 4 │ 3 │ 2 │ 1 │ 0 │
├─────────────────────────────────────────────────────────────────────────────┤
│ NX │ Avail │     Physical Frame Number  │ Avail│ G │ PS│ D │ A │PCD│PWT│U/S│R/W│ P │
└─────────────────────────────────────────────────────────────────────────────┘
  │                      │                                │   │   │   │   │   │   │
  │                      │                                │   │   │   │   │   │   └─ Present
  │                      │                                │   │   │   │   │   └─── Read/Write
  │                      │                                │   │   │   │   └───── User/Supervisor
  │                      │                                │   │   │   └─────── Accessed
  │                      │                                │   │   └───────── Dirty
  │                      │                                │   └─────────── Page Size
  │                      └────────────────────────────────└───────────────── ...
  └─ No Execute (NX bit - prevents code execution)
```

---

## Chapter 3: The TLB - Making It Fast

Without optimization, every memory access needs **5 memory accesses** (4 page table levels + actual data). That's unacceptable.

Enter the **Translation Lookaside Buffer (TLB)**.

```
┌───────────────────────────────────────────────────────────────┐
│                     MEMORY ACCESS FLOW                        │
└───────────────────────────────────────────────────────────────┘

Virtual Address ──┬──► TLB Lookup ──┬──► HIT ──► Physical Address ──► Data
                  │                 │
                  │                 └──► MISS ──► Page Table Walk ──┬──► Found
                  │                                                 │    Update TLB
                  │                                                 │    Retry
                  │                                                 │
                  │                                                 └──► Page Fault!
                  │                                                      (not in RAM)
                  │
                  └── Check permissions (TLB stores them too)
```

### TLB Characteristics:

| Property | Typical Value |
|----------|---------------|
| Size | 64-1536 entries |
| Hit rate | 99%+ for most workloads |
| Lookup time | 1 cycle |
| Miss penalty | 10-100 cycles |

### TLB Shootdown

When page tables change (e.g., `munmap()`), TLB entries become stale. On multiprocessor:
1. One CPU updates page table
2. Sends IPI (Inter-Processor Interrupt) to other CPUs
3. Other CPUs flush their TLBs
4. Expensive! Minimize page table changes.

---

## Chapter 4: Page Faults - The Controlled Crash

A page fault isn't always bad. It's how the OS does lazy work.

### Types of Page Faults:

```
Page Fault Occurs
      │
      ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Why did it fault?                            │
└─────────────────────────────────────────────────────────────────┘
      │
      ├──► INVALID ACCESS ──► Segmentation Fault (SIGSEGV)
      │    (access to unmapped region)
      │
      ├──► PERMISSION VIOLATION ──► SIGSEGV (or SIGBUS)
      │    (write to read-only, exec non-exec)
      │
      ├──► MINOR FAULT ──► No disk I/O needed
      │    ├── First access to zero page → Allocate zero frame
      │    ├── Copy-on-write → Copy and remap
      │    └── Page in buffer cache → Just map it
      │
      └──► MAJOR FAULT ──► Need to read from disk
           └── Page was swapped out → Read from swap
           └── Demand paging → Read from executable file
```

### The Page Fault Handler:

```
1. CPU traps to kernel (saves state)
2. Kernel examines faulting address
3. Look up VMA (Virtual Memory Area) - is address valid?
4. Check permissions - is access allowed?
5. Handle the fault:
   - Allocate frame
   - Maybe read from disk (schedule I/O, block process)
   - Update page table
6. Return to user mode
7. Retry the faulting instruction
```

---

## Chapter 5: Demand Paging and Swapping

### Demand Paging

Don't load the entire program at startup. Load pages only when accessed.

```
exec("./myprogram")
      │
      ▼
┌─────────────────────────────────────────────────────────────────┐
│ 1. Create page table entries pointing to executable file        │
│    (marked not-present, but with file offset info)              │
│                                                                 │
│ 2. Return to user mode                                          │
│                                                                 │
│ 3. First instruction fetch → Page fault!                        │
│    → Load that page from disk                                   │
│    → Continue execution                                         │
│                                                                 │
│ 4. Access some data → Page fault!                               │
│    → Load that page                                             │
│    → Continue                                                   │
│                                                                 │
│ Result: Only loaded pages that were actually used!              │
└─────────────────────────────────────────────────────────────────┘
```

### Swapping (Paging to Disk)

When physical memory is low:

```
Physical Memory Full + Need more
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│ 1. Select victim page (LRU or approximation)                    │
│                                                                 │
│ 2. If dirty, write to swap space                                │
│                                                                 │
│ 3. Update page table (mark not-present, note swap location)     │
│                                                                 │
│ 4. Free the frame for new use                                   │
│                                                                 │
│ Later, when swapped page accessed:                              │
│                                                                 │
│ 5. Page fault!                                                  │
│                                                                 │
│ 6. Find free frame (maybe swap out another page)                │
│                                                                 │
│ 7. Read page from swap                                          │
│                                                                 │
│ 8. Update page table                                            │
│                                                                 │
│ 9. Continue execution                                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## Chapter 6: Memory Allocation (malloc/free)

`malloc()` doesn't make a system call for every allocation. That would be slow!

### The Memory Allocator Architecture:

```
┌─────────────────────────────────────────────────────────────────┐
│                    Your Application                             │
│                   malloc(64) / free(ptr)                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    User-Space Allocator                         │
│                   (glibc malloc, jemalloc, tcmalloc)            │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ Free Lists / Bins / Arenas                               │    │
│  │                                                          │    │
│  │  Small (<256B): Per-size free lists                      │    │
│  │  Medium: Binned by size range                            │    │
│  │  Large (>128KB): Direct mmap                             │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
            │ (only when needs more memory)
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    System Calls                                 │
│                                                                 │
│  brk/sbrk: Expand heap (contiguous)                             │
│  mmap: Map new region (anonymous or file-backed)                │
│  munmap: Unmap region                                           │
└─────────────────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Kernel                                       │
│                    Manages physical memory, page tables         │
└─────────────────────────────────────────────────────────────────┘
```

### What malloc(64) actually does:

```
1. Check thread-local cache (fast path)
   └── Found 64-byte chunk? Return it!

2. Check per-thread arena
   └── Free list for this size has a chunk? Return it!

3. Split larger chunk
   └── Have 128-byte chunk? Split it, return 64, keep 64.

4. Request from OS (slow path)
   └── sbrk() to extend heap, or mmap() for large allocation
```

---

## Chapter 7: Memory Protection

### How processes are isolated:

```
Process A                              Process B
┌──────────────────────┐               ┌──────────────────────┐
│ Virtual Address 0x1000               │ Virtual Address 0x1000
│         │            │               │         │            │
│         ▼            │               │         ▼            │
│    ┌─────────┐       │               │    ┌─────────┐       │
│    │ Page    │       │               │    │ Page    │       │
│    │ Table A │       │               │    │ Table B │       │
│    └────┬────┘       │               │    └────┬────┘       │
└─────────┼────────────┘               └─────────┼────────────┘
          │                                      │
          ▼                                      ▼
   Physical Frame 100                    Physical Frame 200
   (A's private data)                    (B's private data)

SAME VIRTUAL ADDRESS → DIFFERENT PHYSICAL MEMORY!
```

### Protection via Page Table Bits:

- **Present bit**: Is page in memory? If not, page fault.
- **Read/Write bit**: Can you write? If not, protection fault.
- **User/Supervisor bit**: Can user-mode access? If not, protection fault.
- **NX (No-Execute) bit**: Can you execute? If not, protection fault.

### Attack mitigations:

```
Attack: Buffer overflow → Overwrite return address → Jump to shellcode

Defenses:
┌─────────────────────────────────────────────────────────────────┐
│ 1. NX (Non-Executable) Stack                                    │
│    Stack pages marked non-executable. Can't run injected code.  │
├─────────────────────────────────────────────────────────────────┤
│ 2. ASLR (Address Space Layout Randomization)                    │
│    Randomize stack, heap, library locations at each run.        │
│    Attacker can't predict where to jump.                        │
├─────────────────────────────────────────────────────────────────┤
│ 3. Stack Canaries                                               │
│    Random value on stack. If changed, overflow detected.        │
├─────────────────────────────────────────────────────────────────┤
│ 4. PIE (Position Independent Executable)                        │
│    Even code segment is randomized.                             │
└─────────────────────────────────────────────────────────────────┘
```

---

## Chapter 8: Shared Memory and Memory-Mapped Files

### Memory-Mapped Files (mmap)

Map a file directly into your address space:

```c
int fd = open("data.bin", O_RDWR);
char *ptr = mmap(NULL, size, PROT_READ | PROT_WRITE,
                 MAP_SHARED, fd, 0);

// Now ptr[0], ptr[1], etc. directly access file contents!
ptr[0] = 'H';  // This writes to the file!
```

**Why it's awesome:**
- No need to read()/write() - just access memory
- Kernel handles caching (page cache)
- Multiple processes can share same mapping
- Random access is efficient (no seeking)

### Shared Memory Between Processes

```c
// Process 1: Create shared region
int fd = shm_open("/myshm", O_CREAT | O_RDWR, 0666);
ftruncate(fd, 4096);
int *shared = mmap(NULL, 4096, PROT_READ | PROT_WRITE,
                   MAP_SHARED, fd, 0);
*shared = 42;

// Process 2: Attach to same region
int fd = shm_open("/myshm", O_RDWR, 0666);
int *shared = mmap(NULL, 4096, PROT_READ | PROT_WRITE,
                   MAP_SHARED, fd, 0);
printf("%d\n", *shared);  // Prints 42!
```

Both processes have virtual addresses pointing to the SAME physical frames!

---

## Debugging Memory Issues

### Tools:

```bash
# Memory usage
free -h
cat /proc/meminfo

# Process memory
pmap -x <pid>
cat /proc/<pid>/smaps

# Memory leaks
valgrind --leak-check=full ./myprogram

# Address sanitizer (compile-time)
gcc -fsanitize=address myprogram.c

# Check for overcommit issues
cat /proc/sys/vm/overcommit_memory
```

### Common issues:

| Issue | Symptom | Debug |
|-------|---------|-------|
| Memory leak | Memory grows over time | Valgrind, ASan |
| Double free | Crash in free() | ASan, heap debugging |
| Use after free | Random corruption | ASan |
| Buffer overflow | Stack smashing detected | ASan, canaries |
| OOM killer | Process killed randomly | Check dmesg, /var/log/syslog |

---

## Key Takeaways

1. **Virtual memory is indirection** - every address goes through translation
2. **TLB makes it fast** - 99% hits avoid page table walks
3. **Page faults are features** - enable lazy loading, copy-on-write, swapping
4. **malloc() is a user-space optimization** - batches system calls
5. **Protection comes from hardware** - page table bits enforced by MMU
6. **Shared memory = same physical frames** - mapped into multiple address spaces

---

*Next deep dive: Synchronization - The Art of Making Processes Wait*
