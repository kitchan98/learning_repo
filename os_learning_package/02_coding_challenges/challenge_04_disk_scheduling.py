"""
=================================================================
CODING CHALLENGE 4: Disk Scheduling Algorithms
=================================================================

Your disk head is at track 50. Requests come in for tracks:
82, 170, 43, 140, 24, 16, 190

In what order do you serve them? The answer affects performance!

Run this file: python challenge_04_disk_scheduling.py
=================================================================
"""

from typing import List, Tuple
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt


def calculate_total_movement(sequence: List[int], start: int) -> int:
    """Calculate total head movement for a sequence."""
    total = 0
    current = start
    for track in sequence:
        total += abs(track - current)
        current = track
    return total


def print_schedule(name: str, sequence: List[int], start: int):
    """Print schedule with visual representation."""
    movement = calculate_total_movement(sequence, start)
    print(f"\n{name}")
    print(f"  Order: {start} -> {' -> '.join(map(str, sequence))}")
    print(f"  Total head movement: {movement} tracks")
    return movement


# =================================================================
# CHALLENGE 4A: FCFS (First Come First Serve)
# =================================================================

def fcfs_disk(requests: List[int], start: int) -> List[int]:
    """
    FCFS: Serve requests in the order they arrive.

    Simple but inefficient - head may jump back and forth.

    YOUR TASK: Return the order of requests to serve.
    (This one is trivial - just return requests as-is!)
    """
    # ============= YOUR CODE HERE =============
    return requests.copy()
    # ==========================================


# =================================================================
# CHALLENGE 4B: SSTF (Shortest Seek Time First)
# =================================================================

def sstf_disk(requests: List[int], start: int) -> List[int]:
    """
    SSTF: Always go to the nearest request.

    Like SJF for disk - good average but can starve far tracks.

    YOUR TASK: At each step, pick the closest unserved request.
    """
    result = []
    remaining = requests.copy()
    current = start

    # ============= YOUR CODE HERE =============
    while remaining:
        # Find closest request
        closest = min(remaining, key=lambda x: abs(x - current))
        result.append(closest)
        current = closest
        remaining.remove(closest)
    # ==========================================

    return result


# =================================================================
# CHALLENGE 4C: SCAN (Elevator Algorithm)
# =================================================================

def scan_disk(requests: List[int], start: int, direction: str = "up",
              max_track: int = 199) -> List[int]:
    """
    SCAN: Move in one direction until the end, then reverse.

    Like an elevator - serves everyone on the way up, then down.

    YOUR TASK: Implement the elevator algorithm.

    Args:
        requests: List of requested tracks
        start: Starting position
        direction: "up" (toward higher tracks) or "down"
        max_track: Highest track number
    """
    result = []

    # ============= YOUR CODE HERE =============
    # Separate requests into those above and below start
    above = sorted([r for r in requests if r >= start])
    below = sorted([r for r in requests if r < start], reverse=True)

    if direction == "up":
        # Go up first, then down
        result = above + below
    else:
        # Go down first, then up
        result = below + list(reversed(above))
    # ==========================================

    return result


# =================================================================
# CHALLENGE 4D: C-SCAN (Circular SCAN)
# =================================================================

def cscan_disk(requests: List[int], start: int, max_track: int = 199) -> List[int]:
    """
    C-SCAN: Move in one direction only, then jump back to start.

    Provides more uniform wait times than SCAN.

    Example: Go 50->100->199, jump to 0, go 0->49

    YOUR TASK: Implement circular SCAN.
    """
    result = []

    # ============= YOUR CODE HERE =============
    # Separate requests
    above = sorted([r for r in requests if r >= start])
    below = sorted([r for r in requests if r < start])

    # Go up, then jump to beginning and continue up
    result = above + below
    # ==========================================

    return result


# =================================================================
# CHALLENGE 4E: LOOK and C-LOOK
# =================================================================

def look_disk(requests: List[int], start: int, direction: str = "up") -> List[int]:
    """
    LOOK: Like SCAN but only go as far as the last request, not to the end.

    More efficient than SCAN - doesn't waste time going to disk edges.

    YOUR TASK: Implement LOOK algorithm.
    """
    result = []

    # ============= YOUR CODE HERE =============
    above = sorted([r for r in requests if r >= start])
    below = sorted([r for r in requests if r < start], reverse=True)

    if direction == "up":
        result = above + below
    else:
        result = below + list(reversed(above))
    # ==========================================

    return result


def clook_disk(requests: List[int], start: int) -> List[int]:
    """
    C-LOOK: Like C-SCAN but only go as far as requests exist.

    YOUR TASK: Implement C-LOOK algorithm.
    """
    result = []

    # ============= YOUR CODE HERE =============
    above = sorted([r for r in requests if r >= start])
    below = sorted([r for r in requests if r < start])

    result = above + below
    # ==========================================

    return result


# =================================================================
# VISUALIZATION
# =================================================================

def visualize_disk_scheduling(requests: List[int], start: int,
                             algorithm_name: str, sequence: List[int],
                             filename: str = None):
    """Create a visual plot of disk head movement."""

    full_sequence = [start] + sequence
    steps = list(range(len(full_sequence)))

    plt.figure(figsize=(10, 6))
    plt.plot(full_sequence, steps, 'b-o', linewidth=2, markersize=8)

    # Mark start position
    plt.plot(start, 0, 'go', markersize=15, label='Start')

    # Add track labels
    for i, (track, step) in enumerate(zip(full_sequence, steps)):
        plt.annotate(f'{track}', (track, step),
                    textcoords="offset points", xytext=(10, 0),
                    fontsize=9)

    plt.xlabel('Track Number', fontsize=12)
    plt.ylabel('Time Step', fontsize=12)
    plt.title(f'{algorithm_name} Disk Scheduling\nTotal movement: {calculate_total_movement(sequence, start)} tracks',
             fontsize=14)
    plt.grid(True, alpha=0.3)
    plt.gca().invert_yaxis()  # Time goes down

    if filename:
        plt.savefig(filename, dpi=100, bbox_inches='tight')
        print(f"  Saved visualization to: {filename}")
    plt.close()


def create_ascii_visualization(requests: List[int], start: int,
                               sequence: List[int], max_track: int = 199):
    """Create an ASCII visualization of disk head movement."""

    width = 60
    full_sequence = [start] + sequence

    print("\n  Track Position (0-199):")
    print("  " + "-" * (width + 4))

    for i, track in enumerate(full_sequence):
        pos = int(track / max_track * width)
        line = [' '] * (width + 1)
        line[pos] = '*'

        if i == 0:
            label = f"START({track})"
        else:
            movement = track - full_sequence[i-1]
            direction = "->" if movement > 0 else "<-"
            label = f"{track} {direction}"

        print(f"  |{''.join(line)}| {label}")

    print("  " + "-" * (width + 4))
    print(f"  0{' ' * (width-3)}199")


# =================================================================
# RUN ALL ALGORITHMS
# =================================================================

def compare_algorithms():
    """Compare all disk scheduling algorithms."""

    # Test data
    requests = [82, 170, 43, 140, 24, 16, 190]
    start = 50

    print("\n" + "="*70)
    print(" DISK SCHEDULING ALGORITHM COMPARISON ")
    print("="*70)
    print(f"\nInitial head position: {start}")
    print(f"Request queue: {requests}")
    print(f"Disk tracks: 0-199")

    results = {}

    # FCFS
    sequence = fcfs_disk(requests, start)
    results['FCFS'] = print_schedule("1. FCFS (First Come First Serve)", sequence, start)
    create_ascii_visualization(requests, start, sequence)

    # SSTF
    sequence = sstf_disk(requests, start)
    results['SSTF'] = print_schedule("2. SSTF (Shortest Seek Time First)", sequence, start)
    create_ascii_visualization(requests, start, sequence)

    # SCAN
    sequence = scan_disk(requests, start, direction="up")
    results['SCAN'] = print_schedule("3. SCAN (Elevator) - Going UP first", sequence, start)
    create_ascii_visualization(requests, start, sequence)

    # C-SCAN
    sequence = cscan_disk(requests, start)
    results['C-SCAN'] = print_schedule("4. C-SCAN (Circular SCAN)", sequence, start)
    create_ascii_visualization(requests, start, sequence)

    # LOOK
    sequence = look_disk(requests, start, direction="up")
    results['LOOK'] = print_schedule("5. LOOK - Going UP first", sequence, start)
    create_ascii_visualization(requests, start, sequence)

    # C-LOOK
    sequence = clook_disk(requests, start)
    results['C-LOOK'] = print_schedule("6. C-LOOK", sequence, start)
    create_ascii_visualization(requests, start, sequence)

    # Summary
    print("\n" + "="*70)
    print("SUMMARY: TOTAL HEAD MOVEMENT")
    print("="*70)

    sorted_results = sorted(results.items(), key=lambda x: x[1])
    for i, (algo, movement) in enumerate(sorted_results, 1):
        bar = '#' * (movement // 10)
        print(f"  {i}. {algo:<10}: {movement:>4} tracks  {bar}")

    best = sorted_results[0][0]
    worst = sorted_results[-1][0]
    improvement = (results[worst] - results[best]) / results[worst] * 100

    print(f"\n  Best: {best}")
    print(f"  {best} is {improvement:.1f}% better than {worst}")


# =================================================================
# MINI EXERCISES
# =================================================================

"""
EXERCISES - Deepen your understanding!

1. STARVATION IN SSTF
   Create a request sequence where some track never gets served
   because closer requests keep arriving.

2. WORST CASE FOR FCFS
   What's the worst possible request sequence for FCFS?
   (Hint: maximize head movement with alternating requests)

3. IMPLEMENT N-STEP-SCAN
   Only consider the first N requests, serve them, then take next N.
   This prevents new requests from indefinitely delaying older ones.

4. IMPLEMENT FSCAN (Freeze SCAN)
   Use two queues. Serve requests from queue 1 while new requests
   go to queue 2. When queue 1 is empty, swap queues.

5. REAL WORLD ANALYSIS
   Modern SSDs don't have seek time! How does this change which
   algorithm is best? (Spoiler: FCFS becomes reasonable again)

6. DEADLINE SCHEDULING (BONUS)
   Add deadlines to requests. Serve requests before their deadline
   while still minimizing seek time. This is how real disk schedulers
   work (Linux CFQ, deadline schedulers).
"""


# =================================================================
# INTERACTIVE MODE
# =================================================================

def interactive_mode():
    """Let user input their own requests and see results."""
    print("\n" + "="*70)
    print("INTERACTIVE MODE")
    print("="*70)

    try:
        start = int(input("  Enter starting position (0-199): "))
        req_str = input("  Enter requests (comma-separated, e.g., 82,170,43): ")
        requests = [int(x.strip()) for x in req_str.split(',')]

        print(f"\n  Running all algorithms on your input...")

        algorithms = [
            ("FCFS", fcfs_disk(requests, start)),
            ("SSTF", sstf_disk(requests, start)),
            ("SCAN", scan_disk(requests, start, "up")),
            ("C-SCAN", cscan_disk(requests, start)),
            ("LOOK", look_disk(requests, start, "up")),
            ("C-LOOK", clook_disk(requests, start)),
        ]

        for name, sequence in algorithms:
            movement = calculate_total_movement(sequence, start)
            print(f"  {name:<10}: {movement:>4} tracks - {sequence}")

    except (ValueError, KeyboardInterrupt):
        print("  Invalid input or cancelled.")


if __name__ == "__main__":
    compare_algorithms()

    print("\n\n" + "="*70)
    print("CHALLENGES FOR YOU:")
    print("="*70)
    print("""
1. Try different request sequences - when does SSTF beat SCAN?
2. Implement the N-STEP-SCAN variation
3. Add request arrival times and simulate a real disk queue
4. Create the WORST case input for each algorithm
5. Research: How do modern SSDs change disk scheduling?

To try your own inputs:
  - Modify the 'requests' list at the top of compare_algorithms()
  - Or uncomment the line below to enter interactive mode

Run: python challenge_04_disk_scheduling.py
""")

    # Uncomment to enable interactive mode:
    # interactive_mode()
