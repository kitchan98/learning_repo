"""
=================================================================
CODING CHALLENGE 5: Classic Synchronization Algorithms
=================================================================

Before semaphores and mutexes were built into operating systems,
computer scientists devised clever software-based solutions to
the mutual exclusion problem.

This file implements and demonstrates:
1. Peterson's Algorithm (2-process mutual exclusion)
2. Dekker's Algorithm (first known correct solution)
3. Bakery Algorithm (N-process mutual exclusion)
4. Hardware Solutions (Test-and-Set, Compare-and-Swap)

Run this file: python challenge_05_sync_algorithms.py
=================================================================
"""

import threading
import time
import random
from typing import List, Optional
from dataclasses import dataclass, field
from collections import deque


# =================================================================
# VISUALIZATION HELPER
# =================================================================

class ExecutionVisualizer:
    """
    Tracks and visualizes concurrent execution for educational purposes.
    Creates ASCII timeline showing when each thread is in critical section.
    """

    def __init__(self, num_threads: int, max_time_slots: int = 50):
        self.num_threads = num_threads
        self.max_slots = max_time_slots
        self.timeline = {i: [] for i in range(num_threads)}  # Thread -> list of (start, end, section)
        self.lock = threading.Lock()
        self.start_time = time.time()
        self.violations = []
        self.current_in_cs = set()  # Track who's in critical section

    def enter_cs(self, thread_id: int):
        """Record entry to critical section."""
        with self.lock:
            current = time.time() - self.start_time
            # Check for violation
            if self.current_in_cs:
                self.violations.append((current, thread_id, list(self.current_in_cs)))
            self.current_in_cs.add(thread_id)
            self.timeline[thread_id].append({'start': current, 'end': None, 'type': 'CS'})

    def exit_cs(self, thread_id: int):
        """Record exit from critical section."""
        with self.lock:
            current = time.time() - self.start_time
            self.current_in_cs.discard(thread_id)
            if self.timeline[thread_id] and self.timeline[thread_id][-1]['end'] is None:
                self.timeline[thread_id][-1]['end'] = current

    def print_timeline(self, title: str = "Execution Timeline"):
        """Print ASCII visualization of execution."""
        print(f"\n{'='*70}")
        print(f"{title}")
        print(f"{'='*70}")

        # Find total duration
        max_time = 0
        for tid in self.timeline:
            for entry in self.timeline[tid]:
                if entry['end']:
                    max_time = max(max_time, entry['end'])

        if max_time == 0:
            print("  No execution data recorded.")
            return

        # Scale to fit
        scale = min(60, max(20, int(max_time * 20)))

        print(f"\n  Time: 0{' '*(scale-4)}{max_time:.2f}s")
        print(f"        |{'-'*(scale-2)}|")

        for tid in sorted(self.timeline.keys()):
            line = [' '] * scale
            for entry in self.timeline[tid]:
                start_pos = int((entry['start'] / max_time) * (scale - 1)) if max_time > 0 else 0
                end_pos = int((entry['end'] / max_time) * (scale - 1)) if entry['end'] and max_time > 0 else start_pos
                for i in range(start_pos, min(end_pos + 1, scale)):
                    line[i] = '#'
            print(f"  T{tid}:    |{''.join(line)}|")

        print(f"        |{'-'*(scale-2)}|")
        print(f"        Legend: '#' = In Critical Section")

        if self.violations:
            print(f"\n  WARNING: {len(self.violations)} MUTUAL EXCLUSION VIOLATIONS DETECTED!")
            for v in self.violations[:3]:  # Show first 3
                print(f"    - Thread {v[1]} entered while {v[2]} in CS at t={v[0]:.4f}s")
        else:
            print(f"\n  SUCCESS: No mutual exclusion violations detected!")


# =================================================================
# SECTION 1: PETERSON'S ALGORITHM
# =================================================================

print("="*70)
print("SECTION 1: PETERSON'S ALGORITHM")
print("="*70)
print("""
Peterson's Algorithm (1981) - Two-Process Mutual Exclusion

The algorithm uses two shared variables:
  - flag[2]: Each process sets its flag when it wants to enter CS
  - turn: Indicates whose turn it is to wait

The key insight: A process says "I want in" (flag) but also says
"You can go first" (turn). This combination prevents both processes
from entering simultaneously while ensuring progress.

How it satisfies the three requirements:
1. MUTUAL EXCLUSION: If both want in, only the one whose turn it
   is NOT gets to proceed (the other waits in the while loop)
2. PROGRESS: If only one wants in, it proceeds (other's flag is False)
3. BOUNDED WAITING: Turn alternates, so max wait is one entry by other
""")


class PetersonAlgorithm:
    """
    Peterson's Algorithm for 2-process mutual exclusion.

    This is a software-only solution that works without special
    hardware instructions (assuming sequential consistency).
    """

    def __init__(self):
        # flag[i] = True means process i wants to enter critical section
        self.flag = [False, False]
        # turn indicates whose turn it is to WAIT (not to enter!)
        self.turn = 0
        # For demonstration
        self.cs_count = [0, 0]
        self.visualizer = ExecutionVisualizer(2)

    def enter_critical_section(self, process_id: int):
        """
        Entry protocol for process_id (0 or 1).

        Algorithm:
        1. Set my flag to True (I want to enter)
        2. Set turn to other process (give them priority)
        3. Wait while: other wants in AND it's my turn to wait
        """
        other = 1 - process_id

        # Step 1: Announce intention to enter
        self.flag[process_id] = True

        # Step 2: Give priority to the other process
        # "I want in, but you go first if you also want in"
        self.turn = other

        # Step 3: Wait (busy-wait / spin)
        # We wait if: other wants in AND turn says we should wait
        spin_count = 0
        while self.flag[other] and self.turn == other:
            spin_count += 1
            time.sleep(0.0001)  # Small delay to prevent CPU hogging

        self.visualizer.enter_cs(process_id)

    def exit_critical_section(self, process_id: int):
        """
        Exit protocol - simply clear our flag.
        """
        self.visualizer.exit_cs(process_id)
        self.flag[process_id] = False
        self.cs_count[process_id] += 1

    def critical_section(self, process_id: int, work_time: float = 0.01):
        """Simulate work in critical section."""
        time.sleep(work_time)


def demonstrate_peterson():
    """Demonstrate Peterson's Algorithm with concurrent execution."""
    print("\n--- Demonstrating Peterson's Algorithm ---\n")

    peterson = PetersonAlgorithm()
    iterations = 10

    def process(pid: int):
        for _ in range(iterations):
            # Non-critical section (thinking)
            time.sleep(random.uniform(0.001, 0.01))

            # Enter critical section
            peterson.enter_critical_section(pid)

            # Critical section work
            peterson.critical_section(pid, work_time=random.uniform(0.005, 0.015))

            # Exit critical section
            peterson.exit_critical_section(pid)

    # Create and start threads
    t0 = threading.Thread(target=process, args=(0,))
    t1 = threading.Thread(target=process, args=(1,))

    start = time.time()
    t0.start()
    t1.start()
    t0.join()
    t1.join()
    elapsed = time.time() - start

    # Print results
    peterson.visualizer.print_timeline("Peterson's Algorithm - Execution Timeline")

    print(f"""
  Process 0 entered CS: {peterson.cs_count[0]} times
  Process 1 entered CS: {peterson.cs_count[1]} times
  Total time: {elapsed:.3f}s

  The algorithm guarantees mutual exclusion through the combination
  of flags (intention) and turn (priority yielding).
""")


def peterson_step_by_step():
    """
    Walk through Peterson's algorithm step by step with ASCII visualization.
    """
    print("\n--- Step-by-Step Walkthrough ---\n")

    print("""
  Scenario: Both P0 and P1 try to enter critical section simultaneously.

  Initial State:
  +------------------+------------------+
  |  flag[0] = F     |  flag[1] = F     |
  +------------------+------------------+
  |            turn = 0                 |
  +-------------------------------------+

  Step 1: P0 sets flag[0] = True
  +------------------+------------------+
  |  flag[0] = T     |  flag[1] = F     |  <- P0 wants in
  +------------------+------------------+

  Step 2: P1 sets flag[1] = True
  +------------------+------------------+
  |  flag[0] = T     |  flag[1] = T     |  <- Both want in!
  +------------------+------------------+

  Step 3: P0 sets turn = 1 (other's turn to go first)
  +------------------+------------------+
  |  flag[0] = T     |  flag[1] = T     |
  +------------------+------------------+
  |            turn = 1                 |  <- P0 yields to P1
  +-------------------------------------+

  Step 4: P1 sets turn = 0 (other's turn to go first)
  +------------------+------------------+
  |  flag[0] = T     |  flag[1] = T     |
  +------------------+------------------+
  |            turn = 0                 |  <- P1 yields to P0
  +-------------------------------------+

  Step 5: Check conditions

  P0 checks: flag[1]=T AND turn=0?  -> T AND T = TRUE  -> P0 WAITS
  P1 checks: flag[0]=T AND turn=0?  -> T AND F = FALSE -> P1 ENTERS!

  Result: P1 enters critical section, P0 waits.

  This works because whoever sets 'turn' LAST ends up waiting!
  Both yield, but only the last yield "sticks".
""")


# =================================================================
# SECTION 2: DEKKER'S ALGORITHM
# =================================================================

print("\n" + "="*70)
print("SECTION 2: DEKKER'S ALGORITHM")
print("="*70)
print("""
Dekker's Algorithm (1965) - The First Correct Solution

Dekker's algorithm was the first known correct solution to the
mutual exclusion problem for two processes. It went through several
naive attempts before arriving at the correct solution.

Evolution of the algorithm:
1. Strict Alternation -> Violates progress
2. Flag only         -> Violates mutual exclusion
3. Flag with check   -> Deadlock possible
4. Dekker's Solution -> Correct!
""")


class DekkerAlgorithm:
    """
    Dekker's Algorithm - First correct solution to mutual exclusion.

    Similar to Peterson's but with a different approach to breaking ties.
    Uses flags to indicate intention and turn to break deadlocks.
    """

    def __init__(self):
        self.flag = [False, False]  # Intention flags
        self.turn = 0               # Whose turn on conflict
        self.cs_count = [0, 0]
        self.visualizer = ExecutionVisualizer(2)

    def enter_critical_section(self, process_id: int):
        """
        Dekker's entry protocol.

        Key difference from Peterson: Here we set our flag, then check
        the other's flag. If both are set, we use 'turn' to decide who
        backs off temporarily.
        """
        other = 1 - process_id

        # Raise my flag - I want to enter
        self.flag[process_id] = True

        # While the other also wants to enter...
        while self.flag[other]:
            # If it's not my turn...
            if self.turn != process_id:
                # Back off temporarily
                self.flag[process_id] = False
                # Wait for my turn
                while self.turn != process_id:
                    time.sleep(0.0001)
                # Raise flag again
                self.flag[process_id] = True
            else:
                time.sleep(0.0001)

        self.visualizer.enter_cs(process_id)

    def exit_critical_section(self, process_id: int):
        """
        Exit protocol - give turn to other and clear flag.
        """
        self.visualizer.exit_cs(process_id)
        other = 1 - process_id
        self.turn = other  # Give other process a chance
        self.flag[process_id] = False
        self.cs_count[process_id] += 1


def explain_dekker_evolution():
    """Explain the evolution from naive to correct Dekker's algorithm."""
    print("\n--- Evolution of Dekker's Algorithm ---\n")

    print("""
  ATTEMPT 1: Strict Alternation
  ==============================

  Code:
    while turn != me:
        pass  # wait
    # critical section
    turn = other

  Problem: Violates PROGRESS
  If P0 doesn't want to enter, P1 can't enter twice in a row!

  +-----+     +-----+
  | P0  |     | P1  |
  +-----+     +-----+
    |           |
    | turn=0    | (wants to enter)
    |           | BLOCKED! (waiting for turn=1)
    | (doesn't  |
    |  want CS) |

  P1 must wait even though P0 isn't interested!


  ATTEMPT 2: Flags Only
  ======================

  Code:
    flag[me] = True
    while flag[other]:
        pass  # wait
    # critical section
    flag[me] = False

  Problem: Violates MUTUAL EXCLUSION (race condition)
  Both can check the other's flag before either sets their own!

  Timeline:
    P0: reads flag[1]=False
    P1: reads flag[0]=False
    P0: sets flag[0]=True, enters CS
    P1: sets flag[1]=True, enters CS  <- VIOLATION!


  ATTEMPT 3: Set Flag Then Check
  ===============================

  Code:
    flag[me] = True
    while flag[other]:
        pass  # wait
    # critical section
    flag[me] = False

  Problem: DEADLOCK possible
  Both set their flags, then both wait forever!

    P0: flag[0] = True
    P1: flag[1] = True
    P0: sees flag[1]=True, waits...
    P1: sees flag[0]=True, waits...
    DEADLOCK!


  DEKKER'S SOLUTION: Flags + Turn for Tiebreaker
  ===============================================

  Code:
    flag[me] = True
    while flag[other]:
        if turn != me:
            flag[me] = False    # Back off
            while turn != me:
                pass            # Wait for turn
            flag[me] = True     # Try again
    # critical section
    turn = other
    flag[me] = False

  This works because:
  - Flags prevent the race condition (we check after setting)
  - Turn breaks deadlocks (one process backs off)
  - Turn alternates, ensuring fairness
""")


def demonstrate_dekker():
    """Demonstrate Dekker's Algorithm."""
    print("\n--- Demonstrating Dekker's Algorithm ---\n")

    dekker = DekkerAlgorithm()
    iterations = 10

    def process(pid: int):
        for _ in range(iterations):
            time.sleep(random.uniform(0.001, 0.01))
            dekker.enter_critical_section(pid)
            time.sleep(random.uniform(0.005, 0.015))  # CS work
            dekker.exit_critical_section(pid)

    t0 = threading.Thread(target=process, args=(0,))
    t1 = threading.Thread(target=process, args=(1,))

    start = time.time()
    t0.start()
    t1.start()
    t0.join()
    t1.join()
    elapsed = time.time() - start

    dekker.visualizer.print_timeline("Dekker's Algorithm - Execution Timeline")

    print(f"""
  Process 0 entered CS: {dekker.cs_count[0]} times
  Process 1 entered CS: {dekker.cs_count[1]} times
  Total time: {elapsed:.3f}s

  Dekker's algorithm was groundbreaking - it showed that mutual
  exclusion could be solved with just shared memory, no special
  hardware instructions!
""")


# =================================================================
# SECTION 3: LAMPORT'S BAKERY ALGORITHM
# =================================================================

print("\n" + "="*70)
print("SECTION 3: LAMPORT'S BAKERY ALGORITHM")
print("="*70)
print("""
Lamport's Bakery Algorithm (1974) - N-Process Mutual Exclusion

Named after the "take a number" system at bakeries:
1. Each process takes a number when it wants to enter CS
2. Process with lowest number gets served first
3. Ties broken by process ID

Key insight: Unlike Peterson/Dekker (2 processes only), the Bakery
algorithm works for ANY number of processes!

The algorithm handles the case where two processes might pick the
same number by using process IDs as tiebreakers.
""")


class BakeryAlgorithm:
    """
    Lamport's Bakery Algorithm for N-process mutual exclusion.

    Each process:
    1. "Takes a number" (one more than current max)
    2. Waits for all processes with smaller numbers
    3. Enters critical section
    4. Resets number to 0 when done
    """

    def __init__(self, n_processes: int):
        self.n = n_processes
        # choosing[i] = True while process i is picking a number
        self.choosing = [False] * n_processes
        # number[i] = the ticket number of process i (0 = not interested)
        self.number = [0] * n_processes
        self.cs_count = [0] * n_processes
        self.visualizer = ExecutionVisualizer(n_processes)

    def enter_critical_section(self, process_id: int):
        """
        Bakery entry protocol.

        Step 1: Take a number (max of all numbers + 1)
        Step 2: Wait for all processes with smaller (number, id) pairs
        """
        i = process_id

        # DOORWAY: Choosing a number
        self.choosing[i] = True
        # Take a number: max of all current numbers + 1
        self.number[i] = max(self.number) + 1
        self.choosing[i] = False

        # WAITING: Wait for our turn
        for j in range(self.n):
            if j == i:
                continue

            # Wait while j is choosing (might pick same/lower number)
            while self.choosing[j]:
                time.sleep(0.0001)

            # Wait while j has a "better" ticket:
            # j has priority if: number[j] != 0 AND (number[j], j) < (number[i], i)
            while self.number[j] != 0 and self._has_priority(j, i):
                time.sleep(0.0001)

        self.visualizer.enter_cs(i)

    def _has_priority(self, j: int, i: int) -> bool:
        """
        Check if process j has priority over process i.
        Uses lexicographic comparison of (number, id) pairs.
        """
        if self.number[j] < self.number[i]:
            return True
        if self.number[j] == self.number[i] and j < i:
            return True
        return False

    def exit_critical_section(self, process_id: int):
        """Exit protocol - reset our number to 0."""
        self.visualizer.exit_cs(process_id)
        self.number[process_id] = 0
        self.cs_count[process_id] += 1


def bakery_step_by_step():
    """Walk through the Bakery algorithm with ASCII visualization."""
    print("\n--- Bakery Algorithm Step-by-Step ---\n")

    print("""
  Scenario: 4 processes (P0-P3), P1 and P2 try to enter simultaneously

  Initial State:
  +--------+--------+--------+--------+
  | P0     | P1     | P2     | P3     |
  +--------+--------+--------+--------+
  | num=0  | num=0  | num=0  | num=0  |
  +--------+--------+--------+--------+

  Step 1: P1 starts choosing (sets choosing[1]=True)
  Step 2: P2 starts choosing (sets choosing[2]=True)

  +--------+--------+--------+--------+
  | P0     | P1     | P2     | P3     |
  +--------+--------+--------+--------+
  | num=0  | TAKING | TAKING | num=0  |
  +--------+--------+--------+--------+

  Step 3: P1 picks number = max(0,0,0,0) + 1 = 1
  Step 4: P2 picks number = max(0,1,0,0) + 1 = 2  (P1 was faster)

  +--------+--------+--------+--------+
  | P0     | P1     | P2     | P3     |
  +--------+--------+--------+--------+
  | num=0  | num=1  | num=2  | num=0  |
  +--------+--------+--------+--------+

  Step 5: P1 checks all others:
    - P0: num=0, skip (not interested)
    - P2: (2,2) > (1,1), P1 wins!
    - P3: num=0, skip
  P1 ENTERS CRITICAL SECTION!

  Step 6: P2 checks all others:
    - P0: num=0, skip
    - P1: (1,1) < (2,2), P2 waits for P1...

  +--------------------------------------------------+
  |                                                  |
  |  "Now serving: P1 (ticket #1)"                   |
  |                                                  |
  |  Waiting: P2 (ticket #2)                         |
  |                                                  |
  +--------------------------------------------------+

  Step 7: P1 exits, sets number[1] = 0
  Step 8: P2 now sees P1's number is 0, enters CS

  The algorithm ensures:
  - Processes are served in ticket number order
  - Ties broken by process ID
  - No starvation (bounded waiting)
""")


def demonstrate_bakery():
    """Demonstrate Bakery Algorithm with multiple processes."""
    print("\n--- Demonstrating Bakery Algorithm ---\n")

    n_processes = 4
    bakery = BakeryAlgorithm(n_processes)
    iterations = 8

    def process(pid: int):
        for _ in range(iterations):
            time.sleep(random.uniform(0.001, 0.02))
            bakery.enter_critical_section(pid)
            time.sleep(random.uniform(0.005, 0.015))  # CS work
            bakery.exit_critical_section(pid)

    threads = []
    for i in range(n_processes):
        t = threading.Thread(target=process, args=(i,))
        threads.append(t)

    start = time.time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.time() - start

    bakery.visualizer.print_timeline("Bakery Algorithm - Execution Timeline")

    print(f"\n  CS entries per process:")
    for i in range(n_processes):
        print(f"    Process {i}: {bakery.cs_count[i]} times")
    print(f"  Total time: {elapsed:.3f}s")
    print(f"""
  The Bakery Algorithm scales to N processes and provides
  fairness through the ticket system - no starvation!
""")


# =================================================================
# SECTION 4: HARDWARE SOLUTIONS
# =================================================================

print("\n" + "="*70)
print("SECTION 4: HARDWARE-BASED SYNCHRONIZATION")
print("="*70)
print("""
Hardware Solutions: Atomic Instructions

Software solutions (Peterson, Dekker, Bakery) are complex and have
assumptions (sequential consistency) that don't hold on modern CPUs.

Modern processors provide ATOMIC INSTRUCTIONS that execute
indivisibly (cannot be interrupted):

1. TEST-AND-SET (TAS): Atomically read and set to True
2. COMPARE-AND-SWAP (CAS): Atomically compare and conditionally update
3. FETCH-AND-ADD: Atomically increment and return old value

These are the building blocks for locks, semaphores, and other
synchronization primitives in real operating systems!
""")


class AtomicBoolean:
    """
    Simulates an atomic boolean with test-and-set operation.

    In real hardware, this would be a single assembly instruction
    like x86's XCHG or ARM's LDREX/STREX.
    """

    def __init__(self, initial: bool = False):
        self._value = initial
        self._lock = threading.Lock()  # Used to simulate atomicity

    def test_and_set(self) -> bool:
        """
        Atomically: Read current value, set to True, return old value.

        In x86 assembly (pseudocode):
            XCHG reg, [mem]   ; Exchange register with memory atomically

        If returns False -> we acquired the lock (it was free)
        If returns True  -> lock was already held (we failed)
        """
        with self._lock:
            old_value = self._value
            self._value = True
            return old_value

    def clear(self):
        """Set value to False."""
        with self._lock:
            self._value = False

    def get(self) -> bool:
        """Read current value."""
        with self._lock:
            return self._value


class AtomicInteger:
    """
    Simulates atomic integer operations including Compare-and-Swap.
    """

    def __init__(self, initial: int = 0):
        self._value = initial
        self._lock = threading.Lock()

    def compare_and_swap(self, expected: int, new_value: int) -> bool:
        """
        Atomically: If current value equals expected, set to new_value.
        Returns True if swap occurred, False otherwise.

        In x86 assembly:
            CMPXCHG [mem], reg  ; Compare and exchange

        This is the foundation of lock-free data structures!
        """
        with self._lock:
            if self._value == expected:
                self._value = new_value
                return True
            return False

    def fetch_and_add(self, delta: int = 1) -> int:
        """
        Atomically: Return current value and add delta.

        In x86 assembly:
            LOCK XADD [mem], reg  ; Exchange and add
        """
        with self._lock:
            old = self._value
            self._value += delta
            return old

    def get(self) -> int:
        """Read current value."""
        with self._lock:
            return self._value

    def set(self, value: int):
        """Set value."""
        with self._lock:
            self._value = value


class TestAndSetLock:
    """
    Spinlock using Test-and-Set.

    The simplest possible lock implementation!
    """

    def __init__(self):
        self.locked = AtomicBoolean(False)
        self.cs_count = 0
        self.visualizer = ExecutionVisualizer(4)
        self._count_lock = threading.Lock()

    def acquire(self, thread_id: int = 0):
        """
        Spin until we acquire the lock.

        This is a SPINLOCK - it busy-waits, using CPU cycles while waiting.
        Good for short critical sections, bad for long waits.
        """
        spin_count = 0
        while self.locked.test_and_set():
            # Lock was already True, keep spinning
            spin_count += 1
            time.sleep(0.0001)  # Reduce CPU usage in simulation
        # test_and_set returned False, meaning lock was free and we set it to True
        self.visualizer.enter_cs(thread_id)

    def release(self, thread_id: int = 0):
        """Release the lock by clearing it."""
        self.visualizer.exit_cs(thread_id)
        self.locked.clear()
        with self._count_lock:
            self.cs_count += 1


class CompareAndSwapLock:
    """
    Spinlock using Compare-and-Swap.

    CAS is more flexible than TAS - it can be used for lock-free algorithms.
    """

    def __init__(self):
        self.state = AtomicInteger(0)  # 0 = unlocked, 1 = locked
        self.cs_count = 0
        self.visualizer = ExecutionVisualizer(4)
        self._count_lock = threading.Lock()

    def acquire(self, thread_id: int = 0):
        """
        Try to change state from 0 (unlocked) to 1 (locked).
        Spin until successful.
        """
        while not self.state.compare_and_swap(0, 1):
            time.sleep(0.0001)
        self.visualizer.enter_cs(thread_id)

    def release(self, thread_id: int = 0):
        """Release by setting state to 0."""
        self.visualizer.exit_cs(thread_id)
        self.state.set(0)
        with self._count_lock:
            self.cs_count += 1


class TicketLock:
    """
    A FAIR spinlock using Fetch-and-Add.

    Like the bakery algorithm but using atomic hardware operations.
    Processes are served in FIFO order!

    This avoids the "thundering herd" problem of simple spinlocks.
    """

    def __init__(self):
        self.next_ticket = AtomicInteger(0)  # Next ticket to give out
        self.now_serving = AtomicInteger(0)  # Currently serving this ticket
        self.cs_count = 0
        self.visualizer = ExecutionVisualizer(4)
        self._count_lock = threading.Lock()

    def acquire(self, thread_id: int = 0):
        """
        Take a ticket and wait for our number to be called.
        """
        # Atomically get our ticket number
        my_ticket = self.next_ticket.fetch_and_add(1)

        # Wait until our number is being served
        while self.now_serving.get() != my_ticket:
            time.sleep(0.0001)

        self.visualizer.enter_cs(thread_id)

    def release(self, thread_id: int = 0):
        """
        Serve the next ticket.
        """
        self.visualizer.exit_cs(thread_id)
        self.now_serving.fetch_and_add(1)
        with self._count_lock:
            self.cs_count += 1


def explain_hardware_ops():
    """Explain hardware synchronization operations."""
    print("\n--- Understanding Atomic Operations ---\n")

    print("""
  TEST-AND-SET (TAS)
  ==================

  Operation: Atomically read value and set to True

  Pseudocode:
    bool test_and_set(bool *target) {
        bool old = *target;
        *target = TRUE;
        return old;
    }

  x86 Assembly:
    MOV AL, 1           ; Load 1 into AL
    XCHG [lock], AL     ; Exchange atomically
    ; AL now contains old value

  Using TAS for a spinlock:
    acquire:
        while test_and_set(&lock):
            pass  # spin
    release:
        lock = False


  COMPARE-AND-SWAP (CAS)
  ======================

  Operation: If value equals expected, set to new value; return success

  Pseudocode:
    bool CAS(int *ptr, int expected, int new_val) {
        if (*ptr == expected) {
            *ptr = new_val;
            return true;
        }
        return false;
    }

  x86 Assembly:
    MOV EAX, expected   ; Expected value in EAX
    LOCK CMPXCHG [ptr], new_val  ; Atomic compare-exchange
    ; ZF set if successful

  CAS is the foundation of LOCK-FREE programming!


  SPINLOCK COMPARISON
  ===================

  +------------------+------------+------------+---------------+
  | Type             | Fairness   | Overhead   | Use Case      |
  +------------------+------------+------------+---------------+
  | TAS Spinlock     | Unfair     | Low        | Short CS      |
  | CAS Spinlock     | Unfair     | Low        | Short CS      |
  | Ticket Lock      | FIFO Fair  | Medium     | Fair access   |
  +------------------+------------+------------+---------------+

  TAS/CAS spinlocks can "starve" some threads - whoever wins the
  race gets the lock, even if they just released it!

  Ticket locks guarantee FIFO ordering but have slightly more
  overhead from the two atomic variables.
""")


def demonstrate_hardware_locks():
    """Demonstrate hardware-based locks."""
    print("\n--- Demonstrating Hardware-Based Locks ---\n")

    def test_lock(lock, name: str, n_threads: int = 4, iterations: int = 8):
        """Test a lock implementation."""
        print(f"\n  Testing: {name}")
        print(f"  {'-'*50}")

        def worker(tid: int):
            for _ in range(iterations):
                time.sleep(random.uniform(0.001, 0.01))
                lock.acquire(tid)
                time.sleep(random.uniform(0.002, 0.008))  # CS work
                lock.release(tid)

        threads = []
        for i in range(n_threads):
            t = threading.Thread(target=worker, args=(i,))
            threads.append(t)

        start = time.time()
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        elapsed = time.time() - start

        lock.visualizer.print_timeline(f"{name} - Execution Timeline")
        print(f"  Total CS entries: {lock.cs_count}")
        print(f"  Time: {elapsed:.3f}s")

    # Test each lock type
    test_lock(TestAndSetLock(), "Test-and-Set Spinlock")
    test_lock(CompareAndSwapLock(), "Compare-and-Swap Spinlock")
    test_lock(TicketLock(), "Ticket Lock (Fair)")

    print(f"""
  Notice how all three locks prevent mutual exclusion violations!
  The Ticket Lock provides fairness - threads are served in order.
""")


# =================================================================
# COMPARISON AND ANALYSIS
# =================================================================

def compare_algorithms():
    """Compare all synchronization algorithms."""
    print("\n" + "="*70)
    print("ALGORITHM COMPARISON")
    print("="*70)

    print("""
  +------------------+----------+----------+----------+----------------+
  | Algorithm        | Mutual   | Progress | Bounded  | # Processes    |
  |                  | Exclus.  |          | Waiting  |                |
  +------------------+----------+----------+----------+----------------+
  | Peterson's       |    Yes   |    Yes   |    Yes   | 2              |
  | Dekker's         |    Yes   |    Yes   |    Yes   | 2              |
  | Bakery           |    Yes   |    Yes   |    Yes   | N              |
  | TAS Spinlock     |    Yes   |    Yes   |    No*   | N              |
  | CAS Spinlock     |    Yes   |    Yes   |    No*   | N              |
  | Ticket Lock      |    Yes   |    Yes   |    Yes   | N              |
  +------------------+----------+----------+----------+----------------+

  * TAS/CAS spinlocks can cause starvation (no bounded waiting)


  COMPLEXITY ANALYSIS
  ===================

  Space Complexity:
  - Peterson/Dekker: O(1) - fixed variables for 2 processes
  - Bakery: O(N) - one number per process
  - Hardware locks: O(1) - just the lock variable(s)

  Time Complexity (per CS entry):
  - All algorithms: O(N) in worst case (must check all processes)
  - Hardware locks: O(1) for the atomic operation itself


  REAL-WORLD USAGE
  ================

  Peterson/Dekker: Historical interest, rarely used today
  - Require memory barriers on modern CPUs
  - Too complex for practical use

  Bakery Algorithm: Inspiration for ticket locks
  - Software-only, works without atomic instructions
  - Used in some embedded systems

  TAS/CAS Spinlocks: Widely used in kernels
  - Linux spinlock_t uses similar primitives
  - Good for short critical sections

  Ticket Locks: Used when fairness matters
  - Linux switched to ticket locks then to MCS locks
  - Prevent starvation under contention
""")


# =================================================================
# EXERCISES
# =================================================================

def print_exercises():
    """Print exercises for the reader."""
    print("\n" + "="*70)
    print("EXERCISES FOR YOU")
    print("="*70)
    print("""
1. FILTER LOCK
   Implement the Filter Lock algorithm for N processes.
   It's a generalization of Peterson's algorithm!
   Hint: Use N-1 "levels" that processes must pass through.

2. MCS LOCK
   Implement the MCS (Mellor-Crummey and Scott) lock.
   It's a queue-based spinlock that scales better than ticket locks.
   Hint: Each thread spins on its own cache line.

3. READER-WRITER LOCK WITH CAS
   Implement a reader-writer lock using only Compare-and-Swap.
   Allow multiple readers OR one writer.
   Hint: Use a counter - positive = readers, -1 = writer.

4. SEQUENCE LOCK (SEQLOCK)
   Implement a seqlock for read-mostly data.
   Writers increment sequence number before AND after writing.
   Readers check sequence didn't change during read.

5. EXPONENTIAL BACKOFF
   Modify the TAS spinlock to use exponential backoff.
   Instead of tight spinning, wait longer after each failed attempt.
   This reduces contention and improves performance!

6. MEMORY BARRIERS
   Research why Peterson's algorithm needs memory barriers on modern CPUs.
   Add the appropriate barriers (threading.Thread provides these implicitly
   but in real systems you'd need explicit fence instructions).

7. LOCK-FREE COUNTER
   Using only CAS, implement a thread-safe counter that:
   - Supports increment, decrement, and read
   - Never uses locks (retry on CAS failure instead)

Run: python challenge_05_sync_algorithms.py
""")


# =================================================================
# MAIN EXECUTION
# =================================================================

if __name__ == "__main__":
    print("\n" + "#"*70)
    print("#  CLASSIC SYNCHRONIZATION ALGORITHMS")
    print("#  Understanding mutual exclusion from first principles")
    print("#"*70)

    # Section 1: Peterson's Algorithm
    peterson_step_by_step()
    demonstrate_peterson()

    # Section 2: Dekker's Algorithm
    explain_dekker_evolution()
    demonstrate_dekker()

    # Section 3: Bakery Algorithm
    bakery_step_by_step()
    demonstrate_bakery()

    # Section 4: Hardware Solutions
    explain_hardware_ops()
    demonstrate_hardware_locks()

    # Comparison and Analysis
    compare_algorithms()

    # Exercises
    print_exercises()

    print("\n" + "="*70)
    print("KEY TAKEAWAYS")
    print("="*70)
    print("""
1. MUTUAL EXCLUSION is fundamental to concurrent programming
   - Only one process in critical section at a time

2. THREE REQUIREMENTS for a correct solution:
   - Mutual Exclusion: No two in CS simultaneously
   - Progress: If CS is free and someone wants in, they get in
   - Bounded Waiting: No starvation

3. SOFTWARE SOLUTIONS (Peterson, Dekker, Bakery):
   - Work with just shared memory
   - Require memory ordering guarantees
   - Educational but rarely used in practice

4. HARDWARE SOLUTIONS (TAS, CAS):
   - Modern CPUs provide atomic instructions
   - Simpler, faster, and more practical
   - Foundation of real synchronization primitives

5. FAIRNESS vs PERFORMANCE:
   - Simple spinlocks are fast but unfair
   - Ticket/queue locks add fairness with some overhead
   - Choose based on your requirements!

The journey from Dekker's 1965 algorithm to modern lock-free
data structures shows how our understanding of concurrency
has evolved over 60 years of computer science!
""")
