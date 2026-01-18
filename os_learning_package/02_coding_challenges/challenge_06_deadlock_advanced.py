"""
=================================================================
CODING CHALLENGE 6: Advanced Deadlock Topics
=================================================================

Deep dive into deadlock: detection, prevention, recovery, and
the often-confused cousin - livelock!

Topics covered:
1. Resource Allocation Graph (RAG) - visualize and detect deadlocks
2. Livelock - when processes aren't blocked but make no progress
3. Deadlock Detection Algorithms
4. Deadlock Recovery Strategies

Run this file: python challenge_06_deadlock_advanced.py
=================================================================
"""

import threading
import time
import random
from typing import Dict, List, Set, Tuple, Optional
from dataclasses import dataclass, field
from collections import defaultdict
from enum import Enum


# =================================================================
# PART 1: RESOURCE ALLOCATION GRAPH (RAG)
# =================================================================

print("="*70)
print("PART 1: RESOURCE ALLOCATION GRAPH (RAG)")
print("="*70)

print("""
THEORY: Resource Allocation Graph
----------------------------------
A RAG is a directed graph used to describe resource allocation state:

- Two types of nodes:
  * Process nodes (circles): P1, P2, P3...
  * Resource nodes (squares): R1, R2, R3...

- Two types of edges:
  * Request edge: P -> R (process is WAITING for resource)
  * Assignment edge: R -> P (resource is HELD by process)

For SINGLE-INSTANCE resources:
  Cycle in RAG => DEADLOCK (guaranteed!)

For MULTI-INSTANCE resources:
  Cycle in RAG => POSSIBLE deadlock (need further analysis)
""")


class EdgeType(Enum):
    REQUEST = "request"      # Process -> Resource (waiting)
    ASSIGNMENT = "assign"    # Resource -> Process (holding)


@dataclass
class Resource:
    """A resource type with one or more instances."""
    name: str
    total_instances: int
    available_instances: int = field(default=0)
    held_by: Dict[str, int] = field(default_factory=dict)  # process -> count

    def __post_init__(self):
        self.available_instances = self.total_instances


class ResourceAllocationGraph:
    """
    A Resource Allocation Graph implementation.

    Supports:
    - Adding processes and resources
    - Request edges (process waiting for resource)
    - Assignment edges (process holding resource)
    - Cycle detection
    - ASCII visualization
    """

    def __init__(self):
        self.processes: Set[str] = set()
        self.resources: Dict[str, Resource] = {}
        self.request_edges: Dict[str, Set[str]] = defaultdict(set)  # process -> resources requested
        self.assignment_edges: Dict[str, Set[str]] = defaultdict(set)  # process -> resources held

    def add_process(self, name: str) -> None:
        """Add a process node."""
        self.processes.add(name)

    def add_resource(self, name: str, instances: int = 1) -> None:
        """Add a resource node with given number of instances."""
        self.resources[name] = Resource(name, instances)

    def request_resource(self, process: str, resource: str) -> bool:
        """
        Process requests a resource.
        If available, allocates it (assignment edge).
        If not available, adds request edge (process waits).
        Returns True if resource was allocated, False if process must wait.
        """
        if process not in self.processes:
            self.add_process(process)
        if resource not in self.resources:
            raise ValueError(f"Resource {resource} does not exist")

        res = self.resources[resource]

        if res.available_instances > 0:
            # Resource available - allocate it
            res.available_instances -= 1
            res.held_by[process] = res.held_by.get(process, 0) + 1
            self.assignment_edges[process].add(resource)
            # Remove any request edge if it exists
            self.request_edges[process].discard(resource)
            return True
        else:
            # Resource not available - add request edge (process waits)
            self.request_edges[process].add(resource)
            return False

    def release_resource(self, process: str, resource: str) -> None:
        """Process releases a resource."""
        if resource not in self.resources:
            return

        res = self.resources[resource]

        if process in res.held_by and res.held_by[process] > 0:
            res.held_by[process] -= 1
            res.available_instances += 1

            if res.held_by[process] == 0:
                del res.held_by[process]
                self.assignment_edges[process].discard(resource)

    def force_request_edge(self, process: str, resource: str) -> None:
        """Force a request edge (for demonstration purposes)."""
        if process not in self.processes:
            self.add_process(process)
        self.request_edges[process].add(resource)

    def force_assignment_edge(self, process: str, resource: str) -> None:
        """Force an assignment edge (for demonstration purposes)."""
        if process not in self.processes:
            self.add_process(process)
        self.assignment_edges[process].add(resource)
        res = self.resources[resource]
        res.held_by[process] = res.held_by.get(process, 0) + 1
        res.available_instances = max(0, res.available_instances - 1)

    def detect_cycle_single_instance(self) -> Tuple[bool, List[str]]:
        """
        Detect cycle in RAG for single-instance resources.
        Uses DFS-based cycle detection.

        Returns (has_cycle, cycle_path)
        """
        # Build adjacency list for the wait-for graph
        # Edge P1 -> P2 exists if P1 is waiting for a resource held by P2

        wait_for: Dict[str, Set[str]] = defaultdict(set)

        for process, requested_resources in self.request_edges.items():
            for resource in requested_resources:
                # Who holds this resource?
                res = self.resources[resource]
                for holder in res.held_by:
                    if holder != process:
                        wait_for[process].add(holder)

        # DFS to detect cycle
        WHITE, GRAY, BLACK = 0, 1, 2
        color = {p: WHITE for p in self.processes}
        parent = {p: None for p in self.processes}
        cycle_path = []

        def dfs(node: str) -> bool:
            color[node] = GRAY

            for neighbor in wait_for[node]:
                if color[neighbor] == GRAY:
                    # Found a cycle! Reconstruct path
                    cycle_path.append(neighbor)
                    current = node
                    while current != neighbor:
                        cycle_path.append(current)
                        current = parent[current]
                    cycle_path.append(neighbor)
                    cycle_path.reverse()
                    return True
                elif color[neighbor] == WHITE:
                    parent[neighbor] = node
                    if dfs(neighbor):
                        return True

            color[node] = BLACK
            return False

        for process in self.processes:
            if color[process] == WHITE:
                if dfs(process):
                    return True, cycle_path

        return False, []

    def detect_deadlock_multi_instance(self) -> Tuple[bool, Set[str]]:
        """
        Detect deadlock for multi-instance resources.
        Uses a Banker's-like algorithm.

        Returns (has_deadlock, deadlocked_processes)
        """
        # Work = available resources
        work = {r: res.available_instances for r, res in self.resources.items()}

        # Finish = which processes can complete
        finish = {p: False for p in self.processes}

        # Allocation = what each process holds
        allocation = {p: {} for p in self.processes}
        for p in self.processes:
            for r in self.assignment_edges[p]:
                res = self.resources[r]
                allocation[p][r] = res.held_by.get(p, 0)

        # Request = what each process is waiting for
        request = {p: {} for p in self.processes}
        for p, resources in self.request_edges.items():
            for r in resources:
                request[p][r] = request[p].get(r, 0) + 1

        # Find a safe sequence
        changed = True
        while changed:
            changed = False
            for p in self.processes:
                if not finish[p]:
                    # Can this process complete?
                    can_complete = True
                    for r, needed in request[p].items():
                        if work.get(r, 0) < needed:
                            can_complete = False
                            break

                    if can_complete:
                        # Process can complete - release its resources
                        finish[p] = True
                        changed = True
                        for r, held in allocation[p].items():
                            work[r] = work.get(r, 0) + held

        # Processes that couldn't finish are deadlocked
        deadlocked = {p for p, done in finish.items() if not done}
        return len(deadlocked) > 0, deadlocked

    def visualize_ascii(self) -> str:
        """
        Generate ASCII art visualization of the RAG.

        Legend:
        - (P1) = Process node
        - [R1] = Resource node
        - ---> = Request edge (process waiting for resource)
        - <=== = Assignment edge (process holds resource)
        """
        lines = []
        lines.append("\n  RESOURCE ALLOCATION GRAPH")
        lines.append("  " + "="*50)
        lines.append("")
        lines.append("  Legend:")
        lines.append("    (Px) = Process    [Rx] = Resource")
        lines.append("    ---> = Requests   <=== = Holds")
        lines.append("")

        # Show resources with their instance counts
        lines.append("  Resources:")
        for r_name, res in sorted(self.resources.items()):
            holders = ", ".join(f"{p}:{c}" for p, c in res.held_by.items()) if res.held_by else "none"
            lines.append(f"    [{r_name}] instances: {res.total_instances}, "
                        f"available: {res.available_instances}, held by: {holders}")
        lines.append("")

        # Show processes
        lines.append("  Processes:")
        for p in sorted(self.processes):
            lines.append(f"    ({p})")

            # Show what this process holds
            for r in sorted(self.assignment_edges[p]):
                res = self.resources[r]
                count = res.held_by.get(p, 0)
                lines.append(f"      [{r}] ==={count}==> ({p})  (holds {count} instance(s))")

            # Show what this process is waiting for
            for r in sorted(self.request_edges[p]):
                lines.append(f"      ({p}) ---> [{r}]  (waiting)")

        lines.append("")

        # Visual diagram
        lines.append("  Visual Diagram:")
        lines.append("  " + "-"*50)

        # Create a simple visual
        for p in sorted(self.processes):
            p_str = f"({p})"

            # Assignments (incoming to process)
            for r in sorted(self.assignment_edges[p]):
                lines.append(f"    [{r}] ===> {p_str}")

            # Requests (outgoing from process)
            for r in sorted(self.request_edges[p]):
                lines.append(f"    {p_str} ---> [{r}]")

        lines.append("")
        return "\n".join(lines)


def demonstrate_rag_safe_state():
    """Show a RAG with no cycle - safe state."""
    print("\n" + "-"*50)
    print("EXAMPLE 1: Safe State (No Cycle)")
    print("-"*50)

    rag = ResourceAllocationGraph()

    # Add resources (single instance each)
    rag.add_resource("R1", 1)
    rag.add_resource("R2", 1)

    # Add processes
    rag.add_process("P1")
    rag.add_process("P2")

    # P1 holds R1
    rag.force_assignment_edge("P1", "R1")

    # P2 holds R2
    rag.force_assignment_edge("P2", "R2")

    # P1 requests R2 (will wait, but P2 can release it)
    rag.force_request_edge("P1", "R2")

    print(rag.visualize_ascii())

    has_cycle, cycle = rag.detect_cycle_single_instance()
    print(f"  Cycle detected: {has_cycle}")
    if has_cycle:
        print(f"  Cycle: {' -> '.join(cycle)}")
    else:
        print("  This is a SAFE state - no deadlock!")
        print("  P2 can finish, release R2, then P1 can proceed.")
    print()


def demonstrate_rag_deadlock():
    """Show a RAG with cycle - deadlock!"""
    print("\n" + "-"*50)
    print("EXAMPLE 2: Deadlock State (Cycle)")
    print("-"*50)

    rag = ResourceAllocationGraph()

    # Add resources (single instance each)
    rag.add_resource("R1", 1)
    rag.add_resource("R2", 1)

    # Add processes
    rag.add_process("P1")
    rag.add_process("P2")

    # P1 holds R1, requests R2
    rag.force_assignment_edge("P1", "R1")
    rag.force_request_edge("P1", "R2")

    # P2 holds R2, requests R1
    rag.force_assignment_edge("P2", "R2")
    rag.force_request_edge("P2", "R1")

    print(rag.visualize_ascii())

    has_cycle, cycle = rag.detect_cycle_single_instance()
    print(f"  Cycle detected: {has_cycle}")
    if has_cycle:
        print(f"  Cycle path: {' -> '.join(cycle)}")
        print("\n  DEADLOCK! P1 waits for P2, P2 waits for P1.")
        print("""
  ASCII Visualization of the Deadlock:

       +------+          +------+
       |  R1  |          |  R2  |
       +------+          +------+
          |                 |
          | held by         | held by
          v                 v
       +------+          +------+
       |  P1  |--------->|  P2  |
       +------+  waits   +------+
          ^      for        |
          |                 |
          +-----------------+
               waits for

  Classic circular wait!
""")


def demonstrate_rag_multi_instance():
    """Show a RAG with cycle but multi-instance resources."""
    print("\n" + "-"*50)
    print("EXAMPLE 3: Multi-Instance Resources (Cycle != Deadlock)")
    print("-"*50)

    rag = ResourceAllocationGraph()

    # Add resources with MULTIPLE instances
    rag.add_resource("R1", 2)  # 2 instances
    rag.add_resource("R2", 2)  # 2 instances

    # Add processes
    rag.add_process("P1")
    rag.add_process("P2")
    rag.add_process("P3")

    # P1 holds one R1
    rag.force_assignment_edge("P1", "R1")

    # P2 holds one R1 and one R2
    rag.force_assignment_edge("P2", "R1")
    rag.force_assignment_edge("P2", "R2")

    # P3 holds one R2
    rag.force_assignment_edge("P3", "R2")

    # P1 requests R2
    rag.force_request_edge("P1", "R2")

    # P3 requests R1
    rag.force_request_edge("P3", "R1")

    print(rag.visualize_ascii())

    print("  Wait-for analysis:")
    print("  - P1 waits for R2 (held by P2, P3)")
    print("  - P3 waits for R1 (held by P1, P2)")
    print("  - Looks like a cycle in wait-for graph...")
    print()

    has_deadlock, deadlocked = rag.detect_deadlock_multi_instance()
    print(f"  Deadlock detected: {has_deadlock}")

    if has_deadlock:
        print(f"  Deadlocked processes: {deadlocked}")
    else:
        print("  No deadlock! Here's why:")
        print("  - P2 is not waiting for anything")
        print("  - P2 can complete and release R1 and R2")
        print("  - Then P1 can get R2 and complete")
        print("  - Then P3 can get R1 and complete")
        print("\n  With multi-instance resources, a cycle is NECESSARY")
        print("  but NOT SUFFICIENT for deadlock!")
    print()


# =================================================================
# PART 2: LIVELOCK
# =================================================================

print("\n" + "="*70)
print("PART 2: LIVELOCK")
print("="*70)

print("""
THEORY: Livelock vs Deadlock
-----------------------------
DEADLOCK: Processes are BLOCKED, waiting forever.
LIVELOCK: Processes are ACTIVE, but make no progress!

Classic example: Two people in a hallway
- Person A steps left to let Person B pass
- Person B steps right to let Person A pass
- They're now still blocking each other!
- Both "politely" keep trying, forever...

Key difference:
- Deadlock: Processes do NOTHING (blocked)
- Livelock: Processes do SOMETHING, but it's futile

Real-world examples:
- Network protocols with collision detection
- Polite resource sharing that keeps yielding
- Retry loops without proper backoff
""")


class HallwaySimulation:
    """
    Simulate two people in a hallway trying to pass each other.

    If they keep being "polite" and stepping aside at the same time,
    they'll never pass - this is LIVELOCK!
    """

    def __init__(self):
        self.person_a_position = "LEFT"   # A starts on left side
        self.person_b_position = "RIGHT"  # B starts on right side
        self.lock = threading.Lock()
        self.moves = []
        self.passed = False
        self.max_moves = 50

    def can_pass(self) -> bool:
        """Check if people can pass (are on different sides)."""
        return self.person_a_position != self.person_b_position

    def person_a_polite(self):
        """Person A politely tries to step aside (LIVELOCK version)."""
        move_count = 0
        while not self.passed and move_count < self.max_moves:
            with self.lock:
                if self.can_pass():
                    self.passed = True
                    self.moves.append("A: Passed!")
                    return

                # Politely step to the other side
                if self.person_a_position == "LEFT":
                    self.person_a_position = "RIGHT"
                    self.moves.append("A: Steps RIGHT (being polite)")
                else:
                    self.person_a_position = "LEFT"
                    self.moves.append("A: Steps LEFT (being polite)")

            move_count += 1
            time.sleep(0.01)  # Both move at similar speeds

    def person_b_polite(self):
        """Person B politely tries to step aside (LIVELOCK version)."""
        move_count = 0
        while not self.passed and move_count < self.max_moves:
            with self.lock:
                if self.can_pass():
                    self.passed = True
                    self.moves.append("B: Passed!")
                    return

                # Politely step to the other side
                if self.person_b_position == "LEFT":
                    self.person_b_position = "RIGHT"
                    self.moves.append("B: Steps RIGHT (being polite)")
                else:
                    self.person_b_position = "LEFT"
                    self.moves.append("B: Steps LEFT (being polite)")

            move_count += 1
            time.sleep(0.01)  # Both move at similar speeds

    def person_a_smart(self):
        """Person A with randomized backoff (FIXED version)."""
        move_count = 0
        while not self.passed and move_count < self.max_moves:
            with self.lock:
                if self.can_pass():
                    self.passed = True
                    self.moves.append("A: Passed!")
                    return

                # Randomly decide whether to move
                if random.random() < 0.5:
                    if self.person_a_position == "LEFT":
                        self.person_a_position = "RIGHT"
                        self.moves.append("A: Steps RIGHT")
                    else:
                        self.person_a_position = "LEFT"
                        self.moves.append("A: Steps LEFT")
                else:
                    self.moves.append("A: Waits (random backoff)")

            move_count += 1
            time.sleep(0.01 + random.uniform(0, 0.02))  # Random delay

    def person_b_smart(self):
        """Person B with randomized backoff (FIXED version)."""
        move_count = 0
        while not self.passed and move_count < self.max_moves:
            with self.lock:
                if self.can_pass():
                    self.passed = True
                    self.moves.append("B: Passed!")
                    return

                # Randomly decide whether to move
                if random.random() < 0.5:
                    if self.person_b_position == "LEFT":
                        self.person_b_position = "RIGHT"
                        self.moves.append("B: Steps RIGHT")
                    else:
                        self.person_b_position = "LEFT"
                        self.moves.append("B: Steps LEFT")
                else:
                    self.moves.append("B: Waits (random backoff)")

            move_count += 1
            time.sleep(0.01 + random.uniform(0, 0.02))  # Random delay


def demonstrate_livelock():
    """Demonstrate livelock in the hallway scenario."""
    print("\n" + "-"*50)
    print("LIVELOCK Demonstration: Two People in a Hallway")
    print("-"*50)

    # Livelock version
    print("\n  Version 1: LIVELOCK (both always step aside)")
    print("  " + "-"*45)

    sim = HallwaySimulation()

    t1 = threading.Thread(target=sim.person_a_polite)
    t2 = threading.Thread(target=sim.person_b_polite)

    t1.start()
    t2.start()
    t1.join()
    t2.join()

    print(f"""
  Initial: A on LEFT, B on RIGHT (can pass!)
  But they keep being "polite"...

  First few moves:
""")
    for move in sim.moves[:10]:
        print(f"    {move}")
    print(f"    ... ({len(sim.moves)} total moves)")

    if not sim.passed:
        print("""
  LIVELOCK! They never passed each other!
  Both processes are ACTIVE (stepping back and forth)
  but make NO PROGRESS.

  ASCII Visualization:

  Time 0:  [A]  |  [B]   <- Can pass!
  Time 1:       | [A][B] <- Both stepped right!
  Time 2: [A][B]|        <- Both stepped left!
  Time 3:       | [A][B] <- Both stepped right again!
  ... forever ...
""")

    # Fixed version
    print("\n  Version 2: FIXED (random backoff)")
    print("  " + "-"*45)

    sim2 = HallwaySimulation()

    t3 = threading.Thread(target=sim2.person_a_smart)
    t4 = threading.Thread(target=sim2.person_b_smart)

    t3.start()
    t4.start()
    t3.join()
    t4.join()

    print("\n  Moves:")
    for move in sim2.moves[:15]:
        print(f"    {move}")
    if len(sim2.moves) > 15:
        print(f"    ... ({len(sim2.moves)} total moves)")

    if sim2.passed:
        print("""
  SUCCESS! Random backoff broke the livelock.

  The key insight: RANDOMIZATION breaks symmetry!
  - Each person randomly decides whether to move
  - Eventually, one waits while the other moves
  - Progress is made!
""")


class ResourceLivelockSimulation:
    """
    Simulate livelock with resource acquisition.

    Two processes each need two resources.
    If they detect potential deadlock, they release
    and retry - but if they do it at the same time, LIVELOCK!
    """

    def __init__(self):
        self.resource_a = threading.Lock()
        self.resource_b = threading.Lock()
        self.process_1_done = False
        self.process_2_done = False
        self.iterations = {"P1": 0, "P2": 0}
        self.max_iterations = 20

    def process_1_livelock(self):
        """Process 1 that can cause livelock."""
        for _ in range(self.max_iterations):
            if self.process_1_done:
                return

            self.iterations["P1"] += 1

            # Try to get resource A
            self.resource_a.acquire()
            print("    P1: Got resource A")
            time.sleep(0.01)

            # Try to get resource B
            if self.resource_b.acquire(blocking=False):
                print("    P1: Got resource B - doing work")
                time.sleep(0.01)
                self.resource_b.release()
                self.resource_a.release()
                self.process_1_done = True
                return
            else:
                # Can't get B, release A to avoid deadlock
                print("    P1: Can't get B, releasing A (polite)")
                self.resource_a.release()
                time.sleep(0.01)  # Wait and retry

    def process_2_livelock(self):
        """Process 2 that can cause livelock."""
        for _ in range(self.max_iterations):
            if self.process_2_done:
                return

            self.iterations["P2"] += 1

            # Try to get resource B
            self.resource_b.acquire()
            print("    P2: Got resource B")
            time.sleep(0.01)

            # Try to get resource A
            if self.resource_a.acquire(blocking=False):
                print("    P2: Got resource A - doing work")
                time.sleep(0.01)
                self.resource_a.release()
                self.resource_b.release()
                self.process_2_done = True
                return
            else:
                # Can't get A, release B to avoid deadlock
                print("    P2: Can't get A, releasing B (polite)")
                self.resource_b.release()
                time.sleep(0.01)  # Wait and retry

    def process_1_fixed(self):
        """Process 1 with exponential backoff."""
        backoff = 0.01
        for _ in range(self.max_iterations):
            if self.process_1_done:
                return

            self.iterations["P1"] += 1

            self.resource_a.acquire()
            print("    P1: Got resource A")
            time.sleep(0.01)

            if self.resource_b.acquire(blocking=False):
                print("    P1: Got resource B - doing work")
                time.sleep(0.01)
                self.resource_b.release()
                self.resource_a.release()
                self.process_1_done = True
                return
            else:
                print(f"    P1: Can't get B, backing off {backoff:.3f}s")
                self.resource_a.release()
                # Exponential backoff with randomization
                time.sleep(backoff + random.uniform(0, backoff))
                backoff = min(backoff * 2, 0.1)  # Cap at 100ms

    def process_2_fixed(self):
        """Process 2 with exponential backoff."""
        backoff = 0.01
        for _ in range(self.max_iterations):
            if self.process_2_done:
                return

            self.iterations["P2"] += 1

            self.resource_b.acquire()
            print("    P2: Got resource B")
            time.sleep(0.01)

            if self.resource_a.acquire(blocking=False):
                print("    P2: Got resource A - doing work")
                time.sleep(0.01)
                self.resource_a.release()
                self.resource_b.release()
                self.process_2_done = True
                return
            else:
                print(f"    P2: Can't get A, backing off {backoff:.3f}s")
                self.resource_b.release()
                # Exponential backoff with randomization
                time.sleep(backoff + random.uniform(0, backoff))
                backoff = min(backoff * 2, 0.1)


def demonstrate_resource_livelock():
    """Demonstrate livelock with resource acquisition."""
    print("\n" + "-"*50)
    print("LIVELOCK with Resource Acquisition")
    print("-"*50)

    print("""
  Scenario: P1 needs A then B, P2 needs B then A
  To avoid deadlock, they release and retry if blocked.
  But if they retry at the same time... LIVELOCK!
""")

    # Livelock version
    print("  Version 1: LIVELOCK (synchronized release/retry)")
    print("  " + "-"*45)

    sim = ResourceLivelockSimulation()

    t1 = threading.Thread(target=sim.process_1_livelock)
    t2 = threading.Thread(target=sim.process_2_livelock)

    t1.start()
    t2.start()
    t1.join()
    t2.join()

    print(f"""
  Results:
  - P1 iterations: {sim.iterations['P1']}
  - P2 iterations: {sim.iterations['P2']}
  - P1 completed: {sim.process_1_done}
  - P2 completed: {sim.process_2_done}
""")

    if not (sim.process_1_done and sim.process_2_done):
        print("  LIVELOCK occurred! Processes kept releasing and retrying.")

    # Fixed version
    print("\n  Version 2: FIXED (exponential backoff)")
    print("  " + "-"*45)

    sim2 = ResourceLivelockSimulation()

    t3 = threading.Thread(target=sim2.process_1_fixed)
    t4 = threading.Thread(target=sim2.process_2_fixed)

    t3.start()
    t4.start()
    t3.join()
    t4.join()

    print(f"""
  Results:
  - P1 iterations: {sim2.iterations['P1']}
  - P2 iterations: {sim2.iterations['P2']}
  - P1 completed: {sim2.process_1_done}
  - P2 completed: {sim2.process_2_done}
""")

    if sim2.process_1_done and sim2.process_2_done:
        print("  SUCCESS! Exponential backoff broke the livelock.")
        print("""
  Key techniques to prevent livelock:
  1. Random delays (break synchronization)
  2. Exponential backoff (progressively longer waits)
  3. Priority/ordering (one process always goes first)
  4. Token-based coordination (only token holder acts)
""")


# =================================================================
# PART 3: DEADLOCK DETECTION ALGORITHMS
# =================================================================

print("\n" + "="*70)
print("PART 3: DEADLOCK DETECTION ALGORITHMS")
print("="*70)

print("""
THEORY: Deadlock Detection
---------------------------
Instead of preventing deadlock, let it happen and then DETECT it!

Two approaches:
1. Single-instance resources: Cycle detection in RAG
2. Multi-instance resources: Banker's-style algorithm

When to run detection?
- Periodically (every N minutes)
- When resource request fails
- When CPU utilization drops significantly
""")


class DeadlockDetector:
    """
    A comprehensive deadlock detection system.

    Maintains state of:
    - Available resources
    - Currently allocated resources
    - Outstanding requests
    """

    def __init__(self):
        self.resources: Dict[str, int] = {}  # resource -> total instances
        self.available: Dict[str, int] = {}   # resource -> available instances
        self.allocation: Dict[str, Dict[str, int]] = {}  # process -> {resource -> held}
        self.request: Dict[str, Dict[str, int]] = {}     # process -> {resource -> requested}
        self.processes: Set[str] = set()

    def add_resource(self, name: str, instances: int) -> None:
        """Add a resource type."""
        self.resources[name] = instances
        self.available[name] = instances

    def add_process(self, name: str) -> None:
        """Add a process."""
        self.processes.add(name)
        self.allocation[name] = {}
        self.request[name] = {}

    def allocate(self, process: str, resource: str, count: int = 1) -> None:
        """Allocate resource instances to a process."""
        if self.available[resource] >= count:
            self.available[resource] -= count
            self.allocation[process][resource] = self.allocation[process].get(resource, 0) + count

    def make_request(self, process: str, resource: str, count: int = 1) -> None:
        """Process requests resource instances."""
        self.request[process][resource] = self.request[process].get(resource, 0) + count

    def detect_single_instance(self) -> Tuple[bool, List[str], str]:
        """
        Detect deadlock for single-instance resources.
        Uses wait-for graph cycle detection.

        Returns: (is_deadlocked, deadlocked_processes, explanation)
        """
        # Build wait-for graph
        wait_for: Dict[str, Set[str]] = defaultdict(set)

        for p, requests in self.request.items():
            for r, count in requests.items():
                if count > 0:
                    # Who holds this resource?
                    for holder, held in self.allocation.items():
                        if r in held and held[r] > 0 and holder != p:
                            wait_for[p].add(holder)

        # DFS cycle detection
        WHITE, GRAY, BLACK = 0, 1, 2
        color = {p: WHITE for p in self.processes}
        parent = {p: None for p in self.processes}

        def dfs(node: str, path: List[str]) -> Optional[List[str]]:
            color[node] = GRAY
            path.append(node)

            for neighbor in wait_for[node]:
                if color[neighbor] == GRAY:
                    # Found cycle
                    cycle_start = path.index(neighbor)
                    return path[cycle_start:] + [neighbor]
                elif color[neighbor] == WHITE:
                    result = dfs(neighbor, path)
                    if result:
                        return result

            path.pop()
            color[node] = BLACK
            return None

        for p in self.processes:
            if color[p] == WHITE:
                cycle = dfs(p, [])
                if cycle:
                    explanation = f"Cycle in wait-for graph: {' -> '.join(cycle)}"
                    return True, list(set(cycle[:-1])), explanation

        return False, [], "No cycle found in wait-for graph"

    def detect_multi_instance(self) -> Tuple[bool, Set[str], str]:
        """
        Detect deadlock for multi-instance resources.
        Uses Banker's algorithm style analysis.

        Returns: (is_deadlocked, deadlocked_processes, explanation)
        """
        # Initialize work = available
        work = dict(self.available)

        # Initialize finish = False for all
        finish = {p: False for p in self.processes}

        # Find processes that can complete
        steps = []
        changed = True
        while changed:
            changed = False
            for p in self.processes:
                if not finish[p]:
                    # Check if Request[p] <= Work
                    can_proceed = True
                    for r, needed in self.request[p].items():
                        if work.get(r, 0) < needed:
                            can_proceed = False
                            break

                    if can_proceed:
                        # Process can complete
                        finish[p] = True
                        changed = True
                        steps.append(f"  {p} can complete")

                        # Release its resources
                        for r, held in self.allocation[p].items():
                            work[r] = work.get(r, 0) + held
                            steps.append(f"    Releases {r}: {held} (now {work[r]} available)")

        deadlocked = {p for p, done in finish.items() if not done}

        explanation = "\n".join(steps) if steps else "No process could complete"

        if deadlocked:
            explanation += f"\n  DEADLOCKED: {deadlocked}"

        return len(deadlocked) > 0, deadlocked, explanation

    def visualize_state(self) -> str:
        """Generate ASCII visualization of current state."""
        lines = []
        lines.append("\n  SYSTEM STATE")
        lines.append("  " + "="*50)

        # Resources
        lines.append("\n  Resources (Total / Available):")
        for r in sorted(self.resources.keys()):
            lines.append(f"    {r}: {self.resources[r]} / {self.available[r]}")

        # Allocation matrix
        lines.append("\n  Allocation Matrix (what each process HOLDS):")
        resources_list = sorted(self.resources.keys())
        header = "         " + "  ".join(f"{r:>4}" for r in resources_list)
        lines.append(header)
        for p in sorted(self.processes):
            row = f"    {p}:  "
            row += "  ".join(f"{self.allocation[p].get(r, 0):>4}" for r in resources_list)
            lines.append(row)

        # Request matrix
        lines.append("\n  Request Matrix (what each process NEEDS):")
        lines.append(header)
        for p in sorted(self.processes):
            row = f"    {p}:  "
            row += "  ".join(f"{self.request[p].get(r, 0):>4}" for r in resources_list)
            lines.append(row)

        lines.append("")
        return "\n".join(lines)


def demonstrate_detection_single():
    """Demonstrate deadlock detection for single-instance resources."""
    print("\n" + "-"*50)
    print("Deadlock Detection: Single Instance Resources")
    print("-"*50)

    detector = DeadlockDetector()

    # Setup
    detector.add_resource("Printer", 1)
    detector.add_resource("Scanner", 1)
    detector.add_resource("Tape", 1)

    detector.add_process("P1")
    detector.add_process("P2")
    detector.add_process("P3")

    # Create a deadlock scenario
    # P1 holds Printer, requests Scanner
    detector.allocate("P1", "Printer", 1)
    detector.make_request("P1", "Scanner", 1)

    # P2 holds Scanner, requests Tape
    detector.allocate("P2", "Scanner", 1)
    detector.make_request("P2", "Tape", 1)

    # P3 holds Tape, requests Printer
    detector.allocate("P3", "Tape", 1)
    detector.make_request("P3", "Printer", 1)

    print(detector.visualize_state())

    print("  Running detection algorithm...")
    is_dead, procs, explanation = detector.detect_single_instance()

    print(f"""
  Result: {'DEADLOCK DETECTED' if is_dead else 'No deadlock'}
  {explanation}

  Visualization:

    [Printer] ===> (P1) ---> [Scanner]
                               ||
                               \\/
    [Tape] <--- (P3) <=== [  ] (P2) ===> [Scanner]
       \\
        \\---> [Tape] <=== (P2)

  Wait-for graph:
    P1 --> P2 --> P3 --> P1  (CYCLE!)
""")


def demonstrate_detection_multi():
    """Demonstrate deadlock detection for multi-instance resources."""
    print("\n" + "-"*50)
    print("Deadlock Detection: Multi Instance Resources")
    print("-"*50)

    # Example 1: Deadlock
    print("\n  Example 1: DEADLOCK scenario")
    print("  " + "-"*40)

    detector = DeadlockDetector()

    detector.add_resource("A", 7)
    detector.add_resource("B", 2)
    detector.add_resource("C", 6)

    detector.add_process("P0")
    detector.add_process("P1")
    detector.add_process("P2")
    detector.add_process("P3")
    detector.add_process("P4")

    # Allocations
    detector.allocate("P0", "A", 0)
    detector.allocate("P0", "B", 1)
    detector.allocate("P0", "C", 0)

    detector.allocate("P1", "A", 2)
    detector.allocate("P1", "B", 0)
    detector.allocate("P1", "C", 0)

    detector.allocate("P2", "A", 3)
    detector.allocate("P2", "B", 0)
    detector.allocate("P2", "C", 3)

    detector.allocate("P3", "A", 2)
    detector.allocate("P3", "B", 1)
    detector.allocate("P3", "C", 1)

    detector.allocate("P4", "A", 0)
    detector.allocate("P4", "B", 0)
    detector.allocate("P4", "C", 2)

    # Requests
    detector.make_request("P0", "A", 0)
    detector.make_request("P0", "B", 0)
    detector.make_request("P0", "C", 0)

    detector.make_request("P1", "A", 2)
    detector.make_request("P1", "B", 0)
    detector.make_request("P1", "C", 2)

    detector.make_request("P2", "A", 0)
    detector.make_request("P2", "B", 0)
    detector.make_request("P2", "C", 0)

    detector.make_request("P3", "A", 1)
    detector.make_request("P3", "B", 0)
    detector.make_request("P3", "C", 0)

    detector.make_request("P4", "A", 0)
    detector.make_request("P4", "B", 0)
    detector.make_request("P4", "C", 2)

    print(detector.visualize_state())

    is_dead, procs, explanation = detector.detect_multi_instance()

    print("  Detection steps:")
    print(explanation)
    print(f"\n  Result: {'DEADLOCK' if is_dead else 'No deadlock'}")
    if is_dead:
        print(f"  Deadlocked processes: {procs}")

    # Example 2: No deadlock
    print("\n\n  Example 2: NO DEADLOCK scenario")
    print("  " + "-"*40)

    detector2 = DeadlockDetector()

    detector2.add_resource("A", 7)
    detector2.add_resource("B", 2)

    detector2.add_process("P0")
    detector2.add_process("P1")
    detector2.add_process("P2")

    # Allocations
    detector2.allocate("P0", "A", 2)
    detector2.allocate("P0", "B", 1)

    detector2.allocate("P1", "A", 2)
    detector2.allocate("P1", "B", 0)

    detector2.allocate("P2", "A", 3)
    detector2.allocate("P2", "B", 1)

    # Requests (modest requests that can be satisfied)
    detector2.make_request("P0", "A", 0)
    detector2.make_request("P0", "B", 0)

    detector2.make_request("P1", "A", 0)
    detector2.make_request("P1", "B", 0)

    detector2.make_request("P2", "A", 0)
    detector2.make_request("P2", "B", 0)

    print(detector2.visualize_state())

    is_dead2, procs2, explanation2 = detector2.detect_multi_instance()

    print("  Detection steps:")
    print(explanation2)
    print(f"\n  Result: {'DEADLOCK' if is_dead2 else 'No deadlock'}")


# =================================================================
# PART 4: DEADLOCK RECOVERY
# =================================================================

print("\n" + "="*70)
print("PART 4: DEADLOCK RECOVERY")
print("="*70)

print("""
THEORY: Deadlock Recovery
--------------------------
Once a deadlock is detected, how do we recover?

Three main approaches:

1. PROCESS TERMINATION
   - Abort all deadlocked processes (drastic!)
   - Abort one at a time until deadlock broken
   - Which to abort? Consider:
     * Priority (kill low priority first)
     * How long it has run (kill newest/oldest?)
     * Resources used (kill one using most)
     * Resources needed to complete
     * Is it interactive or batch?

2. RESOURCE PREEMPTION
   - Forcibly take resources from some processes
   - Give them to others to break the deadlock
   - Challenges:
     * Selecting a victim
     * Rollback (how far back?)
     * Starvation (same victim repeatedly?)

3. ROLLBACK
   - Checkpoint processes periodically
   - Roll back to a checkpoint before the deadlock
   - Expensive in terms of storage and overhead
""")


@dataclass
class Process:
    """Represents a process for recovery decisions."""
    name: str
    priority: int  # Higher = more important
    runtime: float  # Seconds running
    resources_held: Dict[str, int] = field(default_factory=dict)
    resources_needed: Dict[str, int] = field(default_factory=dict)
    is_interactive: bool = False
    checkpoints: List[float] = field(default_factory=list)  # Timestamps

    def total_resources_held(self) -> int:
        return sum(self.resources_held.values())

    def total_resources_needed(self) -> int:
        return sum(self.resources_needed.values())


class DeadlockRecovery:
    """
    Implements various deadlock recovery strategies.
    """

    def __init__(self):
        self.processes: Dict[str, Process] = {}
        self.termination_order: List[str] = []
        self.preemption_order: List[Tuple[str, str]] = []  # (process, resource)

    def add_process(self, process: Process) -> None:
        """Add a process to the system."""
        self.processes[process.name] = process

    def calculate_termination_cost(self, process: Process) -> float:
        """
        Calculate the "cost" of terminating a process.
        Lower cost = better victim candidate.
        """
        # Factors (weights can be adjusted)
        priority_weight = 10.0
        runtime_weight = 1.0
        resources_weight = 0.5
        interactive_penalty = 100.0

        cost = 0.0

        # Higher priority = higher cost to terminate
        cost += process.priority * priority_weight

        # More runtime = higher cost (more work lost)
        cost += process.runtime * runtime_weight

        # More resources held = lower cost (releases more)
        cost -= process.total_resources_held() * resources_weight

        # Interactive processes are costly to terminate
        if process.is_interactive:
            cost += interactive_penalty

        return cost

    def select_victim_termination(self, deadlocked: Set[str]) -> Optional[str]:
        """
        Select which process to terminate.
        Returns the process with lowest termination cost.
        """
        candidates = [self.processes[p] for p in deadlocked if p in self.processes]

        if not candidates:
            return None

        # Sort by cost (ascending) - kill the cheapest first
        candidates.sort(key=lambda p: self.calculate_termination_cost(p))

        return candidates[0].name

    def terminate_process(self, name: str) -> Dict[str, int]:
        """
        Terminate a process and release its resources.
        Returns the resources freed.
        """
        if name not in self.processes:
            return {}

        process = self.processes[name]
        freed = dict(process.resources_held)

        self.termination_order.append(name)
        del self.processes[name]

        return freed

    def select_victim_preemption(self, deadlocked: Set[str],
                                  needed_resource: str) -> Optional[str]:
        """
        Select which process to preempt a resource from.
        """
        # Find processes holding the needed resource
        holders = []
        for name in deadlocked:
            if name in self.processes:
                proc = self.processes[name]
                if needed_resource in proc.resources_held and \
                   proc.resources_held[needed_resource] > 0:
                    holders.append(proc)

        if not holders:
            return None

        # Select one with lowest cost
        holders.sort(key=lambda p: self.calculate_termination_cost(p))
        return holders[0].name

    def preempt_resource(self, process_name: str, resource: str) -> bool:
        """
        Preempt a resource from a process.
        The process will need to re-acquire it later (rollback).
        """
        if process_name not in self.processes:
            return False

        proc = self.processes[process_name]
        if resource not in proc.resources_held or proc.resources_held[resource] == 0:
            return False

        proc.resources_held[resource] -= 1
        proc.resources_needed[resource] = proc.resources_needed.get(resource, 0) + 1

        self.preemption_order.append((process_name, resource))
        return True

    def rollback_process(self, name: str) -> Optional[float]:
        """
        Rollback a process to its most recent checkpoint.
        Returns the checkpoint timestamp, or None if no checkpoints.
        """
        if name not in self.processes:
            return None

        proc = self.processes[name]
        if not proc.checkpoints:
            return None

        # Rollback to most recent checkpoint
        checkpoint_time = proc.checkpoints[-1]

        # In a real system, this would restore process state
        # Here we just indicate the rollback point
        return checkpoint_time

    def visualize_recovery_analysis(self, deadlocked: Set[str]) -> str:
        """Generate analysis of recovery options."""
        lines = []
        lines.append("\n  DEADLOCK RECOVERY ANALYSIS")
        lines.append("  " + "="*50)

        lines.append("\n  Deadlocked Processes and their Termination Costs:")
        lines.append("  " + "-"*50)

        for name in sorted(deadlocked):
            if name in self.processes:
                proc = self.processes[name]
                cost = self.calculate_termination_cost(proc)
                lines.append(f"""
    {proc.name}:
      Priority: {proc.priority}
      Runtime: {proc.runtime:.1f}s
      Resources held: {proc.resources_held}
      Resources needed: {proc.resources_needed}
      Interactive: {proc.is_interactive}
      Checkpoints: {len(proc.checkpoints)}
      TERMINATION COST: {cost:.1f}
""")

        # Recommendation
        victim = self.select_victim_termination(deadlocked)
        if victim:
            lines.append(f"  RECOMMENDATION: Terminate {victim} (lowest cost)")

        lines.append("")
        return "\n".join(lines)


def demonstrate_recovery():
    """Demonstrate deadlock recovery strategies."""
    print("\n" + "-"*50)
    print("Deadlock Recovery Demonstration")
    print("-"*50)

    recovery = DeadlockRecovery()

    # Create some processes involved in a deadlock
    p1 = Process(
        name="P1",
        priority=5,
        runtime=120.0,  # Running for 2 minutes
        resources_held={"Printer": 1, "Scanner": 0},
        resources_needed={"Printer": 0, "Scanner": 1},
        is_interactive=True,
        checkpoints=[30.0, 60.0, 90.0]
    )

    p2 = Process(
        name="P2",
        priority=3,
        runtime=30.0,  # Running for 30 seconds
        resources_held={"Scanner": 1, "Tape": 1},
        resources_needed={"Scanner": 0, "Printer": 1},
        is_interactive=False,
        checkpoints=[10.0, 20.0]
    )

    p3 = Process(
        name="P3",
        priority=8,  # High priority
        runtime=60.0,
        resources_held={"Tape": 0},
        resources_needed={"Tape": 1},
        is_interactive=False,
        checkpoints=[]
    )

    p4 = Process(
        name="P4",
        priority=1,  # Low priority
        runtime=5.0,  # Just started
        resources_held={"Memory": 10},
        resources_needed={"Memory": 0, "Printer": 1},
        is_interactive=False,
        checkpoints=[]
    )

    recovery.add_process(p1)
    recovery.add_process(p2)
    recovery.add_process(p3)
    recovery.add_process(p4)

    deadlocked = {"P1", "P2", "P3", "P4"}

    print(recovery.visualize_recovery_analysis(deadlocked))

    print("\n  Recovery Strategies:")
    print("  " + "="*50)

    print("""
  STRATEGY 1: Process Termination (One at a time)
  ------------------------------------------------
""")

    # Simulate termination one at a time
    remaining = set(deadlocked)
    freed_total = {}

    while remaining:
        victim = recovery.select_victim_termination(remaining)
        if not victim:
            break

        freed = recovery.terminate_process(victim)
        remaining.remove(victim)

        for r, count in freed.items():
            freed_total[r] = freed_total.get(r, 0) + count

        print(f"    Terminate {victim}: freed {freed}")
        print(f"    Remaining deadlocked: {remaining if remaining else 'none'}")

        # In reality, we'd check if deadlock is broken after each termination
        # For demo, we'll stop after first termination
        print("    (Checking if deadlock is broken...)")
        break

    print(f"""
  STRATEGY 2: Resource Preemption
  ------------------------------------------------
  Instead of killing processes, forcibly take resources.

  Example: If P1 needs Scanner (held by P2):
    - Preempt Scanner from P2
    - P2 must rollback and re-request later
    - P1 can proceed

  This is less drastic but requires:
    - Ability to save/restore process state
    - Resource must be preemptable (not all are!)

  STRATEGY 3: Rollback
  ------------------------------------------------
  If processes have checkpoints:
    - P1 has checkpoints at: {p1.checkpoints}s
    - P2 has checkpoints at: {p2.checkpoints}s
    - P3 has NO checkpoints

  Rollback P1 to 90s mark and P2 to 20s mark.
  Resources acquired after checkpoint are released.

  Trade-offs:
  - Least disruptive (no process dies)
  - Requires checkpoint overhead
  - May need to rollback multiple processes
""")

    print("""
  CHOOSING A STRATEGY:
  ------------------------------------------------

  | Strategy      | Pros                  | Cons                    |
  |---------------|-----------------------|-------------------------|
  | Termination   | Simple, guarantees    | Work lost, may need     |
  |               | deadlock broken       | to kill many processes  |
  |---------------|-----------------------|-------------------------|
  | Preemption    | Less work lost        | Complex, not all        |
  |               |                       | resources preemptable   |
  |---------------|-----------------------|-------------------------|
  | Rollback      | Minimal work lost     | Checkpoint overhead,    |
  |               |                       | starvation possible     |

  In practice:
  - Database systems: Use rollback (transactions)
  - Operating systems: Often use termination
  - Real-time systems: May use preemption with priorities
""")


# =================================================================
# PUTTING IT ALL TOGETHER
# =================================================================

def comprehensive_example():
    """A comprehensive example tying all concepts together."""
    print("\n" + "="*70)
    print("COMPREHENSIVE EXAMPLE: Full Deadlock Lifecycle")
    print("="*70)

    print("""
  Let's trace through a complete deadlock scenario:

  1. System starts in safe state
  2. Processes make requests
  3. Deadlock develops
  4. Detection algorithm identifies it
  5. Recovery action taken
""")

    print("\n  STEP 1: Initial State (Safe)")
    print("  " + "-"*40)

    rag = ResourceAllocationGraph()

    rag.add_resource("CPU", 2)
    rag.add_resource("Memory", 4)
    rag.add_resource("Disk", 1)

    rag.add_process("WebServer")
    rag.add_process("Database")
    rag.add_process("Logger")

    # Initial allocations
    rag.force_assignment_edge("WebServer", "Memory")
    rag.force_assignment_edge("Database", "Memory")
    rag.force_assignment_edge("Database", "CPU")

    print(rag.visualize_ascii())

    has_deadlock, _ = rag.detect_deadlock_multi_instance()
    print(f"  Deadlock detected: {has_deadlock}")

    print("\n  STEP 2: New Requests (Approaching Danger)")
    print("  " + "-"*40)

    # WebServer requests Disk
    rag.force_request_edge("WebServer", "Disk")
    # Database requests more Memory
    rag.force_request_edge("Database", "Memory")

    print(rag.visualize_ascii())

    has_deadlock, _ = rag.detect_deadlock_multi_instance()
    print(f"  Deadlock detected: {has_deadlock}")
    print("  (Still safe - Logger can complete, freeing resources)")

    print("\n  STEP 3: Deadlock Develops")
    print("  " + "-"*40)

    # Logger needs Disk (held by no one, but WebServer is waiting)
    # Actually let's create a real deadlock
    rag2 = ResourceAllocationGraph()

    rag2.add_resource("Disk", 1)
    rag2.add_resource("Printer", 1)

    rag2.add_process("WebServer")
    rag2.add_process("Database")

    # WebServer holds Disk, wants Printer
    rag2.force_assignment_edge("WebServer", "Disk")
    rag2.force_request_edge("WebServer", "Printer")

    # Database holds Printer, wants Disk
    rag2.force_assignment_edge("Database", "Printer")
    rag2.force_request_edge("Database", "Disk")

    print(rag2.visualize_ascii())

    has_cycle, cycle = rag2.detect_cycle_single_instance()
    print(f"  Cycle detected: {has_cycle}")
    if has_cycle:
        print(f"  Cycle: {' -> '.join(cycle)}")

    print("""
  DEADLOCK!

       +--------+              +--------+
       | Disk   |              |Printer |
       +--------+              +--------+
           |                       |
           | held by               | held by
           v                       v
      +----------+  waits for  +----------+
      |WebServer |------------>| Database |
      +----------+             +----------+
           ^                       |
           |                       |
           +-----------------------+
                  waits for
""")

    print("\n  STEP 4: Recovery")
    print("  " + "-"*40)

    recovery = DeadlockRecovery()

    ws = Process(
        name="WebServer",
        priority=7,
        runtime=300.0,
        resources_held={"Disk": 1},
        resources_needed={"Printer": 1},
        is_interactive=True,
        checkpoints=[100.0, 200.0]
    )

    db = Process(
        name="Database",
        priority=9,
        runtime=600.0,
        resources_held={"Printer": 1},
        resources_needed={"Disk": 1},
        is_interactive=False,
        checkpoints=[150.0, 300.0, 450.0]
    )

    recovery.add_process(ws)
    recovery.add_process(db)

    print(recovery.visualize_recovery_analysis({"WebServer", "Database"}))

    print("""
  Decision: Rollback WebServer to checkpoint at 200s
  - WebServer releases Disk
  - Database can now proceed
  - WebServer will re-request Disk later

  System returns to safe state!
""")


# =================================================================
# RUN ALL DEMONSTRATIONS
# =================================================================

if __name__ == "__main__":
    print("\n" + "#"*70)
    print("#  ADVANCED DEADLOCK CONCEPTS")
    print("#"*70)

    # Part 1: Resource Allocation Graph
    demonstrate_rag_safe_state()
    demonstrate_rag_deadlock()
    demonstrate_rag_multi_instance()

    # Part 2: Livelock
    demonstrate_livelock()
    demonstrate_resource_livelock()

    # Part 3: Deadlock Detection
    demonstrate_detection_single()
    demonstrate_detection_multi()

    # Part 4: Deadlock Recovery
    demonstrate_recovery()

    # Comprehensive Example
    comprehensive_example()

    print("\n" + "="*70)
    print("SUMMARY: KEY CONCEPTS")
    print("="*70)
    print("""
  1. RESOURCE ALLOCATION GRAPH (RAG)
     - Visual tool for understanding resource allocation
     - Request edges: process waiting for resource
     - Assignment edges: process holding resource
     - Cycle in RAG (single instance) = DEADLOCK
     - Cycle in RAG (multi instance) = MAYBE deadlock

  2. LIVELOCK
     - Processes are ACTIVE but make NO PROGRESS
     - Different from deadlock (not blocked, just spinning)
     - Solution: RANDOMIZATION and BACKOFF

  3. DEADLOCK DETECTION
     - Single instance: cycle detection in wait-for graph
     - Multi instance: Banker's style algorithm
     - Run periodically or on resource request failure

  4. DEADLOCK RECOVERY
     - Termination: Kill processes (drastic but simple)
     - Preemption: Take resources (complex but less loss)
     - Rollback: Return to checkpoint (requires overhead)

  Remember the four conditions for deadlock:
  1. Mutual Exclusion
  2. Hold and Wait
  3. No Preemption
  4. Circular Wait

  Prevention: Break one condition
  Avoidance: Careful allocation (Banker's Algorithm)
  Detection + Recovery: Let it happen, then fix it
""")

    print("\n" + "="*70)
    print("EXERCISES FOR YOU:")
    print("="*70)
    print("""
1. Implement a graphical visualization of the RAG using matplotlib
   or another library (instead of ASCII art)

2. Add support for detecting multiple independent cycles in the RAG

3. Implement a "smart" livelock detection algorithm that measures
   progress over time

4. Create a simulation where you can interactively add processes
   and resources, make requests, and see deadlock develop

5. Implement a more sophisticated victim selection algorithm that
   considers transaction importance, estimated completion time, etc.

6. Add checkpoint/rollback functionality that actually saves and
   restores process state

Run: python challenge_06_deadlock_advanced.py
""")
