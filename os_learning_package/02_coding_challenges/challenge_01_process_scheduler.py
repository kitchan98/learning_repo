"""
=================================================================
CODING CHALLENGE 1: Build Your Own Process Scheduler
=================================================================

Learn scheduling algorithms by implementing them yourself!

The best way to understand FCFS, SJF, Round Robin, and Priority
scheduling is to write the code.

Run this file: python challenge_01_process_scheduler.py
=================================================================
"""

from dataclasses import dataclass
from typing import List, Tuple
from collections import deque
import copy


@dataclass
class Process:
    """A process with scheduling attributes."""
    pid: str                # Process ID (e.g., "P1")
    arrival_time: int       # When it arrives in ready queue
    burst_time: int         # How long it needs the CPU
    priority: int = 0       # Lower number = higher priority

    # These will be calculated
    remaining_time: int = 0
    start_time: int = -1
    completion_time: int = 0
    waiting_time: int = 0
    turnaround_time: int = 0
    response_time: int = -1

    def __post_init__(self):
        self.remaining_time = self.burst_time


def print_gantt_chart(timeline: List[Tuple[str, int, int]]):
    """Print a visual Gantt chart of the schedule."""
    print("\n" + "="*60)
    print("GANTT CHART")
    print("="*60)

    # Top border
    chart = "|"
    times = "0"

    for pid, start, end in timeline:
        width = max(4, (end - start) * 2)
        chart += f" {pid:^{width-2}} |"
        times += f"{end:>{width}}"

    print(chart)
    print(times)


def print_metrics(processes: List[Process]):
    """Print performance metrics for all processes."""
    print("\n" + "="*60)
    print("PROCESS METRICS")
    print("="*60)
    print(f"{'PID':<5} {'Arrival':<8} {'Burst':<6} {'Start':<6} {'End':<6} {'Wait':<6} {'TAT':<6} {'Response':<8}")
    print("-" * 60)

    total_wait = 0
    total_tat = 0
    total_response = 0

    for p in sorted(processes, key=lambda x: x.pid):
        print(f"{p.pid:<5} {p.arrival_time:<8} {p.burst_time:<6} {p.start_time:<6} {p.completion_time:<6} {p.waiting_time:<6} {p.turnaround_time:<6} {p.response_time:<8}")
        total_wait += p.waiting_time
        total_tat += p.turnaround_time
        total_response += p.response_time

    n = len(processes)
    print("-" * 60)
    print(f"AVERAGES: Wait={total_wait/n:.2f}  Turnaround={total_tat/n:.2f}  Response={total_response/n:.2f}")


# =================================================================
# CHALLENGE 1A: First Come First Serve (FCFS)
# =================================================================

def fcfs_scheduler(processes: List[Process]) -> List[Tuple[str, int, int]]:
    """
    Implement FCFS (First Come First Serve) scheduling.

    Rules:
    - Processes are executed in order of arrival time
    - Non-preemptive: once a process starts, it runs to completion
    - Tie-breaker: lower PID goes first

    Returns: Timeline as list of (pid, start_time, end_time) tuples

    YOUR TASK: Fill in the implementation below!
    """
    timeline = []
    current_time = 0

    # Sort by arrival time, then by PID for ties
    ready_queue = sorted(processes, key=lambda p: (p.arrival_time, p.pid))

    # ============= YOUR CODE HERE =============
    # Hint: For each process in ready_queue:
    # 1. If current_time < arrival_time, CPU is idle (jump to arrival)
    # 2. Set start_time, completion_time
    # 3. Calculate waiting_time and turnaround_time
    # 4. Add to timeline
    # 5. Advance current_time

    for p in ready_queue:
        # Handle idle time
        if current_time < p.arrival_time:
            current_time = p.arrival_time

        # Schedule the process
        p.start_time = current_time
        p.response_time = p.start_time - p.arrival_time
        p.completion_time = current_time + p.burst_time
        p.turnaround_time = p.completion_time - p.arrival_time
        p.waiting_time = p.turnaround_time - p.burst_time

        timeline.append((p.pid, p.start_time, p.completion_time))
        current_time = p.completion_time

    # ==========================================

    return timeline


# =================================================================
# CHALLENGE 1B: Shortest Job First (SJF) - Non-preemptive
# =================================================================

def sjf_scheduler(processes: List[Process]) -> List[Tuple[str, int, int]]:
    """
    Implement SJF (Shortest Job First) scheduling.

    Rules:
    - At each scheduling decision, pick the process with shortest burst time
    - Only consider processes that have ARRIVED
    - Non-preemptive: once a process starts, it runs to completion
    - Tie-breaker: earlier arrival time, then lower PID

    Returns: Timeline as list of (pid, start_time, end_time) tuples

    YOUR TASK: Fill in the implementation below!
    """
    timeline = []
    current_time = 0
    remaining = processes.copy()

    # ============= YOUR CODE HERE =============
    # Hint: While there are remaining processes:
    # 1. Find all processes that have arrived (arrival_time <= current_time)
    # 2. If none, jump to next arrival time
    # 3. Pick the one with shortest burst_time
    # 4. Execute it (non-preemptive)

    while remaining:
        # Find available processes
        available = [p for p in remaining if p.arrival_time <= current_time]

        if not available:
            # CPU idle - jump to next arrival
            next_arrival = min(p.arrival_time for p in remaining)
            current_time = next_arrival
            continue

        # Pick shortest job (tie-breaker: arrival, then PID)
        shortest = min(available, key=lambda p: (p.burst_time, p.arrival_time, p.pid))

        # Schedule it
        shortest.start_time = current_time
        shortest.response_time = shortest.start_time - shortest.arrival_time
        shortest.completion_time = current_time + shortest.burst_time
        shortest.turnaround_time = shortest.completion_time - shortest.arrival_time
        shortest.waiting_time = shortest.turnaround_time - shortest.burst_time

        timeline.append((shortest.pid, shortest.start_time, shortest.completion_time))
        current_time = shortest.completion_time
        remaining.remove(shortest)

    # ==========================================

    return timeline


# =================================================================
# CHALLENGE 1C: Round Robin
# =================================================================

def round_robin_scheduler(processes: List[Process], quantum: int) -> List[Tuple[str, int, int]]:
    """
    Implement Round Robin scheduling.

    Rules:
    - Each process gets 'quantum' time units before being preempted
    - If a process finishes before quantum expires, it releases CPU early
    - Processes that arrive during execution go to end of queue
    - Preempted processes go to end of queue

    Returns: Timeline as list of (pid, start_time, end_time) tuples

    YOUR TASK: Fill in the implementation below!
    """
    timeline = []
    current_time = 0
    ready_queue = deque()
    remaining = sorted(processes, key=lambda p: p.arrival_time)

    # ============= YOUR CODE HERE =============
    # Hint:
    # 1. Add processes to ready_queue as they arrive
    # 2. Take front of queue, execute for min(quantum, remaining_time)
    # 3. If not done, add back to end of queue
    # 4. Track response_time (first time process gets CPU)

    # Index to track which processes have been added
    idx = 0

    while ready_queue or idx < len(remaining):
        # Add newly arrived processes
        while idx < len(remaining) and remaining[idx].arrival_time <= current_time:
            ready_queue.append(remaining[idx])
            idx += 1

        if not ready_queue:
            # CPU idle
            current_time = remaining[idx].arrival_time
            continue

        # Get next process
        p = ready_queue.popleft()

        # Track first response
        if p.response_time == -1:
            p.start_time = current_time
            p.response_time = current_time - p.arrival_time

        # Execute for quantum or until done
        exec_time = min(quantum, p.remaining_time)
        start = current_time
        current_time += exec_time
        p.remaining_time -= exec_time

        timeline.append((p.pid, start, current_time))

        # Add any processes that arrived during execution
        while idx < len(remaining) and remaining[idx].arrival_time <= current_time:
            ready_queue.append(remaining[idx])
            idx += 1

        # If not done, add back to queue
        if p.remaining_time > 0:
            ready_queue.append(p)
        else:
            p.completion_time = current_time
            p.turnaround_time = p.completion_time - p.arrival_time
            p.waiting_time = p.turnaround_time - p.burst_time

    # ==========================================

    return timeline


# =================================================================
# CHALLENGE 1D: Priority Scheduling (Non-preemptive)
# =================================================================

def priority_scheduler(processes: List[Process]) -> List[Tuple[str, int, int]]:
    """
    Implement Priority scheduling (non-preemptive).

    Rules:
    - Lower priority NUMBER = higher priority (e.g., 1 > 2 > 3)
    - At each scheduling decision, pick highest priority among arrived processes
    - Non-preemptive: once started, runs to completion
    - Tie-breaker: earlier arrival, then lower PID

    Returns: Timeline as list of (pid, start_time, end_time) tuples

    YOUR TASK: Modify SJF to use priority instead of burst time!
    """
    timeline = []
    current_time = 0
    remaining = processes.copy()

    # ============= YOUR CODE HERE =============

    while remaining:
        available = [p for p in remaining if p.arrival_time <= current_time]

        if not available:
            next_arrival = min(p.arrival_time for p in remaining)
            current_time = next_arrival
            continue

        # Pick highest priority (lowest number)
        highest = min(available, key=lambda p: (p.priority, p.arrival_time, p.pid))

        highest.start_time = current_time
        highest.response_time = highest.start_time - highest.arrival_time
        highest.completion_time = current_time + highest.burst_time
        highest.turnaround_time = highest.completion_time - highest.arrival_time
        highest.waiting_time = highest.turnaround_time - highest.burst_time

        timeline.append((highest.pid, highest.start_time, highest.completion_time))
        current_time = highest.completion_time
        remaining.remove(highest)

    # ==========================================

    return timeline


# =================================================================
# TEST YOUR IMPLEMENTATIONS
# =================================================================

def test_schedulers():
    """Test all schedulers with sample data."""

    # Test data - feel free to modify!
    test_processes = [
        Process("P1", arrival_time=0, burst_time=6, priority=2),
        Process("P2", arrival_time=1, burst_time=4, priority=1),
        Process("P3", arrival_time=2, burst_time=2, priority=3),
        Process("P4", arrival_time=3, burst_time=3, priority=4),
    ]

    print("\n" + "="*70)
    print(" PROCESS SCHEDULING SIMULATOR ")
    print("="*70)
    print("\nInput Processes:")
    print(f"{'PID':<5} {'Arrival':<10} {'Burst':<10} {'Priority':<10}")
    print("-" * 35)
    for p in test_processes:
        print(f"{p.pid:<5} {p.arrival_time:<10} {p.burst_time:<10} {p.priority:<10}")

    # Test FCFS
    print("\n\n" + "#"*70)
    print("# 1. FCFS (First Come First Serve)")
    print("#"*70)
    processes = copy.deepcopy(test_processes)
    timeline = fcfs_scheduler(processes)
    print_gantt_chart(timeline)
    print_metrics(processes)

    # Test SJF
    print("\n\n" + "#"*70)
    print("# 2. SJF (Shortest Job First)")
    print("#"*70)
    processes = copy.deepcopy(test_processes)
    timeline = sjf_scheduler(processes)
    print_gantt_chart(timeline)
    print_metrics(processes)

    # Test Round Robin
    print("\n\n" + "#"*70)
    print("# 3. Round Robin (Quantum = 2)")
    print("#"*70)
    processes = copy.deepcopy(test_processes)
    timeline = round_robin_scheduler(processes, quantum=2)
    print_gantt_chart(timeline)
    print_metrics(processes)

    # Test Priority
    print("\n\n" + "#"*70)
    print("# 4. Priority Scheduling")
    print("#"*70)
    processes = copy.deepcopy(test_processes)
    timeline = priority_scheduler(processes)
    print_gantt_chart(timeline)
    print_metrics(processes)


# =================================================================
# MINI EXERCISES
# =================================================================

"""
EXERCISES - Try these after understanding the implementations!

1. CONVOY EFFECT
   Create a process set that demonstrates the convoy effect in FCFS.
   Hint: One long process arriving before several short ones.

2. STARVATION IN SJF
   Create a scenario where a long process starves (never runs) in SJF.
   Hint: Keep adding short processes.

3. QUANTUM IMPACT
   Run Round Robin with quantum=1, quantum=5, and quantum=100.
   Compare the average waiting times. What do you observe?

4. PREEMPTIVE SJF (BONUS)
   Modify sjf_scheduler to be preemptive (also called SRTF -
   Shortest Remaining Time First). When a new process arrives,
   check if it has less remaining time than current process.

5. AGING (BONUS)
   Modify priority_scheduler to implement aging: every time unit
   a process waits, decrease its priority number (increase priority).
   This prevents starvation.
"""


if __name__ == "__main__":
    test_schedulers()

    print("\n\n" + "="*70)
    print("CHALLENGES FOR YOU:")
    print("="*70)
    print("""
1. Try modifying the test processes and observe how results change
2. Implement the EXERCISES at the bottom of this file
3. Add your own scheduling algorithm (e.g., Multilevel Feedback Queue)
4. Make the schedulers handle I/O bursts (processes that block)

Run: python challenge_01_process_scheduler.py
""")
