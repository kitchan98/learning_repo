"""
=================================================================
CODING CHALLENGE 3: Process Synchronization
=================================================================

The most mind-bending part of OS! Race conditions, deadlocks,
and the art of making processes play nice together.

Run this file: python challenge_03_synchronization.py
=================================================================
"""

import threading
import time
import random
from typing import List
from dataclasses import dataclass


# =================================================================
# PROBLEM 1: The Classic Race Condition
# =================================================================

print("="*70)
print("PROBLEM 1: RACE CONDITION DEMONSTRATION")
print("="*70)

# Shared variable
counter = 0
ITERATIONS = 100000

def unsafe_increment():
    """This function has a race condition!"""
    global counter
    for _ in range(ITERATIONS):
        # This looks atomic but it's actually:
        # 1. Read counter
        # 2. Add 1
        # 3. Write back
        # Another thread can interrupt between any of these!
        counter += 1

def demonstrate_race_condition():
    """Show that unsynchronized access leads to wrong results."""
    global counter
    counter = 0

    threads = []
    for _ in range(2):
        t = threading.Thread(target=unsafe_increment)
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    print(f"""
  Two threads each incrementing a counter {ITERATIONS:,} times.
  Expected result: {2 * ITERATIONS:,}
  Actual result:   {counter:,}
  Lost updates:    {2 * ITERATIONS - counter:,}

  This is a RACE CONDITION!
""")


# =================================================================
# CHALLENGE 3A: Fix It With a Lock (Mutex)
# =================================================================

counter_safe = 0
lock = threading.Lock()

def safe_increment():
    """
    YOUR TASK: Fix the race condition using the lock.

    Hint: Use lock.acquire() before accessing the counter
    and lock.release() after. Or better: use 'with lock:'
    """
    global counter_safe

    for _ in range(ITERATIONS):
        # ============= YOUR CODE HERE =============
        with lock:
            counter_safe += 1
        # ==========================================


def test_mutex_solution():
    """Test that the lock prevents race conditions."""
    global counter_safe
    counter_safe = 0

    threads = []
    for _ in range(2):
        t = threading.Thread(target=safe_increment)
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    print(f"""
  Using a mutex (lock):
  Expected: {2 * ITERATIONS:,}
  Actual:   {counter_safe:,}
  {'CORRECT!' if counter_safe == 2 * ITERATIONS else 'Still broken :('}
""")


# =================================================================
# PROBLEM 2: Producer-Consumer Problem
# =================================================================

print("\n" + "="*70)
print("PROBLEM 2: PRODUCER-CONSUMER")
print("="*70)


class BoundedBuffer:
    """
    A fixed-size buffer shared between producers and consumers.

    YOUR TASK: Implement put() and get() with proper synchronization.

    Rules:
    - Producer must wait if buffer is FULL
    - Consumer must wait if buffer is EMPTY
    - Only one thread can modify buffer at a time
    """

    def __init__(self, size: int):
        self.buffer = []
        self.size = size
        self.lock = threading.Lock()
        self.not_full = threading.Condition(self.lock)
        self.not_empty = threading.Condition(self.lock)
        self.produced = 0
        self.consumed = 0

    def put(self, item):
        """Add item to buffer. Block if full."""
        # ============= YOUR CODE HERE =============
        with self.not_full:
            # Wait while buffer is full
            while len(self.buffer) >= self.size:
                self.not_full.wait()

            # Add item
            self.buffer.append(item)
            self.produced += 1

            # Notify waiting consumers
            self.not_empty.notify()
        # ==========================================

    def get(self):
        """Remove and return item from buffer. Block if empty."""
        # ============= YOUR CODE HERE =============
        with self.not_empty:
            # Wait while buffer is empty
            while len(self.buffer) == 0:
                self.not_empty.wait()

            # Remove item
            item = self.buffer.pop(0)
            self.consumed += 1

            # Notify waiting producers
            self.not_full.notify()

            return item
        # ==========================================


def producer(buffer: BoundedBuffer, num_items: int, producer_id: int):
    """Produce items into the buffer."""
    for i in range(num_items):
        item = f"P{producer_id}-Item{i}"
        buffer.put(item)
        print(f"    Producer {producer_id}: put {item} | Buffer size: {len(buffer.buffer)}")
        time.sleep(random.uniform(0.01, 0.05))


def consumer(buffer: BoundedBuffer, num_items: int, consumer_id: int):
    """Consume items from the buffer."""
    for i in range(num_items):
        item = buffer.get()
        print(f"    Consumer {consumer_id}: got {item} | Buffer size: {len(buffer.buffer)}")
        time.sleep(random.uniform(0.01, 0.05))


def test_producer_consumer():
    """Test the bounded buffer implementation."""
    print("""
  Testing bounded buffer with:
  - Buffer size: 5
  - 2 producers, each producing 5 items
  - 2 consumers, each consuming 5 items
""")

    buffer = BoundedBuffer(size=5)
    threads = []

    # Create producers
    for i in range(2):
        t = threading.Thread(target=producer, args=(buffer, 5, i))
        threads.append(t)

    # Create consumers
    for i in range(2):
        t = threading.Thread(target=consumer, args=(buffer, 5, i))
        threads.append(t)

    # Start all
    for t in threads:
        t.start()

    # Wait for all
    for t in threads:
        t.join()

    print(f"""
  Results:
  - Items produced: {buffer.produced}
  - Items consumed: {buffer.consumed}
  - Buffer final size: {len(buffer.buffer)}
  {'SUCCESS!' if buffer.produced == buffer.consumed == 10 else 'Something went wrong'}
""")


# =================================================================
# PROBLEM 3: Readers-Writers Problem
# =================================================================

print("\n" + "="*70)
print("PROBLEM 3: READERS-WRITERS")
print("="*70)


class ReadWriteLock:
    """
    Multiple readers can read simultaneously.
    Writers need exclusive access.

    YOUR TASK: Implement acquire_read, release_read, acquire_write, release_write

    Rules:
    - Multiple readers can hold the lock simultaneously
    - Writer needs EXCLUSIVE access (no readers, no other writers)
    - This implementation favors readers (writers may starve)
    """

    def __init__(self):
        self.readers = 0
        self.lock = threading.Lock()
        self.write_lock = threading.Lock()

    def acquire_read(self):
        """Acquire read access. Multiple readers allowed."""
        # ============= YOUR CODE HERE =============
        with self.lock:
            self.readers += 1
            if self.readers == 1:
                # First reader blocks writers
                self.write_lock.acquire()
        # ==========================================

    def release_read(self):
        """Release read access."""
        # ============= YOUR CODE HERE =============
        with self.lock:
            self.readers -= 1
            if self.readers == 0:
                # Last reader allows writers
                self.write_lock.release()
        # ==========================================

    def acquire_write(self):
        """Acquire write access. Exclusive."""
        # ============= YOUR CODE HERE =============
        self.write_lock.acquire()
        # ==========================================

    def release_write(self):
        """Release write access."""
        # ============= YOUR CODE HERE =============
        self.write_lock.release()
        # ==========================================


# Shared data protected by RW lock
shared_data = 0
rw_lock = ReadWriteLock()
read_count = 0
write_count = 0


def reader(reader_id: int, iterations: int):
    """Read the shared data multiple times."""
    global read_count
    for _ in range(iterations):
        rw_lock.acquire_read()
        # Reading... multiple readers can be here simultaneously
        current = shared_data
        time.sleep(0.001)  # Simulate read time
        read_count += 1
        rw_lock.release_read()
        time.sleep(random.uniform(0.001, 0.01))


def writer(writer_id: int, iterations: int):
    """Write to the shared data multiple times."""
    global shared_data, write_count
    for i in range(iterations):
        rw_lock.acquire_write()
        # Writing... exclusive access
        shared_data = writer_id * 100 + i
        time.sleep(0.005)  # Simulate write time
        write_count += 1
        rw_lock.release_write()
        time.sleep(random.uniform(0.01, 0.05))


def test_readers_writers():
    """Test the readers-writers implementation."""
    global shared_data, read_count, write_count
    shared_data = 0
    read_count = 0
    write_count = 0

    print("""
  Testing with:
  - 5 readers, each reading 10 times
  - 2 writers, each writing 5 times
""")

    threads = []

    # Create readers
    for i in range(5):
        t = threading.Thread(target=reader, args=(i, 10))
        threads.append(t)

    # Create writers
    for i in range(2):
        t = threading.Thread(target=writer, args=(i, 5))
        threads.append(t)

    start = time.time()

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    elapsed = time.time() - start

    print(f"""
  Results:
  - Total reads: {read_count}
  - Total writes: {write_count}
  - Time elapsed: {elapsed:.2f}s

  (If using simple mutex, would take ~{(read_count * 0.001 + write_count * 0.005):.2f}s)
  (RW Lock allows parallel reads, saving time!)
""")


# =================================================================
# PROBLEM 4: Dining Philosophers (DEADLOCK!)
# =================================================================

print("\n" + "="*70)
print("PROBLEM 4: DINING PHILOSOPHERS")
print("="*70)


class DiningPhilosophers:
    """
    5 philosophers sit at a round table.
    Between each pair of philosophers is one fork (5 total).
    To eat, a philosopher needs BOTH adjacent forks.

    The naive solution deadlocks! All pick up left fork, wait for right.

    YOUR TASK: Fix the deadlock in the think_and_eat method.

    Solutions to try:
    1. Resource ordering: Always pick up lower-numbered fork first
    2. Arbitrator: Use a lock to allow only 4 philosophers to try at once
    3. Asymmetry: Make one philosopher pick up right fork first
    """

    def __init__(self, num_philosophers: int = 5):
        self.num = num_philosophers
        self.forks = [threading.Lock() for _ in range(num_philosophers)]
        self.meals_eaten = [0] * num_philosophers

    def think_and_eat_DEADLOCK(self, philosopher_id: int):
        """
        THIS VERSION DEADLOCKS!
        Each philosopher picks up left fork, then right.
        If all pick up left simultaneously, deadlock!
        """
        left = philosopher_id
        right = (philosopher_id + 1) % self.num

        # Pick up left fork
        self.forks[left].acquire()
        time.sleep(0.01)  # This increases chance of deadlock

        # Pick up right fork (may wait forever!)
        self.forks[right].acquire()

        # Eat
        self.meals_eaten[philosopher_id] += 1
        time.sleep(0.01)

        # Put down forks
        self.forks[right].release()
        self.forks[left].release()

    def think_and_eat_FIXED(self, philosopher_id: int):
        """
        YOUR TASK: Fix the deadlock!

        Hint (Solution 1 - Resource Ordering):
        Always pick up the lower-numbered fork first.
        This breaks the circular wait condition.
        """
        left = philosopher_id
        right = (philosopher_id + 1) % self.num

        # ============= YOUR CODE HERE =============
        # Solution 1: Resource ordering
        first = min(left, right)
        second = max(left, right)

        self.forks[first].acquire()
        self.forks[second].acquire()

        # Eat
        self.meals_eaten[philosopher_id] += 1
        time.sleep(0.01)

        # Put down forks
        self.forks[second].release()
        self.forks[first].release()
        # ==========================================


def philosopher_routine(dp: DiningPhilosophers, philosopher_id: int,
                       iterations: int, use_fixed: bool):
    """Philosopher thinks and eats repeatedly."""
    for _ in range(iterations):
        # Think
        time.sleep(random.uniform(0.001, 0.01))

        # Eat
        if use_fixed:
            dp.think_and_eat_FIXED(philosopher_id)
        else:
            dp.think_and_eat_DEADLOCK(philosopher_id)


def test_dining_philosophers(use_fixed: bool = True):
    """Test the dining philosophers solution."""
    dp = DiningPhilosophers(5)
    threads = []

    print(f"""
  Testing {'FIXED' if use_fixed else 'DEADLOCK-PRONE'} version:
  - 5 philosophers
  - Each tries to eat 10 times
""")

    for i in range(5):
        t = threading.Thread(target=philosopher_routine, args=(dp, i, 10, use_fixed))
        threads.append(t)

    for t in threads:
        t.start()

    # Wait with timeout
    for t in threads:
        t.join(timeout=5)

    alive = sum(1 for t in threads if t.is_alive())

    if alive > 0:
        print(f"  DEADLOCK DETECTED! {alive} philosophers still waiting.")
    else:
        print(f"  All philosophers finished!")
        print(f"  Meals eaten: {dp.meals_eaten}")
        print(f"  Total meals: {sum(dp.meals_eaten)}")


# =================================================================
# PROBLEM 5: Semaphore Implementation
# =================================================================

print("\n" + "="*70)
print("PROBLEM 5: IMPLEMENT YOUR OWN SEMAPHORE")
print("="*70)


class MySemaphore:
    """
    Implement a counting semaphore from scratch!

    A semaphore has a counter:
    - wait() decrements counter. If counter becomes negative, block.
    - signal() increments counter. If threads waiting, wake one up.

    YOUR TASK: Implement wait() and signal()
    """

    def __init__(self, initial: int):
        self.count = initial
        self.lock = threading.Lock()
        self.condition = threading.Condition(self.lock)

    def wait(self):
        """Decrement count. Block if would go negative."""
        # ============= YOUR CODE HERE =============
        with self.condition:
            while self.count <= 0:
                self.condition.wait()
            self.count -= 1
        # ==========================================

    def signal(self):
        """Increment count. Wake up a waiting thread if any."""
        # ============= YOUR CODE HERE =============
        with self.condition:
            self.count += 1
            self.condition.notify()
        # ==========================================


def test_semaphore():
    """Test semaphore as a connection pool."""
    print("""
  Using semaphore as a connection pool:
  - 3 connections available
  - 10 workers each need a connection
""")

    pool = MySemaphore(3)
    completed = [0]
    lock = threading.Lock()

    def worker(worker_id: int):
        pool.wait()  # Acquire connection
        print(f"    Worker {worker_id}: acquired connection")
        time.sleep(random.uniform(0.1, 0.3))  # Use connection
        print(f"    Worker {worker_id}: releasing connection")
        pool.signal()  # Release connection
        with lock:
            completed[0] += 1

    threads = []
    for i in range(10):
        t = threading.Thread(target=worker, args=(i,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    print(f"\n  All {completed[0]} workers completed!")


# =================================================================
# RUN ALL DEMONSTRATIONS
# =================================================================

if __name__ == "__main__":
    print("\n" + "#"*70)
    print("#  PROCESS SYNCHRONIZATION CHALLENGES")
    print("#"*70)

    # Problem 1: Race Condition
    demonstrate_race_condition()
    test_mutex_solution()

    # Problem 2: Producer-Consumer
    test_producer_consumer()

    # Problem 3: Readers-Writers
    test_readers_writers()

    # Problem 4: Dining Philosophers
    test_dining_philosophers(use_fixed=True)

    # Problem 5: Semaphore
    test_semaphore()

    print("\n" + "="*70)
    print("EXERCISES FOR YOU:")
    print("="*70)
    print("""
1. WRITER PRIORITY: Modify ReadWriteLock to prioritize writers
   (readers wait if a writer is waiting)

2. FAIR DINING: Modify dining philosophers so no one starves
   (track how long each has waited)

3. BARRIER: Implement a barrier - all N threads must arrive
   before any can proceed

4. MONITOR: Implement a monitor class with condition variables

5. DEADLOCK DETECTION: Write code that detects circular wait

Run: python challenge_03_synchronization.py
""")
