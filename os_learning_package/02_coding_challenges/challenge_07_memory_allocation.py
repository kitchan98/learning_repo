"""
=================================================================
CODING CHALLENGE 7: Memory Allocation Strategies
=================================================================

How does the OS manage memory? Not just virtual memory (paging),
but the fundamental question: when a process asks for memory,
WHERE does it go?

This challenge covers:
- Contiguous Memory Allocation (First/Best/Worst/Next Fit)
- The Buddy System (power-of-2 allocator)
- Segmentation (segments with base/limit/permissions)
- Slab Allocator (kernel object caching)

Run this file: python challenge_07_memory_allocation.py
=================================================================
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from enum import Enum
import math


# =================================================================
# PART 1: CONTIGUOUS MEMORY ALLOCATION
# =================================================================

print("="*70)
print("PART 1: CONTIGUOUS MEMORY ALLOCATION")
print("="*70)
print("""
In contiguous allocation, each process occupies a single continuous
block of memory. The OS must decide:
1. How to divide memory into partitions?
2. When a process needs memory, which hole to use?
""")


@dataclass
class MemoryBlock:
    """A block of memory (either allocated or free)."""
    start: int          # Starting address
    size: int           # Size in units (e.g., KB)
    process_id: str = None  # None means free/hole

    @property
    def end(self) -> int:
        return self.start + self.size - 1

    @property
    def is_free(self) -> bool:
        return self.process_id is None


class ContiguousMemoryManager:
    """
    Manages contiguous memory allocation with various algorithms.

    Supports:
    - First Fit: Use the first hole that's big enough
    - Best Fit: Use the smallest hole that's big enough
    - Worst Fit: Use the largest hole
    - Next Fit: Like First Fit, but start from last allocation point
    """

    def __init__(self, total_size: int):
        self.total_size = total_size
        # Start with one big free block
        self.blocks: List[MemoryBlock] = [MemoryBlock(0, total_size)]
        self.next_fit_pointer = 0  # For Next Fit algorithm
        self.allocation_history: List[str] = []

    def visualize(self, title: str = "Memory State") -> str:
        """Create ASCII visualization of memory."""
        output = []
        output.append(f"\n  {title}")
        output.append("  " + "=" * 60)

        # Create a visual bar
        bar_width = 60
        scale = bar_width / self.total_size

        visual = ['.'] * bar_width
        for block in self.blocks:
            start_pos = int(block.start * scale)
            end_pos = int((block.start + block.size) * scale)
            char = block.process_id[0] if block.process_id else '.'
            for i in range(start_pos, min(end_pos, bar_width)):
                visual[i] = char

        output.append("  |" + "".join(visual) + "|")
        output.append(f"  0{' ' * (bar_width - 6)}{self.total_size}")
        output.append("")

        # List blocks
        output.append("  Blocks:")
        for block in self.blocks:
            status = f"[{block.process_id}]" if block.process_id else "[FREE]"
            output.append(f"    {block.start:4d} - {block.end:4d}: {block.size:4d} KB {status}")

        # Calculate fragmentation
        free_blocks = [b for b in self.blocks if b.is_free]
        total_free = sum(b.size for b in free_blocks)
        largest_free = max((b.size for b in free_blocks), default=0)
        num_holes = len(free_blocks)

        if total_free > 0 and num_holes > 1:
            external_frag = ((total_free - largest_free) / total_free) * 100
            output.append(f"\n  Total free: {total_free} KB in {num_holes} holes")
            output.append(f"  Largest hole: {largest_free} KB")
            output.append(f"  External fragmentation: {external_frag:.1f}%")

        return "\n".join(output)

    def _merge_adjacent_free_blocks(self):
        """Merge adjacent free blocks (coalescing)."""
        if len(self.blocks) <= 1:
            return

        merged = [self.blocks[0]]
        for block in self.blocks[1:]:
            last = merged[-1]
            if last.is_free and block.is_free and last.end + 1 == block.start:
                # Merge them
                merged[-1] = MemoryBlock(last.start, last.size + block.size)
            else:
                merged.append(block)
        self.blocks = merged

    def _find_hole_first_fit(self, size: int) -> Optional[MemoryBlock]:
        """First Fit: Find the FIRST hole that's big enough."""
        # ============= YOUR CODE HERE =============
        for block in self.blocks:
            if block.is_free and block.size >= size:
                return block
        return None
        # ==========================================

    def _find_hole_best_fit(self, size: int) -> Optional[MemoryBlock]:
        """Best Fit: Find the SMALLEST hole that's big enough."""
        # ============= YOUR CODE HERE =============
        best = None
        for block in self.blocks:
            if block.is_free and block.size >= size:
                if best is None or block.size < best.size:
                    best = block
        return best
        # ==========================================

    def _find_hole_worst_fit(self, size: int) -> Optional[MemoryBlock]:
        """Worst Fit: Find the LARGEST hole."""
        # ============= YOUR CODE HERE =============
        worst = None
        for block in self.blocks:
            if block.is_free and block.size >= size:
                if worst is None or block.size > worst.size:
                    worst = block
        return worst
        # ==========================================

    def _find_hole_next_fit(self, size: int) -> Optional[MemoryBlock]:
        """Next Fit: Like First Fit, but start from last allocation."""
        # ============= YOUR CODE HERE =============
        n = len(self.blocks)
        # Search from pointer to end
        for i in range(self.next_fit_pointer, n):
            block = self.blocks[i]
            if block.is_free and block.size >= size:
                self.next_fit_pointer = i
                return block
        # Wrap around: search from beginning to pointer
        for i in range(0, self.next_fit_pointer):
            block = self.blocks[i]
            if block.is_free and block.size >= size:
                self.next_fit_pointer = i
                return block
        return None
        # ==========================================

    def allocate(self, process_id: str, size: int, algorithm: str = "first_fit") -> bool:
        """
        Allocate memory for a process using the specified algorithm.

        Returns True if successful, False if not enough memory.
        """
        # Find a suitable hole
        if algorithm == "first_fit":
            hole = self._find_hole_first_fit(size)
        elif algorithm == "best_fit":
            hole = self._find_hole_best_fit(size)
        elif algorithm == "worst_fit":
            hole = self._find_hole_worst_fit(size)
        elif algorithm == "next_fit":
            hole = self._find_hole_next_fit(size)
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")

        if hole is None:
            self.allocation_history.append(f"FAILED: {process_id} ({size} KB) - no suitable hole")
            return False

        # Allocate in the hole
        hole_idx = self.blocks.index(hole)

        if hole.size == size:
            # Perfect fit - just mark as allocated
            self.blocks[hole_idx] = MemoryBlock(hole.start, size, process_id)
        else:
            # Split the hole
            allocated = MemoryBlock(hole.start, size, process_id)
            remaining = MemoryBlock(hole.start + size, hole.size - size)
            self.blocks[hole_idx:hole_idx+1] = [allocated, remaining]

        self.allocation_history.append(f"ALLOCATED: {process_id} ({size} KB) at {hole.start}")
        return True

    def deallocate(self, process_id: str) -> bool:
        """Free memory used by a process."""
        for i, block in enumerate(self.blocks):
            if block.process_id == process_id:
                # Mark as free
                self.blocks[i] = MemoryBlock(block.start, block.size)
                self.allocation_history.append(f"FREED: {process_id} ({block.size} KB) at {block.start}")
                # Merge adjacent free blocks
                self._merge_adjacent_free_blocks()
                return True
        return False

    def get_metrics(self) -> Dict:
        """Calculate memory utilization metrics."""
        total_allocated = sum(b.size for b in self.blocks if not b.is_free)
        total_free = sum(b.size for b in self.blocks if b.is_free)
        free_holes = [b for b in self.blocks if b.is_free]

        metrics = {
            "total_size": self.total_size,
            "allocated": total_allocated,
            "free": total_free,
            "utilization": (total_allocated / self.total_size) * 100,
            "num_holes": len(free_holes),
            "largest_hole": max((b.size for b in free_holes), default=0),
            "avg_hole_size": total_free / len(free_holes) if free_holes else 0,
        }

        # External fragmentation: free memory that can't be used
        if total_free > 0 and len(free_holes) > 1:
            metrics["external_fragmentation"] = ((total_free - metrics["largest_hole"]) / total_free) * 100
        else:
            metrics["external_fragmentation"] = 0.0

        return metrics


def demonstrate_allocation_algorithms():
    """Compare different allocation algorithms."""

    print("\n" + "-"*70)
    print("COMPARING ALLOCATION ALGORITHMS")
    print("-"*70)

    # Test sequence
    operations = [
        ("allocate", "P1", 100),
        ("allocate", "P2", 200),
        ("allocate", "P3", 150),
        ("allocate", "P4", 100),
        ("deallocate", "P2", 0),  # Creates a hole
        ("deallocate", "P4", 0),  # Creates another hole
        ("allocate", "P5", 80),   # Where does this go?
        ("allocate", "P6", 120),  # And this?
    ]

    algorithms = ["first_fit", "best_fit", "worst_fit", "next_fit"]

    for algo in algorithms:
        print(f"\n{'='*70}")
        print(f"Algorithm: {algo.upper().replace('_', ' ')}")
        print("="*70)

        manager = ContiguousMemoryManager(1000)

        for op_type, proc_id, size in operations:
            if op_type == "allocate":
                success = manager.allocate(proc_id, size, algo)
                status = "OK" if success else "FAILED"
                print(f"  Allocate {proc_id} ({size} KB): {status}")
            else:
                manager.deallocate(proc_id)
                print(f"  Deallocate {proc_id}")

        print(manager.visualize(f"Final State ({algo})"))

        metrics = manager.get_metrics()
        print(f"\n  Metrics:")
        print(f"    Utilization: {metrics['utilization']:.1f}%")
        print(f"    Holes: {metrics['num_holes']}")
        print(f"    External fragmentation: {metrics['external_fragmentation']:.1f}%")


# =================================================================
# PART 2: FIXED vs VARIABLE PARTITIONING
# =================================================================

print("\n" + "="*70)
print("PART 2: FIXED vs VARIABLE PARTITIONING")
print("="*70)
print("""
FIXED PARTITIONING: Memory divided into fixed-size partitions at boot.
- Equal sizes: Simple but wasteful (internal fragmentation)
- Unequal sizes: Better fit but still limited

VARIABLE PARTITIONING: Partitions created dynamically.
- No internal fragmentation
- Suffers from external fragmentation
""")


class FixedPartitionManager:
    """
    Fixed partitioning: Memory is divided into fixed partitions at startup.

    Internal Fragmentation: When a process doesn't use all of its partition.
    """

    def __init__(self, partition_sizes: List[int]):
        """
        Create fixed partitions.

        Args:
            partition_sizes: Size of each partition (e.g., [100, 200, 300, 400])
        """
        self.partitions: List[Tuple[int, int, Optional[str]]] = []  # (start, size, process)
        start = 0
        for size in partition_sizes:
            self.partitions.append((start, size, None))
            start += size
        self.total_size = start

    def visualize(self) -> str:
        """Create ASCII visualization."""
        output = []
        output.append("\n  FIXED PARTITIONS:")
        output.append("  " + "="*50)

        total_internal_frag = 0
        total_used = 0

        for i, (start, size, process) in enumerate(self.partitions):
            if process:
                # Calculate internal fragmentation
                process_size = int(process.split(":")[1]) if ":" in process else 0
                internal_frag = size - process_size
                total_internal_frag += internal_frag
                total_used += process_size

                bar_len = int((process_size / size) * 20)
                bar = "#" * bar_len + "." * (20 - bar_len)
                output.append(f"  Partition {i}: [{bar}] {process} (frag: {internal_frag})")
            else:
                output.append(f"  Partition {i}: [{'.' * 20}] FREE ({size} KB)")

        if total_used > 0:
            output.append(f"\n  Internal Fragmentation: {total_internal_frag} KB")
            output.append(f"  Fragmentation %: {(total_internal_frag/(total_used+total_internal_frag))*100:.1f}%")

        return "\n".join(output)

    def allocate(self, process_id: str, size: int) -> bool:
        """Allocate process to smallest fitting partition (Best Fit for fixed)."""
        # ============= YOUR CODE HERE =============
        best_idx = -1
        best_size = float('inf')

        for i, (start, part_size, process) in enumerate(self.partitions):
            if process is None and part_size >= size:
                if part_size < best_size:
                    best_size = part_size
                    best_idx = i

        if best_idx >= 0:
            start, part_size, _ = self.partitions[best_idx]
            self.partitions[best_idx] = (start, part_size, f"{process_id}:{size}")
            return True
        return False
        # ==========================================

    def deallocate(self, process_id: str) -> bool:
        """Free partition used by process."""
        for i, (start, size, process) in enumerate(self.partitions):
            if process and process.startswith(process_id):
                self.partitions[i] = (start, size, None)
                return True
        return False


def demonstrate_partitioning():
    """Show fixed vs variable partitioning."""

    print("\n" + "-"*70)
    print("INTERNAL vs EXTERNAL FRAGMENTATION")
    print("-"*70)

    # Fixed partitions: 100, 200, 300, 400 KB
    fixed = FixedPartitionManager([100, 200, 300, 400])

    print("\nFIXED PARTITIONING (partitions: 100, 200, 300, 400 KB)")
    print("Allocating: P1(80KB), P2(170KB), P3(250KB), P4(50KB)")

    fixed.allocate("P1", 80)
    fixed.allocate("P2", 170)
    fixed.allocate("P3", 250)
    fixed.allocate("P4", 50)  # Will fail - no partition left!

    print(fixed.visualize())
    print("\n  Note: P4 can't fit even though total free > 50 KB!")
    print("  This is because P4 needs a free partition, not just free space.")

    # Variable partitioning
    print("\n" + "-"*40)
    print("\nVARIABLE PARTITIONING (same allocations)")

    var = ContiguousMemoryManager(1000)
    var.allocate("P1", 80, "first_fit")
    var.allocate("P2", 170, "first_fit")
    var.allocate("P3", 250, "first_fit")
    var.allocate("P4", 50, "first_fit")  # This WILL succeed

    print(var.visualize())
    print("\n  Variable partitioning: No internal fragmentation!")
    print("  But we can get external fragmentation after deallocations...")

    # Show external fragmentation
    print("\n  After deallocating P2:")
    var.deallocate("P2")
    print(var.visualize())


# =================================================================
# PART 3: THE BUDDY SYSTEM
# =================================================================

print("\n" + "="*70)
print("PART 3: THE BUDDY SYSTEM")
print("="*70)
print("""
The Buddy System: A clever compromise!

- Memory is always allocated in power-of-2 sizes
- When a block is split, it creates two "buddies"
- When freed, buddies can be coalesced back together
- Used in Linux kernel's page allocator!

Advantages:
- Fast allocation and deallocation
- Easy coalescing (buddy addresses differ by one bit)
- Bounded external fragmentation

Disadvantages:
- Internal fragmentation (round up to power of 2)
""")


class BuddySystem:
    """
    Buddy System memory allocator.

    Memory is always split into power-of-2 sized blocks.
    Adjacent free blocks (buddies) are merged automatically.
    """

    def __init__(self, total_size: int):
        """
        Initialize buddy system.

        Args:
            total_size: Must be a power of 2
        """
        # Ensure power of 2
        self.total_size = 2 ** math.ceil(math.log2(total_size))
        self.min_block = 16  # Minimum allocation size
        self.max_level = int(math.log2(self.total_size // self.min_block))

        # Free lists for each size level
        # Level 0 = total_size, Level max = min_block
        self.free_lists: Dict[int, List[int]] = {i: [] for i in range(self.max_level + 1)}
        self.free_lists[0] = [0]  # One big free block at address 0

        # Track allocated blocks: address -> (size, process_id)
        self.allocated: Dict[int, Tuple[int, str]] = {}

    def _size_to_level(self, size: int) -> int:
        """Convert size to buddy level."""
        size = max(size, self.min_block)
        # Round up to next power of 2
        actual_size = 2 ** math.ceil(math.log2(size))
        level = int(math.log2(self.total_size // actual_size))
        return min(level, self.max_level)

    def _level_to_size(self, level: int) -> int:
        """Convert buddy level to size."""
        return self.total_size // (2 ** level)

    def _get_buddy_address(self, address: int, level: int) -> int:
        """Calculate the buddy's address (XOR with block size)."""
        block_size = self._level_to_size(level)
        return address ^ block_size

    def visualize(self) -> str:
        """Create ASCII visualization of buddy system."""
        output = []
        output.append(f"\n  BUDDY SYSTEM (total: {self.total_size} KB)")
        output.append("  " + "="*60)

        # Create memory map
        bar_width = 64
        scale = bar_width / self.total_size
        visual = ['.'] * bar_width

        # Mark allocated blocks
        for addr, (size, proc_id) in self.allocated.items():
            start_pos = int(addr * scale)
            end_pos = int((addr + size) * scale)
            char = proc_id[0] if proc_id else '#'
            for i in range(start_pos, min(end_pos, bar_width)):
                visual[i] = char

        output.append("  |" + "".join(visual) + "|")
        output.append(f"  0{' ' * (bar_width - 6)}{self.total_size}")

        # Show free lists
        output.append("\n  Free Lists:")
        for level in range(self.max_level + 1):
            size = self._level_to_size(level)
            blocks = self.free_lists[level]
            if blocks:
                output.append(f"    Level {level} ({size:4d} KB): {blocks}")
            else:
                output.append(f"    Level {level} ({size:4d} KB): []")

        # Show allocated blocks
        output.append("\n  Allocated:")
        for addr in sorted(self.allocated.keys()):
            size, proc_id = self.allocated[addr]
            requested = proc_id.split(":")[1] if ":" in proc_id else "?"
            output.append(f"    {addr:4d}: {proc_id.split(':')[0]} (requested: {requested}, allocated: {size})")

        return "\n".join(output)

    def allocate(self, process_id: str, size: int) -> Optional[int]:
        """
        Allocate memory using buddy system.

        Returns the starting address, or None if failed.

        YOUR TASK: Implement the buddy allocation algorithm.

        Algorithm:
        1. Find the level for the requested size
        2. If no free block at that level, split a larger block
        3. Return the address of the allocated block
        """
        # ============= YOUR CODE HERE =============
        target_level = self._size_to_level(size)
        actual_size = self._level_to_size(target_level)

        # Find a free block at target level or higher (larger)
        found_level = -1
        for level in range(target_level, -1, -1):
            if self.free_lists[level]:
                found_level = level
                break

        if found_level == -1:
            return None  # No memory available

        # Get the block
        address = self.free_lists[found_level].pop(0)

        # Split down to target level
        while found_level < target_level:
            # Split: create two buddies at next level
            found_level += 1
            block_size = self._level_to_size(found_level)

            # Add the second half (buddy) to free list
            buddy_addr = address + block_size
            self.free_lists[found_level].append(buddy_addr)

        # Mark as allocated
        self.allocated[address] = (actual_size, f"{process_id}:{size}")
        return address
        # ==========================================

    def deallocate(self, address: int) -> bool:
        """
        Free memory and coalesce buddies.

        YOUR TASK: Implement buddy deallocation with coalescing.

        Algorithm:
        1. Find the block at the address
        2. Get its level/size
        3. Check if buddy is free
        4. If yes, coalesce and repeat at larger level
        5. If no, add to free list
        """
        # ============= YOUR CODE HERE =============
        if address not in self.allocated:
            return False

        size, _ = self.allocated[address]
        del self.allocated[address]

        level = int(math.log2(self.total_size // size))

        # Try to coalesce with buddy
        while level > 0:
            buddy_addr = self._get_buddy_address(address, level)

            if buddy_addr in self.free_lists[level]:
                # Buddy is free! Coalesce
                self.free_lists[level].remove(buddy_addr)
                # Merged block starts at lower address
                address = min(address, buddy_addr)
                level -= 1
            else:
                # Buddy not free, stop coalescing
                break

        # Add to free list at current level
        self.free_lists[level].append(address)
        self.free_lists[level].sort()  # Keep sorted for clarity
        return True
        # ==========================================


def demonstrate_buddy_system():
    """Demonstrate the buddy system allocator."""

    print("\n" + "-"*70)
    print("BUDDY SYSTEM DEMONSTRATION")
    print("-"*70)

    buddy = BuddySystem(256)
    print(buddy.visualize())

    print("\n  Allocating P1 (50 KB)...")
    buddy.allocate("P1", 50)
    print(f"  -> Rounded to 64 KB (internal fragmentation: 14 KB)")
    print(buddy.visualize())

    print("\n  Allocating P2 (30 KB)...")
    buddy.allocate("P2", 30)
    print(f"  -> Rounded to 32 KB (internal fragmentation: 2 KB)")
    print(buddy.visualize())

    print("\n  Allocating P3 (20 KB)...")
    buddy.allocate("P3", 20)
    print(f"  -> Rounded to 32 KB (internal fragmentation: 12 KB)")
    print(buddy.visualize())

    print("\n  Deallocating P2...")
    buddy.deallocate(64)
    print("  -> P2's buddy (P3) is not free, so no coalescing")
    print(buddy.visualize())

    print("\n  Deallocating P3...")
    buddy.deallocate(96)
    print("  -> Buddies coalesce! 32+32 = 64 KB free block")
    print(buddy.visualize())

    print("\n  Deallocating P1...")
    buddy.deallocate(0)
    print("  -> Cascading coalesce: 64+64 = 128, 128+128 = 256 KB")
    print(buddy.visualize())


# =================================================================
# PART 4: SEGMENTATION
# =================================================================

print("\n" + "="*70)
print("PART 4: SEGMENTATION")
print("="*70)
print("""
SEGMENTATION: Memory divided into logical segments.

Each process sees its memory as segments:
- Code segment (text): executable instructions
- Data segment: global variables
- Stack segment: function calls, local variables
- Heap segment: dynamic allocation

Each segment has:
- Base address: where it starts in physical memory
- Limit: maximum size (for protection)
- Permissions: read/write/execute

Logical address: (segment number, offset)
Physical address: segment_base + offset (if offset < limit)
""")


class Permission(Enum):
    """Segment permissions."""
    READ = "r"
    WRITE = "w"
    EXECUTE = "x"


@dataclass
class Segment:
    """A memory segment with base, limit, and permissions."""
    name: str
    base: int           # Physical base address
    limit: int          # Size limit
    permissions: set = field(default_factory=set)  # Set of Permission

    def can_read(self) -> bool:
        return Permission.READ in self.permissions

    def can_write(self) -> bool:
        return Permission.WRITE in self.permissions

    def can_execute(self) -> bool:
        return Permission.EXECUTE in self.permissions


class SegmentationUnit:
    """
    Segmentation Memory Management Unit (MMU).

    Translates logical addresses (segment:offset) to physical addresses.
    Enforces protection based on segment permissions.
    """

    def __init__(self):
        self.segment_table: Dict[int, Segment] = {}

    def add_segment(self, seg_num: int, segment: Segment):
        """Add a segment to the table."""
        self.segment_table[seg_num] = segment

    def visualize(self) -> str:
        """Visualize the segment table."""
        output = []
        output.append("\n  SEGMENT TABLE:")
        output.append("  " + "="*60)
        output.append(f"  {'Seg#':<5} {'Name':<10} {'Base':<8} {'Limit':<8} {'Permissions':<12}")
        output.append("  " + "-"*60)

        for seg_num in sorted(self.segment_table.keys()):
            seg = self.segment_table[seg_num]
            perms = "".join(p.value for p in seg.permissions) or "---"
            output.append(f"  {seg_num:<5} {seg.name:<10} {seg.base:<8} {seg.limit:<8} {perms:<12}")

        return "\n".join(output)

    def translate(self, segment: int, offset: int,
                  operation: str = "read") -> Tuple[bool, int, str]:
        """
        Translate logical address to physical address.

        Args:
            segment: Segment number
            offset: Offset within segment
            operation: "read", "write", or "execute"

        Returns:
            (success, physical_address, error_message)

        YOUR TASK: Implement segmentation address translation.

        Steps:
        1. Check if segment exists
        2. Check if offset < limit (bounds check)
        3. Check permissions
        4. Calculate physical address = base + offset
        """
        # ============= YOUR CODE HERE =============
        # Check segment exists
        if segment not in self.segment_table:
            return (False, -1, f"SEGFAULT: Segment {segment} does not exist")

        seg = self.segment_table[segment]

        # Bounds check
        if offset >= seg.limit:
            return (False, -1, f"SEGFAULT: Offset {offset} >= limit {seg.limit}")

        # Permission check
        if operation == "read" and not seg.can_read():
            return (False, -1, f"PROTECTION FAULT: Segment {segment} ({seg.name}) is not readable")
        if operation == "write" and not seg.can_write():
            return (False, -1, f"PROTECTION FAULT: Segment {segment} ({seg.name}) is not writable")
        if operation == "execute" and not seg.can_execute():
            return (False, -1, f"PROTECTION FAULT: Segment {segment} ({seg.name}) is not executable")

        # Calculate physical address
        physical = seg.base + offset
        return (True, physical, f"OK: Segment {segment}:{offset} -> Physical {physical}")
        # ==========================================


def demonstrate_segmentation():
    """Demonstrate segmentation with address translation."""

    print("\n" + "-"*70)
    print("SEGMENTATION DEMONSTRATION")
    print("-"*70)

    mmu = SegmentationUnit()

    # Set up typical process segments
    mmu.add_segment(0, Segment("code", base=0, limit=4000,
                               permissions={Permission.READ, Permission.EXECUTE}))
    mmu.add_segment(1, Segment("data", base=4000, limit=2000,
                               permissions={Permission.READ, Permission.WRITE}))
    mmu.add_segment(2, Segment("stack", base=10000, limit=3000,
                               permissions={Permission.READ, Permission.WRITE}))
    mmu.add_segment(3, Segment("heap", base=6000, limit=4000,
                               permissions={Permission.READ, Permission.WRITE}))

    print(mmu.visualize())

    # Test various address translations
    print("\n  ADDRESS TRANSLATION EXAMPLES:")
    print("  " + "-"*50)

    test_cases = [
        (0, 1000, "read"),    # Valid code read
        (0, 1000, "execute"), # Valid code execute
        (0, 1000, "write"),   # Invalid: code is not writable
        (1, 500, "write"),    # Valid data write
        (2, 2000, "read"),    # Valid stack read
        (2, 5000, "read"),    # Invalid: offset > limit
        (5, 100, "read"),     # Invalid: segment doesn't exist
    ]

    for seg, offset, op in test_cases:
        success, phys, msg = mmu.translate(seg, offset, op)
        status = "OK" if success else "FAIL"
        print(f"  [{status}] {op.upper():7} segment {seg}:{offset} -> {msg}")

    print("\n  COMPARISON: SEGMENTATION vs PAGING")
    print("  " + "-"*50)
    print("""
  SEGMENTATION:
  - Variable-size units (based on program structure)
  - Visible to programmer (code, data, stack segments)
  - Can share code segments between processes
  - External fragmentation possible

  PAGING:
  - Fixed-size units (pages, typically 4KB)
  - Invisible to programmer
  - Simpler memory management
  - Only internal fragmentation

  Modern systems (x86-64): Use both!
  - Segmentation for protection
  - Paging for memory management
  """)


# =================================================================
# PART 5: SLAB ALLOCATOR (BONUS)
# =================================================================

print("\n" + "="*70)
print("PART 5: SLAB ALLOCATOR (BONUS)")
print("="*70)
print("""
SLAB ALLOCATOR: Kernel object caching

Problem: Kernel frequently allocates/frees same-size objects
(task_struct, inode, dentry, etc.). malloc/free overhead is too high!

Solution: Pre-allocate "slabs" of objects.

Structure:
- CACHE: Manages objects of one type (e.g., task_struct cache)
- SLAB: A chunk of memory holding multiple objects
- OBJECT: Individual kernel object

Benefits:
- No fragmentation (objects are same size)
- Fast allocation (grab from free list)
- Object reuse (constructor only runs once)
- Cache coloring (reduce cache conflicts)
""")


@dataclass
class SlabObject:
    """An object in a slab."""
    index: int
    in_use: bool = False
    data: any = None


class Slab:
    """A slab holds multiple objects of the same size."""

    def __init__(self, slab_id: int, object_size: int, objects_per_slab: int):
        self.slab_id = slab_id
        self.object_size = object_size
        self.objects = [SlabObject(i) for i in range(objects_per_slab)]
        self.free_list = list(range(objects_per_slab))  # Indices of free objects

    @property
    def num_free(self) -> int:
        return len(self.free_list)

    @property
    def num_used(self) -> int:
        return len(self.objects) - len(self.free_list)

    @property
    def is_full(self) -> bool:
        return len(self.free_list) == 0

    @property
    def is_empty(self) -> bool:
        return len(self.free_list) == len(self.objects)

    def allocate(self) -> Optional[int]:
        """Allocate an object, return its index."""
        if not self.free_list:
            return None
        idx = self.free_list.pop(0)
        self.objects[idx].in_use = True
        return idx

    def deallocate(self, idx: int):
        """Free an object by index."""
        if self.objects[idx].in_use:
            self.objects[idx].in_use = False
            self.objects[idx].data = None
            self.free_list.append(idx)


class SlabCache:
    """
    A cache for objects of a specific type/size.

    Manages multiple slabs and provides fast allocation.
    """

    def __init__(self, name: str, object_size: int, objects_per_slab: int = 8):
        self.name = name
        self.object_size = object_size
        self.objects_per_slab = objects_per_slab

        # Slab lists (Linux terminology)
        self.slabs_partial: List[Slab] = []  # Some objects used
        self.slabs_full: List[Slab] = []     # All objects used
        self.slabs_free: List[Slab] = []     # No objects used

        self.slab_counter = 0
        self.stats = {"allocations": 0, "deallocations": 0, "cache_hits": 0}

    def visualize(self) -> str:
        """Visualize the cache state."""
        output = []
        output.append(f"\n  SLAB CACHE: {self.name}")
        output.append(f"  Object size: {self.object_size} bytes, {self.objects_per_slab} objects/slab")
        output.append("  " + "="*50)

        def show_slab_list(name: str, slabs: List[Slab]):
            output.append(f"\n  {name}: {len(slabs)} slabs")
            for slab in slabs[:3]:  # Show max 3
                used = ["#" if obj.in_use else "." for obj in slab.objects]
                output.append(f"    Slab {slab.slab_id}: [{''.join(used)}] ({slab.num_used}/{len(slab.objects)} used)")
            if len(slabs) > 3:
                output.append(f"    ... and {len(slabs) - 3} more")

        show_slab_list("PARTIAL SLABS", self.slabs_partial)
        show_slab_list("FULL SLABS", self.slabs_full)
        show_slab_list("FREE SLABS", self.slabs_free)

        total_objects = sum(len(s.objects) for s in
                          self.slabs_partial + self.slabs_full + self.slabs_free)
        used_objects = sum(s.num_used for s in
                         self.slabs_partial + self.slabs_full + self.slabs_free)

        output.append(f"\n  Total objects: {total_objects}, Used: {used_objects}")
        output.append(f"  Stats: {self.stats}")

        return "\n".join(output)

    def _create_slab(self) -> Slab:
        """Create a new slab."""
        slab = Slab(self.slab_counter, self.object_size, self.objects_per_slab)
        self.slab_counter += 1
        return slab

    def allocate(self) -> Tuple[int, int]:
        """
        Allocate an object from the cache.

        Returns: (slab_id, object_index)

        YOUR TASK: Implement slab allocation.

        Strategy:
        1. Try partial slabs first (some free objects)
        2. If none, try free slabs
        3. If none, create new slab
        4. Move slabs between lists as they fill/empty
        """
        # ============= YOUR CODE HERE =============
        self.stats["allocations"] += 1

        # Try partial slabs first
        if self.slabs_partial:
            slab = self.slabs_partial[0]
            idx = slab.allocate()
            self.stats["cache_hits"] += 1

            # Move to full if necessary
            if slab.is_full:
                self.slabs_partial.remove(slab)
                self.slabs_full.append(slab)

            return (slab.slab_id, idx)

        # Try free slabs
        if self.slabs_free:
            slab = self.slabs_free.pop(0)
            idx = slab.allocate()
            self.slabs_partial.append(slab)
            return (slab.slab_id, idx)

        # Create new slab
        slab = self._create_slab()
        idx = slab.allocate()
        self.slabs_partial.append(slab)
        return (slab.slab_id, idx)
        # ==========================================

    def deallocate(self, slab_id: int, obj_idx: int):
        """
        Free an object back to the cache.

        YOUR TASK: Implement slab deallocation.

        Strategy:
        1. Find the slab
        2. Free the object
        3. Move slab between lists as appropriate
        """
        # ============= YOUR CODE HERE =============
        self.stats["deallocations"] += 1

        # Find the slab
        slab = None
        for s in self.slabs_full + self.slabs_partial:
            if s.slab_id == slab_id:
                slab = s
                break

        if not slab:
            return  # Slab not found

        was_full = slab.is_full
        slab.deallocate(obj_idx)

        # Move between lists
        if was_full:
            self.slabs_full.remove(slab)
            self.slabs_partial.append(slab)
        elif slab.is_empty:
            self.slabs_partial.remove(slab)
            self.slabs_free.append(slab)
        # ==========================================


def demonstrate_slab_allocator():
    """Demonstrate the slab allocator."""

    print("\n" + "-"*70)
    print("SLAB ALLOCATOR DEMONSTRATION")
    print("-"*70)

    # Create cache for "task_struct" objects (simplified)
    task_cache = SlabCache("task_struct", object_size=2048, objects_per_slab=4)

    print("\n  Initial state:")
    print(task_cache.visualize())

    # Allocate some objects
    print("\n  Allocating 5 task_struct objects...")
    allocations = []
    for i in range(5):
        slab_id, obj_idx = task_cache.allocate()
        allocations.append((slab_id, obj_idx))
        print(f"    Allocated: slab {slab_id}, object {obj_idx}")

    print(task_cache.visualize())

    # Free some objects
    print("\n  Freeing 2 objects...")
    task_cache.deallocate(*allocations[1])
    task_cache.deallocate(*allocations[3])

    print(task_cache.visualize())

    # Allocate again - should reuse
    print("\n  Allocating 2 more (should reuse freed objects)...")
    for i in range(2):
        slab_id, obj_idx = task_cache.allocate()
        print(f"    Allocated: slab {slab_id}, object {obj_idx}")

    print(task_cache.visualize())

    print("\n  WHY SLAB ALLOCATION IS EFFICIENT:")
    print("  " + "-"*40)
    print("""
  1. NO FRAGMENTATION: Objects are same size, fit perfectly
  2. FAST ALLOC: Just pop from free list, O(1)
  3. CACHE REUSE: Recently freed objects likely in CPU cache
  4. CONSTRUCTOR CACHE: Object initialization runs once, not every alloc
  5. MEMORY COLORING: Distribute objects to avoid cache conflicts
  """)


# =================================================================
# INTERACTIVE COMPARISON
# =================================================================

def interactive_comparison():
    """Compare fragmentation across different allocators."""

    print("\n" + "="*70)
    print("FRAGMENTATION COMPARISON")
    print("="*70)

    # Simulate random allocations/deallocations
    import random
    random.seed(42)

    # Test sequence: allocate various sizes, deallocate some
    ops = []
    for i in range(20):
        size = random.choice([32, 64, 100, 128, 200, 256, 300, 512])
        ops.append(("allocate", f"P{i}", size))

    # Deallocate every other
    for i in range(0, 20, 2):
        ops.append(("deallocate", f"P{i}", 0))

    # Allocate a few more
    for i in range(20, 25):
        size = random.choice([50, 100, 150])
        ops.append(("allocate", f"P{i}", size))

    print("\n  Operation sequence:")
    print(f"  - 20 random allocations (32-512 KB)")
    print(f"  - Deallocate every other process")
    print(f"  - 5 more allocations")

    # Compare algorithms
    print("\n  RESULTS:")
    print("  " + "-"*50)

    for algo in ["first_fit", "best_fit", "worst_fit", "next_fit"]:
        manager = ContiguousMemoryManager(8192)

        for op_type, proc_id, size in ops:
            if op_type == "allocate":
                manager.allocate(proc_id, size, algo)
            else:
                manager.deallocate(proc_id)

        metrics = manager.get_metrics()
        print(f"\n  {algo.upper().replace('_', ' ')}:")
        print(f"    Utilization: {metrics['utilization']:.1f}%")
        print(f"    Holes: {metrics['num_holes']}")
        print(f"    Largest hole: {metrics['largest_hole']} KB")
        print(f"    External fragmentation: {metrics['external_fragmentation']:.1f}%")

    # Buddy system comparison
    print("\n  BUDDY SYSTEM:")
    buddy = BuddySystem(8192)
    addresses = {}

    for op_type, proc_id, size in ops:
        if op_type == "allocate":
            addr = buddy.allocate(proc_id, size)
            if addr is not None:
                addresses[proc_id] = addr
        else:
            if proc_id in addresses:
                buddy.deallocate(addresses[proc_id])

    # Calculate buddy metrics
    total_allocated = sum(size for size, _ in buddy.allocated.values())
    total_requested = sum(int(info.split(":")[1]) for _, info in buddy.allocated.values())
    internal_frag = total_allocated - total_requested

    print(f"    Allocated: {total_allocated} KB (requested: {total_requested} KB)")
    print(f"    Internal fragmentation: {internal_frag} KB ({(internal_frag/total_allocated*100) if total_allocated else 0:.1f}%)")


# =================================================================
# MINI EXERCISES
# =================================================================

EXERCISES = """
=================================================================
EXERCISES - Deepen your understanding!
=================================================================

1. COMPACTION
   Implement memory compaction for ContiguousMemoryManager.
   Move all processes to one end of memory, creating one large free block.
   What are the costs of compaction?

2. BUDDY SYSTEM VARIATIONS
   a) Implement "weighted buddies" where splits aren't always 50/50
   b) Add support for minimum block sizes other than powers of 2

3. SEGMENTATION + PAGING
   Implement a simple segmented paging system:
   - Segment table points to page tables (not base addresses)
   - Two-level translation: segment -> page table -> physical

4. SLAB COLORING
   Implement cache coloring in the slab allocator:
   - Offset objects within a slab to reduce cache conflicts
   - Track coloring offsets per slab

5. MEMORY PRESSURE
   Add memory pressure handling:
   - When memory is low, free slabs can be reclaimed
   - Implement a "reaper" that returns free slabs to the system

6. ALLOCATION BENCHMARKS
   Create a benchmark that:
   - Simulates real allocation patterns (many small, few large)
   - Measures fragmentation over time
   - Compares algorithms under different workloads

7. FIRST FIT vs NEXT FIT ANALYSIS
   When does Next Fit outperform First Fit?
   Create scenarios where each wins.

8. REAL WORLD: /proc/buddyinfo
   On Linux, run: cat /proc/buddyinfo
   This shows the kernel's buddy system free lists!
   Write code to parse and visualize this output.
"""


# =================================================================
# RUN ALL DEMONSTRATIONS
# =================================================================

if __name__ == "__main__":
    print("\n" + "#"*70)
    print("#  MEMORY ALLOCATION STRATEGIES")
    print("#"*70)

    # Part 1: Contiguous allocation
    demonstrate_allocation_algorithms()

    # Part 2: Fixed vs Variable partitioning
    demonstrate_partitioning()

    # Part 3: Buddy System
    demonstrate_buddy_system()

    # Part 4: Segmentation
    demonstrate_segmentation()

    # Part 5: Slab Allocator
    demonstrate_slab_allocator()

    # Comparison
    interactive_comparison()

    # Exercises
    print(EXERCISES)

    print("\n" + "="*70)
    print("SUMMARY: MEMORY ALLOCATION STRATEGIES")
    print("="*70)
    print("""
  CONTIGUOUS ALLOCATION:
  - Simple: First Fit, Best Fit, Worst Fit, Next Fit
  - External fragmentation is the main problem
  - Best Fit often creates many small holes
  - First Fit is usually good enough in practice

  FIXED PARTITIONING:
  - Easy to implement, predictable
  - Internal fragmentation (process < partition)
  - Limited flexibility

  VARIABLE PARTITIONING:
  - No internal fragmentation
  - External fragmentation (holes between processes)
  - Compaction can help but is expensive

  BUDDY SYSTEM:
  - Fast allocation/deallocation
  - Easy coalescing (buddies merge)
  - Internal fragmentation (round to power of 2)
  - Used in Linux kernel page allocator

  SEGMENTATION:
  - Logical division (code, data, stack)
  - Protection via base/limit/permissions
  - External fragmentation possible

  SLAB ALLOCATOR:
  - Object caching for kernel
  - Zero fragmentation for same-size objects
  - Very fast (O(1) allocation)
  - Used in Linux for kernel objects

Run: python challenge_07_memory_allocation.py
""")
