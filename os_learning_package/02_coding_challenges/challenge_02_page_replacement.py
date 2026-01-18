"""
=================================================================
CODING CHALLENGE 2: Page Replacement Algorithms
=================================================================

Virtual memory is like having a small desk (RAM) but a huge filing
cabinet (disk). When your desk is full and you need a new file,
which one do you put back in the cabinet?

That's page replacement!

Run this file: python challenge_02_page_replacement.py
=================================================================
"""

from typing import List, Tuple, Set, Dict
from collections import deque, OrderedDict


class PageReplacementSimulator:
    """Simulates page replacement with visual output."""

    def __init__(self, num_frames: int):
        self.num_frames = num_frames

    def simulate(self, algorithm_name: str, pages: List[int],
                 replace_func) -> Tuple[int, List[str]]:
        """
        Run a simulation and return (page_faults, trace).

        replace_func(frames, new_page, history) -> page_to_evict
        """
        frames: List[int] = []
        page_faults = 0
        trace = []
        history = []  # Track access order for LRU

        for i, page in enumerate(pages):
            history.append((i, page))
            status = ""

            if page in frames:
                # HIT
                status = "HIT"
            else:
                # FAULT
                page_faults += 1
                if len(frames) < self.num_frames:
                    # Still have space
                    frames.append(page)
                    status = "FAULT (loaded)"
                else:
                    # Need to evict
                    victim = replace_func(frames.copy(), page, history.copy())
                    victim_idx = frames.index(victim)
                    frames[victim_idx] = page
                    status = f"FAULT (evicted {victim})"

            # Record state
            frame_str = str(frames) + " " * (20 - len(str(frames)))
            trace.append(f"  Page {page}: {frame_str} -> {status}")

        return page_faults, trace


# =================================================================
# CHALLENGE 2A: FIFO (First In First Out)
# =================================================================

def fifo_replace(frames: List[int], new_page: int, history: List) -> int:
    """
    FIFO: Evict the page that has been in memory the LONGEST.

    Think of it like a queue: first in, first out.

    YOUR TASK: Return the page number to evict.

    Hint: You need to track when each page was loaded. The 'history'
    parameter contains tuples of (time_step, page_accessed).
    Look for the oldest page that's still in frames.
    """
    # ============= YOUR CODE HERE =============

    # Find when each frame was loaded (first appearance in history)
    load_times = {}
    for time, page in history:
        if page in frames and page not in load_times:
            load_times[page] = time

    # Return the one with earliest load time
    return min(frames, key=lambda p: load_times.get(p, float('inf')))

    # ==========================================


# =================================================================
# CHALLENGE 2B: LRU (Least Recently Used)
# =================================================================

def lru_replace(frames: List[int], new_page: int, history: List) -> int:
    """
    LRU: Evict the page that hasn't been used for the LONGEST time.

    Different from FIFO! FIFO tracks when loaded, LRU tracks last access.

    YOUR TASK: Return the page number to evict.

    Hint: Look at the history from most recent to oldest. The frame
    that appears latest when going backwards is the LRU page.
    """
    # ============= YOUR CODE HERE =============

    # Find most recent access time for each frame
    last_used = {}
    for time, page in history:
        if page in frames:
            last_used[page] = time  # Overwrites with most recent

    # Return the one with earliest last-use time
    return min(frames, key=lambda p: last_used.get(p, -1))

    # ==========================================


# =================================================================
# CHALLENGE 2C: Optimal (OPT) - The Theoretical Best
# =================================================================

def optimal_replace(frames: List[int], new_page: int, history: List,
                    full_sequence: List[int] = None) -> int:
    """
    Optimal: Evict the page that won't be used for the LONGEST time
    in the FUTURE.

    This requires knowing the future! Not practical, but useful as
    a benchmark to compare other algorithms.

    YOUR TASK: Return the page number to evict.

    Hint: 'full_sequence' is the complete page reference string.
    'history' tells you the current position. Look ahead!
    """
    # ============= YOUR CODE HERE =============

    if full_sequence is None:
        # Fallback to FIFO if no future info
        return frames[0]

    current_pos = len(history)

    # Find next use of each frame
    next_use = {}
    for frame in frames:
        try:
            # Find next occurrence after current position
            future = full_sequence[current_pos:]
            next_use[frame] = future.index(frame)
        except ValueError:
            # Page never used again - perfect victim!
            return frame

    # Evict the one used furthest in future
    return max(frames, key=lambda p: next_use.get(p, float('inf')))

    # ==========================================


# =================================================================
# CHALLENGE 2D: Second Chance (Clock Algorithm)
# =================================================================

class SecondChanceReplacer:
    """
    Second Chance: A practical approximation of LRU.

    Each page has a "reference bit". When accessed, set bit to 1.
    When looking for victim:
    - If bit is 1, give second chance: set to 0, move on
    - If bit is 0, evict this page

    Like a clock hand sweeping around, giving each page a second chance.
    """

    def __init__(self):
        self.clock_hand = 0
        self.reference_bits: Dict[int, int] = {}

    def access(self, page: int):
        """Mark page as recently accessed."""
        self.reference_bits[page] = 1

    def replace(self, frames: List[int], new_page: int) -> int:
        """Find victim using clock algorithm."""
        # ============= YOUR CODE HERE =============

        while True:
            current_page = frames[self.clock_hand]

            if self.reference_bits.get(current_page, 0) == 0:
                # Found victim!
                victim = current_page
                # Don't remove from reference_bits yet
                self.clock_hand = (self.clock_hand + 1) % len(frames)
                return victim
            else:
                # Give second chance
                self.reference_bits[current_page] = 0
                self.clock_hand = (self.clock_hand + 1) % len(frames)

        # ==========================================


# =================================================================
# DEMONSTRATION: Belady's Anomaly
# =================================================================

def demonstrate_beladys_anomaly():
    """
    Show that FIFO can perform WORSE with MORE frames!

    This counterintuitive behavior is called Belady's Anomaly.
    LRU and Optimal don't suffer from this.
    """
    print("\n" + "="*70)
    print("BELADY'S ANOMALY DEMONSTRATION")
    print("="*70)
    print("""
Belady's Anomaly: Adding more page frames can INCREASE page faults!
This only happens with certain algorithms (like FIFO), not with
stack-based algorithms (like LRU and Optimal).
""")

    # This specific sequence demonstrates the anomaly
    pages = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]

    for num_frames in [3, 4]:
        sim = PageReplacementSimulator(num_frames)
        faults, _ = sim.simulate("FIFO", pages, fifo_replace)
        print(f"  FIFO with {num_frames} frames: {faults} page faults")

    print("\n  Notice: 4 frames has MORE faults than 3 frames! ")


# =================================================================
# RUN ALL SIMULATIONS
# =================================================================

def run_simulations():
    """Run and compare all page replacement algorithms."""

    # Test sequence - feel free to modify!
    pages = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
    num_frames = 3

    print("\n" + "="*70)
    print(" PAGE REPLACEMENT SIMULATOR ")
    print("="*70)
    print(f"\nPage Reference String: {pages}")
    print(f"Number of Frames: {num_frames}")
    print(f"Total Page Requests: {len(pages)}")

    sim = PageReplacementSimulator(num_frames)

    # FIFO
    print("\n" + "-"*70)
    print("1. FIFO (First In First Out)")
    print("-"*70)
    faults, trace = sim.simulate("FIFO", pages, fifo_replace)
    for line in trace:
        print(line)
    print(f"\n  Total Page Faults: {faults}")
    print(f"  Hit Rate: {(len(pages) - faults) / len(pages) * 100:.1f}%")

    # LRU
    print("\n" + "-"*70)
    print("2. LRU (Least Recently Used)")
    print("-"*70)
    faults, trace = sim.simulate("LRU", pages, lru_replace)
    for line in trace:
        print(line)
    print(f"\n  Total Page Faults: {faults}")
    print(f"  Hit Rate: {(len(pages) - faults) / len(pages) * 100:.1f}%")

    # Optimal
    print("\n" + "-"*70)
    print("3. Optimal (OPT) - Theoretical Best")
    print("-"*70)

    def opt_with_future(frames, new_page, history):
        return optimal_replace(frames, new_page, history, pages)

    faults, trace = sim.simulate("Optimal", pages, opt_with_future)
    for line in trace:
        print(line)
    print(f"\n  Total Page Faults: {faults}")
    print(f"  Hit Rate: {(len(pages) - faults) / len(pages) * 100:.1f}%")

    # Second Chance demonstration
    print("\n" + "-"*70)
    print("4. Second Chance (Clock Algorithm)")
    print("-"*70)
    print("  [Simplified simulation - see class for full implementation]")

    # Belady's Anomaly
    demonstrate_beladys_anomaly()


# =================================================================
# MINI EXERCISES
# =================================================================

"""
EXERCISES - Try these to deepen your understanding!

1. COMPARE ALGORITHMS
   Create 5 different page reference strings and run all algorithms.
   When does LRU beat FIFO the most? When are they similar?

2. LOCALITY OF REFERENCE
   Create two page sequences:
   a) Random pages (no locality)
   b) Sequential pages with occasional jumps (good locality)
   Compare page fault rates. What do you observe?

3. IMPLEMENT LFU (Least Frequently Used)
   Track how many times each page is accessed.
   Evict the one with lowest count.
   When does this beat LRU? When does it fail?

4. WORKING SET SIMULATION (BONUS)
   Implement working set page replacement:
   - Track pages accessed in last 'delta' time units
   - A page not in working set can be evicted
   - This models real program behavior!

5. THRASHING DETECTOR (BONUS)
   Count page faults per time window.
   If rate exceeds threshold, recommend reducing multiprogramming.
   This simulates how real OSes detect thrashing.

6. REAL WORLD: /proc/vmstat
   On Linux, run: cat /proc/vmstat | grep pgfault
   This shows actual page fault counts on your system!
"""


# =================================================================
# VISUALIZATION HELPER
# =================================================================

def visualize_frames_over_time(pages: List[int], num_frames: int):
    """Create a visual table showing frame contents over time."""

    print("\n" + "="*70)
    print("FRAME CONTENTS OVER TIME (FIFO)")
    print("="*70)

    frames = []
    frame_queue = deque()

    print("\n     |", end="")
    for p in pages:
        print(f" {p:^3}|", end="")
    print()
    print("     +" + "----+" * len(pages))

    for frame_num in range(num_frames):
        print(f"  F{frame_num} |", end="")

        current_frames = []
        current_queue = deque()

        for page in pages:
            if page in current_frames:
                pass  # Hit
            elif len(current_frames) < num_frames:
                current_frames.append(page)
                current_queue.append(page)
            else:
                victim = current_queue.popleft()
                idx = current_frames.index(victim)
                current_frames[idx] = page
                current_queue.append(page)

            # Print this frame's content at this time
            if frame_num < len(current_frames):
                print(f" {current_frames[frame_num]:^3}|", end="")
            else:
                print(f"    |", end="")

        print()

    print("     +" + "----+" * len(pages))
    print("      ", end="")
    frames = []
    queue = deque()
    for page in pages:
        if page in frames:
            print("  H  ", end="")  # Hit
        elif len(frames) < num_frames:
            frames.append(page)
            queue.append(page)
            print("  F  ", end="")  # Fault
        else:
            victim = queue.popleft()
            idx = frames.index(victim)
            frames[idx] = page
            queue.append(page)
            print("  F  ", end="")  # Fault
    print("\n      (H=Hit, F=Fault)")


if __name__ == "__main__":
    run_simulations()

    # Bonus visualization
    pages = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3]
    visualize_frames_over_time(pages, 3)

    print("\n\n" + "="*70)
    print("CHALLENGES FOR YOU:")
    print("="*70)
    print("""
1. Modify the page sequence and observe how algorithms behave
2. Implement LFU (Least Frequently Used) algorithm
3. Create a sequence that maximizes the difference between FIFO and LRU
4. Find a sequence where FIFO outperforms LRU (it's rare but possible!)
5. Try the exercises at the bottom of this file

Run: python challenge_02_page_replacement.py
""")
