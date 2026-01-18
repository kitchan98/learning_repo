# Deep Dive: Threading - The Art of Doing Multiple Things at Once

*From user space to kernel space, and everything in between*

---

## The Thread: A Lightweight Process

A thread is the smallest unit of execution that can be scheduled by the OS. If processes are like separate houses, threads are like roommates sharing the same house.

```
Process (single-threaded):            Process (multi-threaded):
+---------------------------+         +---------------------------+
| Code (Text)               |         | Code (Text)     SHARED    |
+---------------------------+         +---------------------------+
| Data (Globals)            |         | Data (Globals)  SHARED    |
+---------------------------+         +---------------------------+
| Heap                      |         | Heap            SHARED    |
+---------------------------+         +---------------------------+
| Stack                     |         | Stack 1 | Stack 2 | Stack 3|
+---------------------------+         +---------------------------+
| Thread of execution       |         | Thread1 | Thread2 | Thread3|
+---------------------------+         +---------------------------+

One path through code.              Multiple paths through code,
                                    sharing memory!
```

**What threads share:**
- Code section
- Data section (global variables)
- Heap (dynamically allocated memory)
- Open files and signals

**What each thread has its own:**
- Thread ID
- Program counter
- Register set
- Stack

---

## Chapter 1: User-Level vs Kernel-Level Threads

Not all threads are created equal. Some live entirely in user space, others are known to the kernel.

### User-Level Threads (ULTs)

User-level threads are managed entirely by a user-space library. The kernel has no idea they exist!

```
           User Space
    +----------------------+
    |   Application        |
    |   +------+------+    |
    |   |  T1  |  T2  |    |    Thread Library
    |   +------+------+    |    (e.g., Green Threads)
    |   |  T3  |  T4  |    |
    |   +------+------+    |
    +----------------------+
              |
              | Looks like ONE process to kernel
              v
    +----------------------+
    |   Kernel             |
    |   +--------------+   |
    |   | Process P    |   |
    |   +--------------+   |
    +----------------------+
           Kernel Space
```

**How it works:**
1. Thread library manages all thread scheduling
2. Context switches happen WITHOUT kernel involvement
3. Kernel sees only one process (one schedulable entity)

**Think of it like:** A manager (thread library) juggling tasks among workers (threads), but only one person (the process) can talk to the boss (kernel) at a time.

### Kernel-Level Threads (KLTs)

Kernel-level threads are managed by the operating system itself. The kernel maintains thread control blocks (TCBs) for each thread.

```
           User Space
    +----------------------+
    |   Application        |
    |   +------+------+    |
    |   |  T1  |  T2  |    |
    |   +------+------+    |
    +----------------------+
              |
              | Each thread is visible to kernel
              v
    +----------------------+
    |   Kernel             |
    |   +------+------+    |
    |   | TCB1 | TCB2 |    |
    |   +------+------+    |
    |   Scheduler knows    |
    |   about EACH thread  |
    +----------------------+
           Kernel Space
```

**How it works:**
1. Kernel schedules individual threads
2. Context switches require kernel involvement (system call)
3. True parallelism on multicore systems

### The Comparison Table

| Aspect | User-Level Threads | Kernel-Level Threads |
|--------|-------------------|---------------------|
| **Management** | Thread library | Operating system |
| **Kernel awareness** | None (invisible) | Full visibility |
| **Context switch** | Fast (no syscall) | Slower (syscall needed) |
| **Blocking syscall** | Blocks ALL threads | Blocks only that thread |
| **Parallelism** | No true parallelism | True multicore parallelism |
| **Portability** | Highly portable | OS-specific |
| **Creation cost** | Very cheap | More expensive |
| **Scheduling** | Application-defined | OS-defined |

### Real-World Examples

**User-Level Threads:**
- **Green Threads** (early Java, Erlang processes)
- **Goroutines** (Go language - hybrid approach)
- **GNU Portable Threads** (GNU Pth)
- **Cooperative threading** in embedded systems

**Kernel-Level Threads:**
- **POSIX Threads (Pthreads)** - Linux, macOS
- **Windows Threads** - Windows API
- **Solaris Threads** - Oracle Solaris
- **Modern Java Threads** (post Java 1.2)

### The Blocking Problem

This is the Achilles' heel of user-level threads:

```
User-Level Threads:

Thread 1: read(file)  --> System call --> BLOCKS
                              |
    +-------------------------+
    |
    v
+------------------+
| Kernel blocks    |
| the PROCESS      |     ALL THREADS FROZEN!
| (only thing it   |     T2, T3, T4 can't run
| knows about)     |     even though they're ready!
+------------------+


Kernel-Level Threads:

Thread 1: read(file)  --> System call --> BLOCKS
                              |
    +-------------------------+
    |
    v
+------------------+
| Kernel blocks    |     Only T1 frozen!
| Thread 1 ONLY    |     T2, T3, T4 continue
| Schedules T2     |     running happily.
+------------------+
```

---

## Chapter 2: Multi-threading Models

How do we map user threads to kernel threads? This is where threading models come in.

### Many-to-One Model

Many user-level threads map to a single kernel thread.

```
           User Space
    +---------------------------+
    |    T1    T2    T3    T4   |    Many user threads
    |     \    |    /     /     |
    |      \   |   /     /      |
    |       \  |  /     /       |
    |        \ | /     /        |
    |         \|/     /         |
    |          +-----+          |
    |                           |
    +---------------------------+
               |
               v
    +---------------------------+
    |          K1               |    One kernel thread
    +---------------------------+
           Kernel Space
```

**Characteristics:**
- Thread management in user space (fast!)
- One blocking call blocks everything
- No true parallelism (one kernel thread = one CPU)

**Used by:**
- Green threads (old JVM)
- GNU Portable Threads

**The analogy:** A single phone line for an entire office. Everyone shares it, but only one person can make a call at a time. If someone is on hold, nobody else can use the phone.

### One-to-One Model

Each user thread maps to a kernel thread.

```
           User Space
    +---------------------------+
    |    T1    T2    T3    T4   |    User threads
    |    |     |     |     |    |
    |    |     |     |     |    |
    +---------------------------+
         |     |     |     |
         v     v     v     v
    +---------------------------+
    |    K1    K2    K3    K4   |    Kernel threads
    +---------------------------+
           Kernel Space
```

**Characteristics:**
- True parallelism on multiprocessors
- One thread blocking doesn't affect others
- Thread creation is more expensive
- Limited by max kernel threads (system limit)

**Used by:**
- Linux (NPTL - Native POSIX Thread Library)
- Windows
- macOS

**The analogy:** Everyone in the office has their own phone line. Expensive, but nobody waits for anyone else.

### Many-to-Many Model

Multiplexes many user threads onto a smaller (or equal) number of kernel threads.

```
           User Space
    +---------------------------+
    |  T1  T2  T3  T4  T5  T6   |    Many user threads
    |   \  |   /\  |   /\  |    |
    |    \ |  /  \ |  /  \ |    |
    |     \| /    \| /    \|    |
    +---------------------------+
           |       |       |
           v       v       v
    +---------------------------+
    |       K1     K2     K3    |    Fewer kernel threads
    +---------------------------+
           Kernel Space
```

**Characteristics:**
- Best of both worlds
- User threads can exceed kernel threads
- Complex to implement
- Flexible scheduling

**Used by:**
- Solaris (prior to Solaris 9)
- HP-UX
- IRIX

**The analogy:** A pool of phone lines shared by the office. More lines than one, fewer than everyone having their own. A receptionist routes calls efficiently.

### Two-Level Model

A variation of many-to-many that also allows binding a user thread to a kernel thread.

```
           User Space
    +----------------------------------+
    |  T1  T2  T3  T4  T5    T6  T7   |
    |   \  |   /\  |  /      |   |    |
    |    \ |  /  \ | /       |   |    |    Bound threads
    |     \| /    \|/        |   |    |    (one-to-one)
    +----------------------------------+
           |       |         |   |
           v       v         v   v
    +----------------------------------+
    |       K1     K2        K3  K4   |
    +----------------------------------+
           Kernel Space
```

**Used by:**
- Solaris 8 and earlier
- HP-UX
- Tru64 UNIX

### Threading Models Comparison

```
+------------------+------------+------------+--------------+
|     Model        | Parallelism| Efficiency | Complexity   |
+------------------+------------+------------+--------------+
| Many-to-One      |    None    |    High    |     Low      |
| One-to-One       |    Full    |   Medium   |     Low      |
| Many-to-Many     | Flexible   |    High    |    High      |
| Two-Level        | Flexible   |    High    |   Highest    |
+------------------+------------+------------+--------------+
```

### Modern Reality

Most modern systems use **One-to-One**:
- **Linux NPTL** (since kernel 2.6): One-to-One
- **Windows**: One-to-One
- **macOS**: One-to-One
- **FreeBSD**: One-to-One

**Why?** Multicore CPUs made true parallelism essential. The overhead of kernel threads became acceptable. Simplicity won.

---

## Chapter 3: Thread Libraries

Now let's get practical. How do you actually create threads?

### POSIX Threads (Pthreads)

The standard for UNIX-like systems. Defined by IEEE POSIX 1003.1c.

```c
#include <pthread.h>
#include <stdio.h>

// Thread function - this is what the thread will execute
void* say_hello(void* arg) {
    int id = *(int*)arg;
    printf("Hello from thread %d!\n", id);
    return NULL;
}

int main() {
    pthread_t threads[3];
    int thread_ids[3] = {1, 2, 3};

    // Create 3 threads
    for (int i = 0; i < 3; i++) {
        int result = pthread_create(
            &threads[i],      // Thread handle
            NULL,             // Attributes (NULL = default)
            say_hello,        // Function to execute
            &thread_ids[i]    // Argument to function
        );
        if (result != 0) {
            perror("Thread creation failed");
            return 1;
        }
    }

    // Wait for all threads to complete
    for (int i = 0; i < 3; i++) {
        pthread_join(threads[i], NULL);
    }

    printf("All threads completed!\n");
    return 0;
}
```

Compile with: `gcc -pthread program.c -o program`

**Key Pthread Functions:**

```
+----------------------+----------------------------------------+
| Function             | Purpose                                |
+----------------------+----------------------------------------+
| pthread_create()     | Create a new thread                    |
| pthread_join()       | Wait for thread to terminate           |
| pthread_exit()       | Terminate calling thread               |
| pthread_self()       | Get current thread's ID                |
| pthread_equal()      | Compare two thread IDs                 |
| pthread_detach()     | Detach thread (auto-cleanup on exit)   |
| pthread_cancel()     | Request thread cancellation            |
+----------------------+----------------------------------------+
```

### Windows Threads

Windows has its own threading API as part of the Win32 API.

```c
#include <windows.h>
#include <stdio.h>

// Thread function for Windows
DWORD WINAPI ThreadFunc(LPVOID lpParam) {
    int id = *(int*)lpParam;
    printf("Hello from thread %d!\n", id);
    return 0;
}

int main() {
    HANDLE threads[3];
    DWORD threadIds[3];
    int params[3] = {1, 2, 3};

    // Create 3 threads
    for (int i = 0; i < 3; i++) {
        threads[i] = CreateThread(
            NULL,           // Security attributes
            0,              // Stack size (0 = default)
            ThreadFunc,     // Thread function
            &params[i],     // Parameter to thread function
            0,              // Creation flags
            &threadIds[i]   // Thread ID output
        );
        if (threads[i] == NULL) {
            printf("Thread creation failed\n");
            return 1;
        }
    }

    // Wait for all threads
    WaitForMultipleObjects(3, threads, TRUE, INFINITE);

    // Cleanup
    for (int i = 0; i < 3; i++) {
        CloseHandle(threads[i]);
    }

    printf("All threads completed!\n");
    return 0;
}
```

### Java Threads

Java provides built-in thread support - no external library needed!

**Method 1: Extending Thread class**

```java
class MyThread extends Thread {
    private int id;

    public MyThread(int id) {
        this.id = id;
    }

    @Override
    public void run() {
        System.out.println("Hello from thread " + id + "!");
    }
}

public class ThreadExample {
    public static void main(String[] args) throws InterruptedException {
        Thread[] threads = new Thread[3];

        // Create and start threads
        for (int i = 0; i < 3; i++) {
            threads[i] = new MyThread(i + 1);
            threads[i].start();
        }

        // Wait for all threads
        for (Thread t : threads) {
            t.join();
        }

        System.out.println("All threads completed!");
    }
}
```

**Method 2: Implementing Runnable (preferred)**

```java
class MyRunnable implements Runnable {
    private int id;

    public MyRunnable(int id) {
        this.id = id;
    }

    @Override
    public void run() {
        System.out.println("Hello from thread " + id + "!");
    }
}

public class RunnableExample {
    public static void main(String[] args) throws InterruptedException {
        Thread[] threads = new Thread[3];

        for (int i = 0; i < 3; i++) {
            threads[i] = new Thread(new MyRunnable(i + 1));
            threads[i].start();
        }

        for (Thread t : threads) {
            t.join();
        }
    }
}
```

**Method 3: Lambda expressions (Java 8+)**

```java
public class LambdaThreads {
    public static void main(String[] args) throws InterruptedException {
        Thread[] threads = new Thread[3];

        for (int i = 0; i < 3; i++) {
            final int id = i + 1;
            threads[i] = new Thread(() -> {
                System.out.println("Hello from thread " + id + "!");
            });
            threads[i].start();
        }

        for (Thread t : threads) {
            t.join();
        }
    }
}
```

### Comparison: Thread Libraries

```
+----------------+------------+------------+---------------+
| Feature        | Pthreads   | Windows    | Java          |
+----------------+------------+------------+---------------+
| Platform       | UNIX/Linux | Windows    | Cross-platform|
| Language       | C          | C/C++      | Java          |
| Create         | pthread_   | Create     | new Thread()  |
|                | create()   | Thread()   | .start()      |
| Wait           | pthread_   | WaitFor... | .join()       |
|                | join()     | Object()   |               |
| Terminate      | pthread_   | Exit       | return/       |
|                | exit()     | Thread()   | exception     |
| Thread-local   | pthread_   | TlsAlloc() | ThreadLocal<T>|
|                | key_create |            |               |
+----------------+------------+------------+---------------+
```

---

## Chapter 4: Thread Pools

Creating and destroying threads is expensive. What if you need to handle thousands of short tasks? Enter the thread pool.

### Why Thread Pools?

```
WITHOUT Thread Pool:
+--------+    +--------+    +--------+    +--------+
| Task 1 |    | Task 2 |    | Task 3 |    | Task 4 |
+--------+    +--------+    +--------+    +--------+
    |             |             |             |
    v             v             v             v
 Create        Create        Create        Create
 Thread 1      Thread 2      Thread 3      Thread 4
    |             |             |             |
    v             v             v             v
  Work          Work          Work          Work
    |             |             |             |
    v             v             v             v
 Destroy       Destroy       Destroy       Destroy
 Thread 1      Thread 2      Thread 3      Thread 4

Cost: 4 creates + 4 destroys = 8 expensive operations


WITH Thread Pool:
                    +------------------+
                    |   TASK QUEUE     |
                    | [T1][T2][T3][T4] |
                    +--------+---------+
                             |
                             v
    +----------+----------+----------+
    | Worker 1 | Worker 2 | Worker 3 |
    +----------+----------+----------+
         |          |          |
         v          v          v
      Forever    Forever    Forever
       Loop       Loop       Loop

Cost: 3 creates (once) + 0 destroys = 3 operations total!
```

### How Thread Pools Work

```
+----------------------------------------------------------------+
|                       THREAD POOL                               |
|                                                                 |
|  +------------------+         +---------------------------+     |
|  |    Task Queue    | <------ |   submit(task)            |     |
|  | +--+ +--+ +--+   |         | (Producer adds tasks)     |     |
|  | |T1| |T2| |T3|   |         +---------------------------+     |
|  | +--+ +--+ +--+   |                                           |
|  +--------+---------+                                           |
|           |                                                     |
|           | dequeue()                                           |
|           v                                                     |
|  +--------+---------+---------+--------+                        |
|  |   W1   |   W2   |   W3   |   W4   |  Worker Threads         |
|  | (busy) | (busy) | (idle) | (idle) |  (Consumers)            |
|  +--------+---------+---------+--------+                        |
|                                                                 |
|  Pool maintains:                                                |
|  - Fixed number of worker threads                               |
|  - Bounded or unbounded task queue                              |
|  - Synchronization primitives                                   |
+----------------------------------------------------------------+
```

### Thread Pool Implementation (Pseudocode)

```c
struct ThreadPool {
    Thread workers[NUM_WORKERS];
    Queue<Task> taskQueue;
    Mutex queueLock;
    ConditionVariable taskAvailable;
    bool shutdown;
};

// Worker thread function
void worker_loop(ThreadPool* pool) {
    while (true) {
        // Wait for task
        lock(pool->queueLock);
        while (pool->taskQueue.isEmpty() && !pool->shutdown) {
            wait(pool->taskAvailable, pool->queueLock);
        }

        if (pool->shutdown && pool->taskQueue.isEmpty()) {
            unlock(pool->queueLock);
            return;
        }

        Task task = pool->taskQueue.dequeue();
        unlock(pool->queueLock);

        // Execute task
        task.execute();
    }
}

// Submit a task
void submit(ThreadPool* pool, Task task) {
    lock(pool->queueLock);
    pool->taskQueue.enqueue(task);
    signal(pool->taskAvailable);  // Wake one worker
    unlock(pool->queueLock);
}
```

### Java ExecutorService Example

```java
import java.util.concurrent.*;

public class ThreadPoolExample {
    public static void main(String[] args) throws InterruptedException {
        // Create a pool with 4 threads
        ExecutorService pool = Executors.newFixedThreadPool(4);

        // Submit 10 tasks
        for (int i = 1; i <= 10; i++) {
            final int taskId = i;
            pool.submit(() -> {
                System.out.println("Task " + taskId +
                    " running on " + Thread.currentThread().getName());
                try {
                    Thread.sleep(1000);  // Simulate work
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                }
            });
        }

        // Shutdown and wait
        pool.shutdown();
        pool.awaitTermination(1, TimeUnit.MINUTES);
        System.out.println("All tasks completed!");
    }
}

/*
Output might be:
Task 1 running on pool-1-thread-1
Task 2 running on pool-1-thread-2
Task 3 running on pool-1-thread-3
Task 4 running on pool-1-thread-4
Task 5 running on pool-1-thread-1  <-- Thread reused!
Task 6 running on pool-1-thread-2
...
*/
```

### Thread Pool Benefits

| Without Pool | With Pool |
|--------------|-----------|
| Thread creation per task | Threads created once |
| Unbounded thread creation | Fixed number of threads |
| System can be overwhelmed | Controlled resource usage |
| Higher latency (creation time) | Lower latency (thread ready) |
| Memory spikes | Predictable memory usage |

### Choosing Pool Size

**CPU-bound tasks:**
```
Optimal threads = Number of CPU cores

Why? More threads = more context switching, no benefit
```

**I/O-bound tasks:**
```
Optimal threads = Number of cores * (1 + Wait time / Compute time)

Why? While one thread waits for I/O, others can use CPU
```

**Example:** 4 cores, tasks spend 80% waiting for I/O:
```
Threads = 4 * (1 + 0.8/0.2) = 4 * 5 = 20 threads
```

---

## Chapter 5: Remote Procedure Call (RPC)

How do distributed systems communicate? One popular answer is RPC - making remote calls look like local function calls.

### What is RPC?

```
Traditional Local Call:                Remote Procedure Call:

+------------------+                   +------------------+
|    Client        |                   |    Client        |
|                  |                   |                  |
| result = add(5,3)|                   | result = add(5,3)| <-- Looks the same!
|        |         |                   |        |         |
|        v         |                   |        v         |
|  +------------+  |                   |  +------------+  |
|  | add(a,b)   |  |                   |  | Client Stub|  | <-- But calls stub
|  | return a+b |  |                   |  +-----+------+  |
|  +------------+  |                   |        |         |
|        |         |                   +--------|---------|
|        v         |                            | Network |
|     result=8     |                   +--------|---------|
+------------------+                   |        v         |
                                       |  +------------+  |
    Same machine                       |  |Server Stub |  |
                                       |  +-----+------+  |
                                       |        |         |
                                       |        v         |
                                       |  +------------+  |
                                       |  | add(a,b)   |  | <-- Real function
                                       |  | return a+b |  |     on server
                                       |  +------------+  |
                                       |        |         |
                                       +------------------+
                                           Server Machine
```

### The RPC Flow

```
                          CLIENT MACHINE                                    SERVER MACHINE
    +---------------------------------------------------------------+   +---------------------------------------------------------------+
    |                                                               |   |                                                               |
    |  1. Client calls:     add(5, 3)                               |   |                                                               |
    |          |                                                    |   |                                                               |
    |          v                                                    |   |                                                               |
    |  +---------------+                                            |   |                                                               |
    |  | CLIENT STUB   |  2. Marshal parameters                     |   |                                                               |
    |  | (Proxy)       |     (serialize to bytes)                   |   |                                                               |
    |  +-------+-------+                                            |   |                                                               |
    |          |                                                    |   |                                                               |
    |          v                                                    |   |                                                               |
    |  +---------------+                                            |   |                                                               |
    |  | RPC Runtime   |  3. Send request message                   |   |                                                               |
    |  +-------+-------+                                            |   |                                                               |
    |          |                                                    |   |                                                               |
    +----------|----------------------------------------------------+   +----------|------------------------------------------------+
               |                                                                    |
               |    +-------------------------------------------------+             |
               +--> |     N E T W O R K    (TCP/UDP/HTTP)             | ----------->+
                    +-------------------------------------------------+             |
               +<-------------------------------------------------------------------|
               |                                                                    |
    +----------|----------------------------------------------------+   +----------|------------------------------------------------+
    |          |                                                    |   |          |                                                |
    |          v                                                    |   |          v                                                |
    |  +---------------+                                            |   |  +---------------+                                        |
    |  | RPC Runtime   |  7. Receive response                       |   |  | RPC Runtime   |  4. Receive request                    |
    |  +-------+-------+                                            |   |  +-------+-------+                                        |
    |          |                                                    |   |          |                                                |
    |          v                                                    |   |          v                                                |
    |  +---------------+                                            |   |  +---------------+                                        |
    |  | CLIENT STUB   |  8. Unmarshal result                       |   |  | SERVER STUB   |  5. Unmarshal parameters               |
    |  | (Proxy)       |     (deserialize)                          |   |  | (Skeleton)    |     (deserialize)                      |
    |  +-------+-------+                                            |   |  +-------+-------+                                        |
    |          |                                                    |   |          |                                                |
    |          v                                                    |   |          v                                                |
    |  9. Return to caller: 8                                       |   |  +---------------+                                        |
    |                                                               |   |  | ACTUAL FUNC   |  6. Execute: add(5,3) = 8              |
    +---------------------------------------------------------------+   |  | int add(a,b)  |     Marshal result, send response      |
                                                                        |  +---------------+                                        |
                                                                        +---------------------------------------------------------------+
```

### Key Components

**Stub (Client-side proxy):**
- Looks like the real function to the client
- Marshals (serializes) parameters
- Sends request over network
- Unmarshals (deserializes) response

**Skeleton (Server-side stub):**
- Receives incoming requests
- Unmarshals parameters
- Calls the actual function
- Marshals and sends response

**Marshalling/Unmarshalling:**

```
Marshalling (Serializing):

    Object/Parameters           Network Bytes
    +------------------+        +------------------+
    | function: "add"  |  --->  | 0x0A 0x03 "add"  |
    | param1: 5        |        | 0x05             |
    | param2: 3        |        | 0x03             |
    +------------------+        +------------------+

    Convert complex types to byte stream that can
    travel over network.


Unmarshalling (Deserializing):

    Network Bytes               Object/Parameters
    +------------------+        +------------------+
    | 0x0A 0x03 "add"  |  --->  | function: "add"  |
    | 0x05             |        | param1: 5        |
    | 0x03             |        | param2: 3        |
    +------------------+        +------------------+

    Reconstruct objects from byte stream.
```

### How RPC Relates to Threads

RPC and threading are deeply intertwined on the server side:

```
Server with Thread Pool handling RPC:

    +------------------------------------------------------------------+
    |                         RPC SERVER                                |
    |                                                                   |
    |   Incoming         +-------------+      +------------------+      |
    |   Requests  -----> | Request     | ---> | Thread Pool      |      |
    |   (Network)        | Queue       |      |                  |      |
    |                    +-------------+      | +--+ +--+ +--+   |      |
    |                                         | |W1| |W2| |W3|   |      |
    |                                         | +--+ +--+ +--+   |      |
    |                                         +------------------+      |
    |                                               |                   |
    |   Each worker thread:                        |                   |
    |   1. Picks request from queue                v                   |
    |   2. Unmarshals parameters         +-----------------+           |
    |   3. Calls actual function         | Service Methods |           |
    |   4. Marshals response             | add(), sub()... |           |
    |   5. Sends response                +-----------------+           |
    |   6. Returns to pool                                             |
    +------------------------------------------------------------------+
```

**Why threads in RPC?**

1. **Concurrency:** Handle multiple clients simultaneously
2. **Blocking calls:** While one request waits for I/O, others can proceed
3. **Scalability:** Thread pool limits resource usage
4. **Parallelism:** Utilize multiple CPU cores

### Simple RPC Example (Python with xmlrpc)

**Server:**
```python
from xmlrpc.server import SimpleXMLRPCServer
import threading

def add(a, b):
    print(f"Computing {a} + {b} on thread {threading.current_thread().name}")
    return a + b

def multiply(a, b):
    print(f"Computing {a} * {b} on thread {threading.current_thread().name}")
    return a * b

# Create server
server = SimpleXMLRPCServer(("localhost", 8000))
server.register_function(add, "add")
server.register_function(multiply, "multiply")

print("RPC Server running on port 8000...")
server.serve_forever()
```

**Client:**
```python
import xmlrpc.client

# Connect to server
proxy = xmlrpc.client.ServerProxy("http://localhost:8000/")

# Make RPC calls - look like local function calls!
result1 = proxy.add(5, 3)        # Returns 8
result2 = proxy.multiply(4, 7)   # Returns 28

print(f"5 + 3 = {result1}")
print(f"4 * 7 = {result2}")
```

### Modern RPC Frameworks

| Framework | Company | Transport | Serialization | Language Support |
|-----------|---------|-----------|---------------|------------------|
| gRPC | Google | HTTP/2 | Protocol Buffers | Many |
| Thrift | Apache | TCP | Thrift Binary | Many |
| JSON-RPC | - | HTTP | JSON | Many |
| XML-RPC | - | HTTP | XML | Many |
| Dubbo | Alibaba | TCP | Hessian/JSON | Java-focused |

### RPC Semantics: What happens on failure?

```
+----------------+--------------------------------------------------+
| Semantic       | Behavior                                         |
+----------------+--------------------------------------------------+
| At-most-once   | Server detects duplicate, returns cached result  |
|                | Request executed 0 or 1 time                     |
+----------------+--------------------------------------------------+
| At-least-once  | Client retries until success                     |
|                | Request may execute multiple times               |
|                | OK for idempotent operations (e.g., read)        |
+----------------+--------------------------------------------------+
| Exactly-once   | Hardest to achieve! Requires distributed         |
|                | transaction protocols                            |
+----------------+--------------------------------------------------+
```

---

## Key Takeaways

1. **User-level threads** are fast but can't exploit multiple cores; **kernel-level threads** enable true parallelism but with more overhead.

2. **One-to-One** is the dominant threading model today - simplicity and multicore CPUs won.

3. **Thread pools** eliminate the overhead of thread creation/destruction - essential for handling many short-lived tasks.

4. **RPC** makes distributed computing feel like local function calls through stubs, marshalling, and network transport.

5. **Threading and RPC go together** - servers use thread pools to handle concurrent RPC requests efficiently.

6. **Choose your threading model** based on your workload:
   - I/O-bound: More threads than cores
   - CPU-bound: Threads equal to cores
   - Many short tasks: Use a thread pool

---

## Quick Reference

```
Thread Creation:
+-------------+------------------------+------------------------+
| Library     | Create                 | Wait                   |
+-------------+------------------------+------------------------+
| Pthreads    | pthread_create()       | pthread_join()         |
| Windows     | CreateThread()         | WaitForSingleObject()  |
| Java        | new Thread().start()   | thread.join()          |
+-------------+------------------------+------------------------+

Threading Models:
+---------------+----------+-------------+----------+
| Model         | User:Kernel | Parallelism | Blocking |
+---------------+----------+-------------+----------+
| Many-to-One   |    N:1     |    None     | Blocks all |
| One-to-One    |    1:1     |    Full     | Independent|
| Many-to-Many  |    M:N     |  Flexible   | Depends    |
+---------------+----------+-------------+----------+

Thread Pool Sizing:
+-------------+----------------------------------------+
| Workload    | Formula                                |
+-------------+----------------------------------------+
| CPU-bound   | threads = num_cores                    |
| I/O-bound   | threads = cores * (1 + wait/compute)   |
+-------------+----------------------------------------+
```

---

*Next deep dive: Storage & I/O - From Spinning Rust to Flash Memory*
