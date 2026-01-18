#!/usr/bin/env python3
"""
=============================================================================
    PROCESS LIFECYCLE SIMULATOR - Watch the OS Dance in Real-Time!
=============================================================================

This interactive simulation shows you EXACTLY how processes move through
states and how the OS components (scheduler, dispatcher, interrupt handler)
work together.

Run: python challenge_08_process_lifecycle_sim.py

Controls:
  - Watch automatic simulation, or
  - Press Enter to step through manually
  - Press 'q' to quit

=============================================================================
"""

import time
import random
import threading
import sys
import os
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional
from collections import deque

# =============================================================================
# CONFIGURATION
# =============================================================================

class Config:
    TIME_SLICE_MS = 10          # Each process gets 10ms
    TICK_DURATION = 0.3         # Real seconds per simulated ms (for visibility)
    AUTO_MODE = True            # Auto-advance or wait for Enter
    MAX_SIMULATION_TIME = 200   # Stop after this many ms
    IO_COMPLETION_TIME = (15, 30)  # Random I/O takes 15-30ms

# =============================================================================
# PROCESS STATES
# =============================================================================

class ProcessState(Enum):
    NEW = "NEW"
    READY = "READY"
    RUNNING = "RUNNING"
    WAITING = "WAITING"
    ZOMBIE = "ZOMBIE"
    TERMINATED = "TERMINATED"

# State colors for terminal
STATE_COLORS = {
    ProcessState.NEW: "\033[33m",        # Yellow
    ProcessState.READY: "\033[36m",      # Cyan
    ProcessState.RUNNING: "\033[32m",    # Green
    ProcessState.WAITING: "\033[35m",    # Magenta
    ProcessState.ZOMBIE: "\033[31m",     # Red
    ProcessState.TERMINATED: "\033[90m", # Gray
}
RESET = "\033[0m"
BOLD = "\033[1m"

# =============================================================================
# PROCESS CONTROL BLOCK (PCB)
# =============================================================================

@dataclass
class PCB:
    """The kernel's view of a process - everything it needs to know."""
    pid: int
    name: str
    state: ProcessState = ProcessState.NEW

    # CPU state (saved when not running)
    program_counter: int = 0
    registers: Dict[str, int] = field(default_factory=dict)

    # Scheduling info
    priority: int = 5
    time_slice_remaining: int = Config.TIME_SLICE_MS
    total_cpu_time: int = 0
    wait_time: int = 0

    # I/O info
    io_wait_remaining: int = 0
    io_type: str = ""

    # Behavior (for simulation)
    instructions: List[str] = field(default_factory=list)
    instruction_pointer: int = 0

    def __str__(self):
        color = STATE_COLORS.get(self.state, "")
        return f"{color}[{self.pid}:{self.name[:8]:8}|{self.state.value:8}]{RESET}"

# =============================================================================
# READY QUEUE
# =============================================================================

class ReadyQueue:
    """Simple FIFO ready queue for Round Robin scheduling."""

    def __init__(self):
        self._queue: deque = deque()

    def add(self, pcb: PCB):
        self._queue.append(pcb)

    def remove(self) -> Optional[PCB]:
        if self._queue:
            return self._queue.popleft()
        return None

    def peek(self) -> Optional[PCB]:
        if self._queue:
            return self._queue[0]
        return None

    def __len__(self):
        return len(self._queue)

    def __iter__(self):
        return iter(self._queue)

    def display(self) -> str:
        if not self._queue:
            return "[empty]"
        return " → ".join(str(p) for p in self._queue)

# =============================================================================
# WAIT QUEUES (for I/O)
# =============================================================================

class WaitQueues:
    """Separate queues for different I/O devices."""

    def __init__(self):
        self.queues: Dict[str, List[PCB]] = {
            "disk": [],
            "network": [],
            "keyboard": [],
        }

    def add(self, device: str, pcb: PCB):
        self.queues[device].append(pcb)

    def get_all(self) -> List[tuple]:
        """Returns list of (device, pcb) for all waiting processes."""
        result = []
        for device, queue in self.queues.items():
            for pcb in queue:
                result.append((device, pcb))
        return result

    def remove(self, device: str, pcb: PCB):
        if pcb in self.queues[device]:
            self.queues[device].remove(pcb)

    def display(self) -> str:
        lines = []
        for device, queue in self.queues.items():
            procs = ", ".join(str(p) for p in queue) if queue else "[empty]"
            lines.append(f"  {device:10}: {procs}")
        return "\n".join(lines)

# =============================================================================
# EVENT LOG
# =============================================================================

class EventLog:
    """Records all OS events for display."""

    def __init__(self, max_events=8):
        self.events: deque = deque(maxlen=max_events)

    def log(self, time_ms: int, event: str, detail: str = ""):
        self.events.append((time_ms, event, detail))

    def display(self) -> str:
        lines = []
        for t, event, detail in self.events:
            detail_str = f" - {detail}" if detail else ""
            lines.append(f"  [{t:4}ms] {event}{detail_str}")
        return "\n".join(lines)

# =============================================================================
# THE OPERATING SYSTEM KERNEL
# =============================================================================

class Kernel:
    """
    The heart of the simulation - implements scheduler, dispatcher,
    and interrupt handlers.
    """

    def __init__(self):
        self.process_table: Dict[int, PCB] = {}
        self.ready_queue = ReadyQueue()
        self.wait_queues = WaitQueues()
        self.event_log = EventLog()

        self.current_process: Optional[PCB] = None
        self.next_pid = 1000
        self.time_ms = 0

        # Statistics
        self.context_switches = 0
        self.total_idle_time = 0

    # -------------------------------------------------------------------------
    # PROCESS CREATION (fork + exec simplified)
    # -------------------------------------------------------------------------

    def create_process(self, name: str, instructions: List[str], priority: int = 5) -> PCB:
        """Simulates fork() + exec() - creates a new process."""

        pid = self.next_pid
        self.next_pid += 1

        pcb = PCB(
            pid=pid,
            name=name,
            state=ProcessState.NEW,
            priority=priority,
            instructions=instructions,
        )

        self.process_table[pid] = pcb
        self.event_log.log(self.time_ms, f"FORK+EXEC", f"Created {name} (PID {pid})")

        # Admit to ready queue
        self._admit_process(pcb)

        return pcb

    def _admit_process(self, pcb: PCB):
        """NEW → READY: Process admitted to system."""
        pcb.state = ProcessState.READY
        self.ready_queue.add(pcb)
        self.event_log.log(self.time_ms, "ADMITTED", f"PID {pcb.pid} → READY queue")

    # -------------------------------------------------------------------------
    # SCHEDULER (The Brain)
    # -------------------------------------------------------------------------

    def scheduler(self) -> Optional[PCB]:
        """
        Round Robin scheduler - picks the next process to run.

        This is the BRAIN that DECIDES who runs next.
        """

        # If current process still has time and is running, keep it
        if (self.current_process and
            self.current_process.state == ProcessState.RUNNING and
            self.current_process.time_slice_remaining > 0):
            return self.current_process

        # Pick next from ready queue
        next_proc = self.ready_queue.remove()

        if next_proc:
            self.event_log.log(
                self.time_ms,
                "SCHEDULER",
                f"Selected PID {next_proc.pid} ({next_proc.name})"
            )
        else:
            self.event_log.log(self.time_ms, "SCHEDULER", "No process ready - IDLE")

        return next_proc

    # -------------------------------------------------------------------------
    # DISPATCHER (The Hands)
    # -------------------------------------------------------------------------

    def dispatcher(self, new_process: Optional[PCB]):
        """
        Performs the actual context switch.

        This is the HANDS that DO the switching work.
        """

        old_process = self.current_process

        # Save old process state (if any)
        if old_process and old_process.state == ProcessState.RUNNING:
            old_process.state = ProcessState.READY
            old_process.program_counter += 1  # Simulate saving PC
            self.ready_queue.add(old_process)
            self.event_log.log(
                self.time_ms,
                "DISPATCH",
                f"Saved PID {old_process.pid} state → READY"
            )

        # Load new process state
        if new_process:
            new_process.state = ProcessState.RUNNING
            new_process.time_slice_remaining = Config.TIME_SLICE_MS
            self.current_process = new_process
            self.context_switches += 1
            self.event_log.log(
                self.time_ms,
                "DISPATCH",
                f"Loaded PID {new_process.pid} state → RUNNING"
            )
        else:
            self.current_process = None

    # -------------------------------------------------------------------------
    # INTERRUPT HANDLERS
    # -------------------------------------------------------------------------

    def handle_timer_interrupt(self):
        """Timer interrupt - preemption check."""

        if self.current_process:
            self.current_process.time_slice_remaining -= 1

            if self.current_process.time_slice_remaining <= 0:
                self.event_log.log(
                    self.time_ms,
                    "⏰ TIMER IRQ",
                    f"PID {self.current_process.pid} time slice expired"
                )
                # Scheduler will pick new process
                next_proc = self.scheduler()
                self.dispatcher(next_proc)

    def handle_io_request(self, io_type: str):
        """Process requests I/O - must block."""

        if not self.current_process:
            return

        proc = self.current_process
        proc.state = ProcessState.WAITING
        proc.io_type = io_type
        proc.io_wait_remaining = random.randint(*Config.IO_COMPLETION_TIME)

        self.wait_queues.add(io_type, proc)
        self.current_process = None

        self.event_log.log(
            self.time_ms,
            f"📀 I/O REQ",
            f"PID {proc.pid} waiting for {io_type} (~{proc.io_wait_remaining}ms)"
        )

        # Need new process to run
        next_proc = self.scheduler()
        self.dispatcher(next_proc)

    def handle_io_completion(self, io_type: str, proc: PCB):
        """I/O device signals completion."""

        proc.state = ProcessState.READY
        proc.io_type = ""
        proc.io_wait_remaining = 0

        self.wait_queues.remove(io_type, proc)
        self.ready_queue.add(proc)

        self.event_log.log(
            self.time_ms,
            f"✅ I/O DONE",
            f"PID {proc.pid} {io_type} complete → READY"
        )

    def handle_process_exit(self):
        """Process calls exit() - become zombie."""

        if not self.current_process:
            return

        proc = self.current_process
        proc.state = ProcessState.ZOMBIE
        self.current_process = None

        self.event_log.log(
            self.time_ms,
            "💀 EXIT",
            f"PID {proc.pid} → ZOMBIE (waiting for parent)"
        )

        # Simulate parent immediately reaping
        time.sleep(0.1)
        proc.state = ProcessState.TERMINATED
        self.event_log.log(
            self.time_ms,
            "🗑️  REAPED",
            f"PID {proc.pid} → TERMINATED (PCB freed)"
        )

        # Schedule next
        next_proc = self.scheduler()
        self.dispatcher(next_proc)

    # -------------------------------------------------------------------------
    # SIMULATION TICK
    # -------------------------------------------------------------------------

    def tick(self):
        """One millisecond of simulation."""

        self.time_ms += 1

        # Update wait times for ready processes
        for proc in self.ready_queue:
            proc.wait_time += 1

        # Check for I/O completions
        for io_type, proc in self.wait_queues.get_all():
            proc.io_wait_remaining -= 1
            if proc.io_wait_remaining <= 0:
                self.handle_io_completion(io_type, proc)

        # Execute current process (if any)
        if self.current_process and self.current_process.state == ProcessState.RUNNING:
            proc = self.current_process
            proc.total_cpu_time += 1

            # Execute instruction
            if proc.instruction_pointer < len(proc.instructions):
                instr = proc.instructions[proc.instruction_pointer]
                proc.instruction_pointer += 1

                if instr == "CPU":
                    pass  # Just compute
                elif instr.startswith("IO:"):
                    io_type = instr.split(":")[1]
                    self.handle_io_request(io_type)
                elif instr == "EXIT":
                    self.handle_process_exit()
            else:
                # No more instructions - exit
                self.handle_process_exit()
        else:
            self.total_idle_time += 1

        # Timer interrupt (simulated every tick for simplicity)
        if self.current_process:
            self.handle_timer_interrupt()
        elif self.ready_queue:
            # CPU idle but processes waiting - schedule one
            next_proc = self.scheduler()
            self.dispatcher(next_proc)

# =============================================================================
# DISPLAY
# =============================================================================

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def display_state(kernel: Kernel):
    """Render the current system state."""

    clear_screen()

    print("=" * 78)
    print(f"{BOLD}    🖥️  PROCESS LIFECYCLE SIMULATOR - Time: {kernel.time_ms:4} ms{RESET}")
    print("=" * 78)

    # Current running process
    print(f"\n{BOLD}CPU (RUNNING):{RESET}")
    if kernel.current_process:
        proc = kernel.current_process
        bar_len = proc.time_slice_remaining
        bar = "█" * bar_len + "░" * (Config.TIME_SLICE_MS - bar_len)
        print(f"  {proc} Time slice: [{bar}] {proc.time_slice_remaining}ms")

        # Show what it's doing
        if proc.instruction_pointer < len(proc.instructions):
            instr = proc.instructions[proc.instruction_pointer]
            print(f"  Next instruction: {instr}")
    else:
        print(f"  {STATE_COLORS[ProcessState.WAITING]}[IDLE - No process running]{RESET}")

    # Ready queue
    print(f"\n{BOLD}READY QUEUE:{RESET}")
    print(f"  {kernel.ready_queue.display()}")

    # Wait queues
    print(f"\n{BOLD}WAIT QUEUES:{RESET}")
    print(kernel.wait_queues.display())

    # Process table summary
    print(f"\n{BOLD}PROCESS TABLE:{RESET}")
    print("  PID   Name        State       CPU Time  Wait Time")
    print("  " + "-" * 55)
    for pid, pcb in kernel.process_table.items():
        state_color = STATE_COLORS.get(pcb.state, "")
        print(f"  {pid:<6}{pcb.name:<12}{state_color}{pcb.state.value:<12}{RESET}"
              f"{pcb.total_cpu_time:>6}ms   {pcb.wait_time:>6}ms")

    # Event log
    print(f"\n{BOLD}EVENT LOG (recent):{RESET}")
    print(kernel.event_log.display())

    # Stats
    print(f"\n{BOLD}STATISTICS:{RESET}")
    print(f"  Context switches: {kernel.context_switches}")
    print(f"  CPU idle time: {kernel.total_idle_time}ms")
    if kernel.time_ms > 0:
        utilization = ((kernel.time_ms - kernel.total_idle_time) / kernel.time_ms) * 100
        print(f"  CPU utilization: {utilization:.1f}%")

    print("\n" + "=" * 78)
    print("Press Enter to step | 'a' for auto mode | 'q' to quit")
    print("=" * 78)

# =============================================================================
# SAMPLE PROCESSES
# =============================================================================

def create_sample_processes(kernel: Kernel):
    """Create some realistic-ish processes."""

    # Chrome - mix of CPU and I/O
    kernel.create_process("Chrome", [
        "CPU", "CPU", "CPU", "IO:network", "CPU", "CPU",
        "IO:disk", "CPU", "CPU", "CPU", "IO:network",
        "CPU", "CPU", "EXIT"
    ], priority=5)

    # VSCode - lots of disk I/O
    kernel.create_process("VSCode", [
        "CPU", "IO:disk", "CPU", "CPU", "IO:disk",
        "CPU", "IO:disk", "CPU", "CPU", "EXIT"
    ], priority=5)

    # Spotify - network heavy
    kernel.create_process("Spotify", [
        "CPU", "IO:network", "CPU", "CPU", "IO:network",
        "CPU", "CPU", "IO:disk", "CPU", "EXIT"
    ], priority=3)

    # Background task - CPU bound
    kernel.create_process("Compiler", [
        "CPU", "CPU", "CPU", "CPU", "CPU",
        "CPU", "CPU", "CPU", "IO:disk", "EXIT"
    ], priority=7)

# =============================================================================
# MAIN SIMULATION
# =============================================================================

def run_simulation():
    """Main simulation loop."""

    print("\n" + "=" * 78)
    print(f"{BOLD}    🖥️  PROCESS LIFECYCLE SIMULATOR{RESET}")
    print("=" * 78)
    print("""
    Watch how the OS manages multiple processes in real-time!

    You'll see:
    ✓ Processes moving through states (NEW → READY → RUNNING → WAITING → ...)
    ✓ The scheduler picking which process runs next
    ✓ The dispatcher performing context switches
    ✓ I/O requests causing processes to block
    ✓ Timer interrupts preempting processes

    Color key:
    """)
    for state, color in STATE_COLORS.items():
        print(f"      {color}■ {state.value}{RESET}")

    print("""
    Controls:
      Enter = Step forward
      'a'   = Toggle auto mode
      'q'   = Quit
    """)

    input("Press Enter to start the simulation...")

    # Initialize kernel and processes
    kernel = Kernel()
    create_sample_processes(kernel)

    auto_mode = Config.AUTO_MODE

    # Initial display
    display_state(kernel)

    while kernel.time_ms < Config.MAX_SIMULATION_TIME:
        # Check if all processes terminated
        active = [p for p in kernel.process_table.values()
                  if p.state != ProcessState.TERMINATED]
        if not active:
            print(f"\n{BOLD}All processes terminated!{RESET}")
            break

        if auto_mode:
            time.sleep(Config.TICK_DURATION)
        else:
            try:
                user_input = input().strip().lower()
                if user_input == 'q':
                    break
                elif user_input == 'a':
                    auto_mode = not auto_mode
                    print(f"Auto mode: {'ON' if auto_mode else 'OFF'}")
            except EOFError:
                break

        # Advance simulation
        kernel.tick()
        display_state(kernel)

    # Final summary
    print("\n" + "=" * 78)
    print(f"{BOLD}SIMULATION COMPLETE{RESET}")
    print("=" * 78)
    print(f"\nTotal time: {kernel.time_ms}ms")
    print(f"Context switches: {kernel.context_switches}")
    print(f"CPU utilization: {((kernel.time_ms - kernel.total_idle_time) / kernel.time_ms) * 100:.1f}%")
    print("\nFinal process statistics:")
    print("-" * 60)
    for pid, pcb in kernel.process_table.items():
        print(f"  {pcb.name:12} - CPU: {pcb.total_cpu_time:3}ms, Wait: {pcb.wait_time:3}ms")

# =============================================================================
# DEMO MODE (non-interactive explanation)
# =============================================================================

def demo_mode():
    """Step-by-step explanation of what's happening."""

    print("\n" + "=" * 78)
    print(f"{BOLD}    📚 PROCESS LIFECYCLE EXPLAINED{RESET}")
    print("=" * 78)

    explanations = [
        ("FORK + EXEC", """
When you double-click an app, the shell calls fork() + exec():

  fork()  → Creates copy of current process
  exec()  → Replaces that copy with the new program

The new process starts in NEW state, then immediately moves to READY.
"""),
        ("READY QUEUE", """
READY processes are waiting for their turn on the CPU.

They're like customers in line at a coffee shop:
  - All capable of being served
  - Just waiting for the barista (CPU) to be free

The scheduler decides who's next in line.
"""),
        ("SCHEDULER", """
The scheduler is the BRAIN that decides who runs next.

Round Robin (what we're using):
  1. Each process gets a "time slice" (10ms)
  2. When time expires, go to back of line
  3. Simple and fair!

The scheduler just DECIDES. It doesn't do the actual switching.
"""),
        ("DISPATCHER", """
The dispatcher is the HANDS that do the switching.

Context switch steps:
  1. Save current process's registers to its PCB
  2. Load new process's registers from its PCB
  3. Update page table (memory mapping)
  4. Jump to new process's code

This takes ~1-10 microseconds on real hardware.
"""),
        ("I/O AND WAITING", """
When a process needs I/O (disk, network, keyboard):

  1. Process calls read()/write()
  2. Kernel: "This will take a while..."
  3. State: RUNNING → WAITING
  4. Add to device's wait queue
  5. Scheduler picks someone else to run

The process CANNOT run until I/O completes!
"""),
        ("TIMER INTERRUPT", """
Every ~10ms, a hardware timer fires an interrupt:

  1. CPU STOPS whatever it's doing
  2. Jumps to kernel's interrupt handler
  3. Handler: "Time slice expired!"
  4. Calls scheduler → dispatcher
  5. New process runs

This is PREEMPTION - no process can hog the CPU!
"""),
        ("ZOMBIE STATE", """
When a process calls exit():

  1. Resources freed (memory, files)
  2. State: RUNNING → ZOMBIE
  3. Exit code saved for parent
  4. Parent calls wait() to read exit code
  5. State: ZOMBIE → TERMINATED
  6. PCB freed, PID recyclable

Zombies that aren't reaped waste process table slots!
"""),
    ]

    for title, explanation in explanations:
        print(f"\n{BOLD}▶ {title}{RESET}")
        print(explanation)
        input("Press Enter for next concept...")

    print("\n" + "=" * 78)
    print("Now let's see it in action!")
    print("=" * 78)
    input("\nPress Enter to start the live simulation...")

# =============================================================================
# ENTRY POINT
# =============================================================================

def main():
    print("\n" + "=" * 78)
    print(f"{BOLD}    PROCESS LIFECYCLE SIMULATOR{RESET}")
    print("=" * 78)
    print("""
    Choose a mode:

    1. 📚 Learn Mode  - Step-by-step explanation, then simulation
    2. 🚀 Direct Mode - Jump straight into the simulation
    3. ❓ Help        - Show controls and concepts
    """)

    choice = input("Enter choice (1/2/3): ").strip()

    if choice == "1":
        demo_mode()
        run_simulation()
    elif choice == "3":
        print("""

    CONCEPTS COVERED:
    ─────────────────
    • Process states (NEW, READY, RUNNING, WAITING, ZOMBIE, TERMINATED)
    • Process Control Block (PCB) - kernel's view of a process
    • Ready queue - processes waiting for CPU
    • Wait queues - processes blocked on I/O
    • Scheduler - decides which process runs (Round Robin)
    • Dispatcher - performs the actual context switch
    • Timer interrupts - enable preemptive multitasking
    • I/O requests - cause blocking and scheduling

    CONTROLS:
    ─────────
    • Enter: Step forward one millisecond
    • 'a': Toggle auto-advance mode
    • 'q': Quit simulation

        """)
        input("Press Enter to start simulation...")
        run_simulation()
    else:
        run_simulation()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSimulation interrupted. Goodbye!")
