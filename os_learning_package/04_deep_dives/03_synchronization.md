# Deep Dive: Synchronization - Dancing Without Stepping on Toes

*The art of coordination in a parallel world*

---

## The Fundamental Problem

When multiple threads access shared data, chaos ensues:

```c
// Two threads running this simultaneously:
void increment() {
    counter++;  // Looks atomic, but ISN'T!
}
```

What the CPU actually does:
```
Thread 1                          Thread 2
────────────────────────────────────────────────────
LOAD counter → register (0)
                                  LOAD counter → register (0)
ADD 1 to register (1)
                                  ADD 1 to register (1)
STORE register → counter (1)
                                  STORE register → counter (1)

Result: counter = 1 (should be 2!)
```

---

## Chapter 1: Critical Sections

### The Goal

```
┌─────────────────────────────────────────────────────────────────┐
│                        CRITICAL SECTION                         │
│                                                                 │
│  Code that accesses shared resources. Only ONE thread at a     │
│  time can be inside.                                           │
│                                                                 │
│  Requirements:                                                  │
│  1. Mutual Exclusion - Only one thread in CS at a time         │
│  2. Progress - If no one's in, someone waiting can enter       │
│  3. Bounded Waiting - No starvation                            │
└─────────────────────────────────────────────────────────────────┘
```

### Structure of a Critical Section:

```c
// Entry section - acquire the lock
lock.acquire();

// CRITICAL SECTION
// Access shared resources here
counter++;
shared_list.append(item);

// Exit section - release the lock
lock.release();

// Remainder section
// Non-critical code
```

---

## Chapter 2: Atomic Operations - The Building Blocks

### Test-and-Set (TAS)

The hardware provides atomic instructions:

```c
// This is ONE atomic operation (cannot be interrupted)
bool test_and_set(bool *target) {
    bool old = *target;
    *target = true;
    return old;
}

// Simple spinlock using TAS
void lock() {
    while (test_and_set(&locked));  // Spin until we get the lock
}

void unlock() {
    locked = false;
}
```

### Compare-and-Swap (CAS)

```c
// Atomic: if *ptr == expected, set *ptr = new, return true
bool compare_and_swap(int *ptr, int expected, int new_value) {
    if (*ptr == expected) {
        *ptr = new_value;
        return true;
    }
    return false;
}

// Lock-free increment using CAS
void atomic_increment(int *counter) {
    int old;
    do {
        old = *counter;
    } while (!compare_and_swap(counter, old, old + 1));
}
```

### Why CAS Matters:

CAS enables **lock-free data structures** - progress guaranteed even if threads are killed mid-operation.

---

## Chapter 3: Mutexes (Mutual Exclusion)

### Basic Mutex Semantics

```c
pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;

void critical_section() {
    pthread_mutex_lock(&lock);    // Acquire (blocks if held)

    // Critical section
    shared_counter++;

    pthread_mutex_unlock(&lock);  // Release
}
```

### Inside a Mutex

```
pthread_mutex_lock():
┌─────────────────────────────────────────────────────────────────┐
│ 1. Try to acquire with atomic operation                         │
│                                                                 │
│ 2. If success → Enter critical section                          │
│                                                                 │
│ 3. If fail → Add self to wait queue                             │
│           → Yield CPU (sleep)                                   │
│           → When woken, retry from step 1                       │
└─────────────────────────────────────────────────────────────────┘

pthread_mutex_unlock():
┌─────────────────────────────────────────────────────────────────┐
│ 1. Release the lock (atomic operation)                          │
│                                                                 │
│ 2. If threads waiting → Wake one up                             │
└─────────────────────────────────────────────────────────────────┘
```

### Mutex Types:

| Type | Double Lock | Multiple Unlock | Use Case |
|------|-------------|-----------------|----------|
| Normal | Deadlock | Undefined | Default |
| Recursive | Allowed | Must match locks | Recursive functions |
| Error-checking | Returns error | Returns error | Debugging |

### Spinlock vs Mutex:

```
Spinlock:
┌─────────────────────────────────────────────────────────────────┐
│ while (!acquired) {                                             │
│     // Busy wait - CPU spinning                                 │
│ }                                                               │
│                                                                 │
│ Good when: Lock held very briefly, multicore                    │
│ Bad when: Lock held long, single core (spinner can't release!)  │
└─────────────────────────────────────────────────────────────────┘

Mutex:
┌─────────────────────────────────────────────────────────────────┐
│ if (!acquired) {                                                │
│     sleep();  // Yield CPU, wake when lock available            │
│ }                                                               │
│                                                                 │
│ Good when: Lock held for a while, any CPU count                 │
│ Bad when: Very short critical sections (sleep overhead)         │
└─────────────────────────────────────────────────────────────────┘
```

---

## Chapter 4: Semaphores - Counting Locks

### Binary Semaphore (like mutex)

```c
sem_t sem;
sem_init(&sem, 0, 1);  // Initial value 1

sem_wait(&sem);   // If count > 0, decrement and proceed
                  // If count == 0, block

// Critical section

sem_post(&sem);   // Increment count, wake a waiter
```

### Counting Semaphore

```c
// Connection pool with 5 connections
sem_t pool;
sem_init(&pool, 0, 5);  // 5 available

void use_connection() {
    sem_wait(&pool);     // Acquire connection (decrements)

    // Use connection

    sem_post(&pool);     // Release connection (increments)
}
```

### Semaphore vs Mutex:

| Aspect | Mutex | Semaphore |
|--------|-------|-----------|
| Values | 0 or 1 | 0 to N |
| Ownership | Only holder can unlock | Anyone can signal |
| Purpose | Mutual exclusion | Resource counting, signaling |

### Classic Pattern: Producer-Consumer with Semaphores

```c
sem_t empty = N;  // N empty slots
sem_t full = 0;   // 0 full slots
mutex_t lock;     // Protect buffer

// Producer
void produce(item) {
    sem_wait(&empty);     // Wait for empty slot
    mutex_lock(&lock);
    buffer.add(item);
    mutex_unlock(&lock);
    sem_post(&full);      // Signal: one more full slot
}

// Consumer
item consume() {
    sem_wait(&full);      // Wait for full slot
    mutex_lock(&lock);
    item = buffer.remove();
    mutex_unlock(&lock);
    sem_post(&empty);     // Signal: one more empty slot
    return item;
}
```

---

## Chapter 5: Condition Variables - Wait for Events

Condition variables let threads wait for arbitrary conditions:

```c
pthread_mutex_t lock;
pthread_cond_t cond;
bool ready = false;

// Waiter
pthread_mutex_lock(&lock);
while (!ready) {  // Always use while, not if!
    pthread_cond_wait(&cond, &lock);  // Atomically: unlock + sleep
}
// Proceed, lock is held
pthread_mutex_unlock(&lock);

// Signaler
pthread_mutex_lock(&lock);
ready = true;
pthread_cond_signal(&cond);  // Wake one waiter
// or: pthread_cond_broadcast(&cond);  // Wake all waiters
pthread_mutex_unlock(&lock);
```

### Why `while` not `if`?

**Spurious wakeups!** A thread might wake up even when not signaled. The while loop rechecks the condition.

Also: **Stolen wakeup.** Thread A signals, threads B and C wake, B gets the lock and consumes the resource, C wakes and finds nothing.

---

## Chapter 6: Deadlock - The Four Horsemen

### The Four Conditions (ALL required):

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. MUTUAL EXCLUSION                                             │
│    Resource can only be held by one process at a time           │
├─────────────────────────────────────────────────────────────────┤
│ 2. HOLD AND WAIT                                                │
│    Process holds one resource while waiting for another         │
├─────────────────────────────────────────────────────────────────┤
│ 3. NO PREEMPTION                                                │
│    Resources can't be forcibly taken                            │
├─────────────────────────────────────────────────────────────────┤
│ 4. CIRCULAR WAIT                                                │
│    A → B → C → A (cycle in wait-for graph)                     │
└─────────────────────────────────────────────────────────────────┘
```

### Visualizing Deadlock:

```
        Thread 1                Thread 2
            │                       │
      ┌─────┴─────┐           ┌─────┴─────┐
      │ Holds A   │           │ Holds B   │
      │ Wants B   │─────────► │ Wants A   │
      └───────────┘ ◄─────────└───────────┘
                   DEADLOCK!
```

### Breaking Deadlock:

| Condition | How to Break |
|-----------|--------------|
| Mutual Exclusion | Make resources shareable (rarely possible) |
| Hold and Wait | Request ALL resources at once |
| No Preemption | Allow OS to take resources back |
| **Circular Wait** | **Order resources, always acquire in order** |

### Lock Ordering (Most Common Solution):

```c
// BAD - can deadlock
void transfer_bad(Account *from, Account *to, int amount) {
    lock(from->lock);
    lock(to->lock);
    // transfer
    unlock(to->lock);
    unlock(from->lock);
}
// Thread 1: transfer(A, B) - locks A, wants B
// Thread 2: transfer(B, A) - locks B, wants A
// DEADLOCK!

// GOOD - lock in consistent order
void transfer_good(Account *from, Account *to, int amount) {
    Account *first = (from < to) ? from : to;
    Account *second = (from < to) ? to : from;

    lock(first->lock);
    lock(second->lock);
    // transfer
    unlock(second->lock);
    unlock(first->lock);
}
// Now both threads lock A before B (by address). No deadlock!
```

---

## Chapter 7: Common Synchronization Patterns

### 1. Reader-Writer Lock

Multiple readers OR one writer:

```c
rwlock_t rw_lock;

void reader() {
    rwlock_rdlock(&rw_lock);  // Shared lock
    // Multiple readers can be here
    read_data();
    rwlock_unlock(&rw_lock);
}

void writer() {
    rwlock_wrlock(&rw_lock);  // Exclusive lock
    // Only one writer, no readers
    write_data();
    rwlock_unlock(&rw_lock);
}
```

### 2. Barrier

Wait for all threads to reach a point:

```c
barrier_t barrier;
barrier_init(&barrier, NUM_THREADS);

void worker(int id) {
    // Phase 1
    do_computation();

    barrier_wait(&barrier);  // Wait for all threads

    // Phase 2 - everyone starts together
    do_more_computation();
}
```

### 3. Monitor (High-level abstraction)

```java
// Java example - synchronized is a monitor
class BoundedBuffer {
    private List<Item> buffer = new ArrayList<>();
    private int capacity = 10;

    public synchronized void put(Item item) throws InterruptedException {
        while (buffer.size() == capacity) {
            wait();  // Release lock, sleep
        }
        buffer.add(item);
        notifyAll();  // Wake waiters
    }

    public synchronized Item get() throws InterruptedException {
        while (buffer.isEmpty()) {
            wait();
        }
        Item item = buffer.remove(0);
        notifyAll();
        return item;
    }
}
```

---

## Chapter 8: Real-World Synchronization Bugs

### Bug 1: Forgetting to Unlock

```c
void bad_function() {
    mutex_lock(&lock);
    if (error_condition) {
        return;  // BUG: lock never released!
    }
    // work
    mutex_unlock(&lock);
}

// Fix: Use RAII in C++ or try-finally
void good_function() {
    std::lock_guard<std::mutex> guard(lock);  // Auto-unlocks
    if (error_condition) {
        return;  // guard's destructor unlocks
    }
    // work
}
```

### Bug 2: Double-Checked Locking (Broken!)

```c
// BROKEN in C/C++ without memory barriers!
Singleton* get_instance() {
    if (instance == NULL) {
        lock();
        if (instance == NULL) {
            instance = new Singleton();  // BUG: may be reordered!
        }
        unlock();
    }
    return instance;
}
// Problem: CPU may reorder writes. Another thread sees non-NULL
// instance before constructor finishes.

// Fix: Use atomic or language-specific construct
std::atomic<Singleton*> instance;
```

### Bug 3: Lock Inversion (Priority Inversion)

```
High priority task   │ Wants lock held by Low
                     │ ↓
Medium priority task │ Preempts Low (doesn't need lock)
                     │
Low priority task    │ Holds lock, can't run to release it
                     │
Result: High waits for Medium (which doesn't even need the lock!)
```

**Solution:** Priority inheritance - temporarily boost Low's priority to High's.

---

## Chapter 9: Lock-Free Programming

Sometimes you can avoid locks entirely using atomic operations:

### Lock-Free Stack (Treiber Stack)

```c
struct Node {
    int value;
    Node* next;
};

atomic<Node*> top;

void push(int value) {
    Node* new_node = new Node{value, nullptr};
    Node* old_top;
    do {
        old_top = top.load();
        new_node->next = old_top;
    } while (!top.compare_exchange_weak(old_top, new_node));
}

int pop() {
    Node* old_top;
    do {
        old_top = top.load();
        if (old_top == nullptr) throw empty_error;
    } while (!top.compare_exchange_weak(old_top, old_top->next));
    int value = old_top->value;
    delete old_top;  // Careful: ABA problem!
    return value;
}
```

### The ABA Problem

```
Thread 1: pop()                    Thread 2:
  reads top = A
  reads A->next = B
                                   pop() gets A
                                   pop() gets B
                                   push(A)  // A is back!
  CAS(top, A, B) succeeds!
  But B was freed! Use-after-free!
```

**Solutions:** Hazard pointers, epoch-based reclamation, or RCU.

---

## Debugging Synchronization Issues

### Tools:

```bash
# ThreadSanitizer (compile-time)
gcc -fsanitize=thread myprogram.c
./a.out  # Reports races at runtime

# Helgrind (Valgrind tool)
valgrind --tool=helgrind ./myprogram

# Lock order checking
MALLOC_CHECK_=3 ./myprogram

# Static analysis
# clang-tidy with thread-safety annotations
```

### Thread Safety Annotations (Clang)

```c
struct Account {
    mutex lock GUARDED_BY(lock);
    int balance GUARDED_BY(lock);

    void deposit(int amount) REQUIRES(lock) {
        balance += amount;
    }
};
```

Compiler warns if you access `balance` without holding `lock`!

---

## Key Takeaways

1. **Shared mutable state is dangerous** - minimize it
2. **Use high-level constructs** when possible (channels, actors)
3. **Lock ordering prevents deadlock** - always acquire in consistent order
4. **Condition variables need while loops** - spurious wakeups happen
5. **Lock-free is hard** - use only when really necessary
6. **Test with tools** - races are hard to reproduce manually

---

## The Hierarchy of Synchronization (What to Prefer)

```
PREFER (safer, simpler)
    │
    ├── 1. No shared state (message passing, actors)
    │
    ├── 2. Immutable shared state (no synchronization needed)
    │
    ├── 3. High-level constructs (channels, concurrent collections)
    │
    ├── 4. Locks (mutex, rwlock)
    │
    ├── 5. Lock-free with atomics (CAS loops)
    │
    └── 6. Roll your own (spinlocks, memory barriers)

AVOID (complex, error-prone)
```

---

*Next deep dive: File Systems - Where Your Data Lives*
