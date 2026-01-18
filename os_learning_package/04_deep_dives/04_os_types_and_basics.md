# Deep Dive: OS Types and Fundamentals - The Many Flavors of Operating Systems

*From punch cards to smartphones - how operating systems evolved to serve different masters*

---

## The Big Picture

Not all operating systems are created equal. A pacemaker has very different needs than your laptop, and a supercomputer cluster has different needs than your smartphone. Let's explore the zoo of operating systems!

```
The OS Family Tree:
                                    ┌──────────────────────┐
                                    │   Operating System   │
                                    └──────────┬───────────┘
                                               │
        ┌──────────────┬───────────┬───────────┼───────────┬───────────┬───────────┐
        ▼              ▼           ▼           ▼           ▼           ▼           ▼
   ┌─────────┐   ┌──────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐
   │  Batch  │   │  Time-   │ │  Real-  │ │Distribu-│ │ Network │ │ Mobile  │ │Embedded │
   │   OS    │   │ Sharing  │ │  Time   │ │  ted    │ │   OS    │ │   OS    │ │   OS    │
   └─────────┘   └──────────┘ └─────────┘ └─────────┘ └─────────┘ └─────────┘ └─────────┘
       │              │            │            │           │           │           │
    1950s-60s     1960s-now     1970s-now    1980s-now   1980s-now   2000s-now   Always!
```

---

## Chapter 1: Batch Operating Systems

### The Grandfather of All Operating Systems

Imagine you're in 1960. There's ONE computer on your entire campus. It costs millions. You can't just "run your program" - you submit a job on **punch cards** and wait hours (or days!) for results.

```
The Batch Processing Flow:

User 1    User 2    User 3
  │         │         │
  ▼         ▼         ▼
┌─────┐   ┌─────┐   ┌─────┐
│Job 1│   │Job 2│   │Job 3│  (punch cards or tape)
└──┬──┘   └──┬──┘   └──┬──┘
   │         │         │
   └────────┬┘─────────┘
            │
            ▼
   ┌─────────────────┐
   │   Job Queue     │ ← Operator collects jobs
   │  ┌───┬───┬───┐  │
   │  │ 1 │ 2 │ 3 │  │
   │  └───┴───┴───┘  │
   └────────┬────────┘
            │
            ▼
   ┌─────────────────┐
   │    COMPUTER     │ ← Processes jobs one by one
   │   (very busy)   │
   └────────┬────────┘
            │
            ▼
   ┌─────────────────┐
   │   Print Output  │ ← Results on paper!
   │  (hours later)  │
   └─────────────────┘
```

### Characteristics:
- **No user interaction** once job starts
- **Jobs batched** for efficiency (similar jobs grouped)
- **Sequential execution** - one job at a time
- **Long turnaround time** - submit Monday, get results Wednesday

### SPOOLing: The First Optimization

**S**imultaneous **P**eripheral **O**perations **O**n-**L**ine

The Problem: CPUs are FAST. Card readers and printers are SLOW.

```
Without SPOOLing:
┌─────────────────────────────────────────────────────────────────┐
│ CPU:  [IDLE][IDLE][IDLE][WORK][IDLE][IDLE][IDLE][WORK]...       │
│                ↑ waiting for slow card reader   ↑ waiting for   │
│                                                   printer       │
│ Efficiency: ~5%                                                 │
└─────────────────────────────────────────────────────────────────┘

With SPOOLing:
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   Card Reader ─────► ┌──────────┐                               │
│   (reads ahead)      │   DISK   │ ◄────── Printer               │
│                      │  Buffer  │         (prints from disk)    │
│                      └─────┬────┘                               │
│                            │                                    │
│   CPU: [WORK][WORK][WORK][WORK][WORK][WORK]...                  │
│        (reads from disk buffer, writes to disk buffer)          │
│                                                                 │
│   Efficiency: ~90%+                                             │
└─────────────────────────────────────────────────────────────────┘
```

SPOOLing allows the CPU to stay busy while I/O happens in the background. Modern print queues are descendants of this idea!

---

## Chapter 2: Time-Sharing / Multiprogramming OS

### The Revolution: Everyone Gets a Slice!

Instead of one job at a time, why not switch between jobs so fast that everyone *thinks* they have the computer to themselves?

```
Multiprogramming - Keep CPU Busy:

┌─────────────────────────────────────────────────────────────────┐
│ Process 1: [RUN][WAIT I/O     ][RUN  ][WAIT I/O    ][RUN]      │
│                                                                 │
│ Process 2:      [RUN   ][WAIT I/O     ][RUN       ][WAIT]      │
│                                                                 │
│ Process 3:            [RUN][WAIT][RUN    ][WAIT I/O   ][RUN]   │
│                                                                 │
│ CPU Usage: ████████████████████████████████████████████████     │
│            (always doing something!)                            │
└─────────────────────────────────────────────────────────────────┘

Time-Sharing - Fair Slices:

Time:     0    10    20    30    40    50    60    70    80 (ms)
          │     │     │     │     │     │     │     │     │
User 1:   █████ ─────────── █████ ─────────── █████ ──────
User 2:   ───── █████ ───── ───── █████ ───── ───── █████
User 3:   ───── ───── █████ ───── ───── █████ ───── ─────
                                        ▲
                                        │
                              "Feels instant to each user!"
```

### The Key Ideas:

1. **Multiprogramming**: Load multiple programs in memory simultaneously
2. **Time-sharing**: Give each user a small time slice (quantum)
3. **Context switching**: Save/restore state when switching processes
4. **Interactive response**: Sub-second response times

### Example: UNIX Time-Sharing

```
Terminal 1           Terminal 2           Terminal 3
    │                    │                    │
    ▼                    ▼                    ▼
┌─────────────────────────────────────────────────────┐
│              UNIX Time-Sharing System               │
│                                                     │
│  ┌─────────────────────────────────────────────┐   │
│  │            Process Scheduler                 │   │
│  │  ┌───────┐ ┌───────┐ ┌───────┐              │   │
│  │  │shell 1│ │shell 2│ │shell 3│  ...         │   │
│  │  └───────┘ └───────┘ └───────┘              │   │
│  │       ↑         ↑         ↑                 │   │
│  │       └─────────┴─────────┴── Round Robin   │   │
│  └─────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘

Each user runs their own shell, unaware of others!
```

---

## Chapter 3: Distributed Operating Systems

### Multiple Computers, One Illusion

A distributed OS makes a cluster of machines look like ONE computer.

```
What the user sees:
┌─────────────────────────────────────────────┐
│         ONE POWERFUL COMPUTER               │
│                                             │
│    $ run my_big_job                         │
│    Processing... done!                      │
└─────────────────────────────────────────────┘

What actually exists:
                    ┌─────────────────────────────────────────────────┐
                    │             NETWORK (invisible)                  │
                    └──────────────────────┬──────────────────────────┘
                                           │
     ┌──────────────────┬──────────────────┼──────────────────┬────────────────────┐
     │                  │                  │                  │                    │
     ▼                  ▼                  ▼                  ▼                    ▼
┌─────────┐       ┌─────────┐       ┌─────────┐       ┌─────────┐           ┌─────────┐
│ Node 1  │       │ Node 2  │       │ Node 3  │       │ Node 4  │    ...    │ Node N  │
│ (part of│       │ (part of│       │ (part of│       │ (part of│           │ (part of│
│   job)  │       │   job)  │       │   job)  │       │   job)  │           │   job)  │
└─────────┘       └─────────┘       └─────────┘       └─────────┘           └─────────┘
```

### Key Features:

| Feature | Description |
|---------|-------------|
| **Transparency** | Users don't know (or care) which machine runs their code |
| **Resource sharing** | All machines' CPUs, memory, storage available to all |
| **Fault tolerance** | System keeps running if some nodes fail |
| **Scalability** | Add more machines = more power |

### Challenges:

```
The Distributed Systems Headaches:

1. NETWORK LATENCY
   Local memory: 100 nanoseconds
   Remote node:  100,000,000 nanoseconds (100ms)
                 (1 million times slower!)

2. PARTIAL FAILURE
   ┌─────────┐     ┌─────────┐     ┌─────────┐
   │ Node 1  │ ──► │ Node 2  │ ──► │ Node 3  │
   │  (OK)   │     │ (DEAD!) │     │  (OK?)  │
   └─────────┘     └─────────┘     └─────────┘

   Is Node 2 dead? Or just slow? Is Node 3 orphaned?

3. CLOCK SYNCHRONIZATION
   Node 1 clock: 10:00:00.000
   Node 2 clock: 10:00:00.050  (50ms ahead - which event came first?)
```

### Examples:
- **Google's infrastructure** (GFS, Spanner)
- **Hadoop/HDFS**
- **Research systems**: Amoeba, Plan 9

---

## Chapter 4: Real-Time Operating Systems (RTOS)

### When Deadlines Are Life or Death

A real-time OS must respond within **guaranteed time bounds**. It's not about being fast - it's about being **predictable**.

```
The Real-Time Guarantee:

                    ┌─────────────────────────────────────────────┐
                    │ Event Occurs          Response MUST happen  │
                    │      │                  before deadline      │
                    │      │                        │              │
                    │      ▼◄───── Deadline ───────►▼              │
  Time: ───────────┬──────────────────────────────────────────────►
                   │                                               │
                   │  ◄─── Response Time (bounded!) ───►           │
                   │                                               │
                    └─────────────────────────────────────────────┘
```

### Hard vs Soft Real-Time:

```
┌─────────────────────────────────────────────────────────────────┐
│                    HARD REAL-TIME                                │
│                                                                  │
│  Missing a deadline = SYSTEM FAILURE                             │
│                                                                  │
│  Examples:                                                       │
│  ┌────────────────┐ ┌────────────────┐ ┌────────────────┐       │
│  │   Pacemaker    │ │   Anti-lock    │ │    Aircraft    │       │
│  │                │ │     Brakes     │ │    Controls    │       │
│  │ Miss deadline? │ │ Miss deadline? │ │ Miss deadline? │       │
│  │  Patient dies  │ │  Crash occurs  │ │ Plane crashes  │       │
│  └────────────────┘ └────────────────┘ └────────────────┘       │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    SOFT REAL-TIME                                │
│                                                                  │
│  Missing a deadline = DEGRADED QUALITY                           │
│                                                                  │
│  Examples:                                                       │
│  ┌────────────────┐ ┌────────────────┐ ┌────────────────┐       │
│  │  Video Player  │ │  Voice Call    │ │  Online Game   │       │
│  │                │ │    (VoIP)      │ │                │       │
│  │ Miss deadline? │ │ Miss deadline? │ │ Miss deadline? │       │
│  │ Frame dropped  │ │ Audio glitch   │ │ Lag/stutter    │       │
│  │  (annoying)    │ │  (annoying)    │ │  (annoying)    │       │
│  └────────────────┘ └────────────────┘ └────────────────┘       │
└─────────────────────────────────────────────────────────────────┘
```

### RTOS Scheduling:

Unlike regular OSes that optimize for throughput or fairness, RTOS optimizes for **meeting deadlines**.

```
Rate Monotonic Scheduling (RMS):
Higher frequency tasks get higher priority

Task A: Period = 10ms (runs every 10ms)  → Priority: HIGH
Task B: Period = 25ms (runs every 25ms)  → Priority: MEDIUM
Task C: Period = 50ms (runs every 50ms)  → Priority: LOW

Timeline:
0    5    10   15   20   25   30   35   40   45   50 (ms)
│    │    │    │    │    │    │    │    │    │    │
A────     A────     A────     A────     A────     A────
     B─────────          B─────────          B─────────
                              C─────────────────────────
```

### Examples:
- **VxWorks** (Mars rovers, Boeing 787)
- **FreeRTOS** (embedded systems)
- **QNX** (cars, medical devices)
- **RTLinux** (Linux with real-time patches)

---

## Chapter 5: Network Operating Systems

### Sharing Resources Across the Wire

Unlike distributed OS (which hides the network), a network OS lets users **explicitly access** remote resources.

```
Network Operating System:

┌───────────────────────────────────────────────────────────────┐
│                        NETWORK                                 │
└───────────────────────────────────────────────────────────────┘
         │              │              │              │
         ▼              ▼              ▼              ▼
   ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐
   │Workstation│   │Workstation│   │  File    │   │  Print   │
   │   (Win)   │   │  (Linux) │   │  Server  │   │  Server  │
   └──────────┘   └──────────┘   └──────────┘   └──────────┘
        │                              │
        │                              │
        └───────── "Map drive Z:\ ─────┘
                    to \\fileserver\share"
```

### Key Services:

```
┌─────────────────────────────────────────────────────────────────┐
│                   Network OS Services                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  FILE SHARING              PRINTER SHARING                      │
│  ┌─────────────┐           ┌─────────────┐                      │
│  │   NFS/SMB   │           │ Print Queue │                      │
│  │   Shares    │           │  (network)  │                      │
│  └─────────────┘           └─────────────┘                      │
│                                                                 │
│  REMOTE LOGIN              DIRECTORY SERVICES                   │
│  ┌─────────────┐           ┌─────────────┐                      │
│  │  SSH/RDP/   │           │ LDAP/Active │                      │
│  │  Telnet    │           │  Directory  │                      │
│  └─────────────┘           └─────────────┘                      │
│                                                                 │
│  NAME RESOLUTION           EMAIL SERVICES                       │
│  ┌─────────────┐           ┌─────────────┐                      │
│  │    DNS      │           │  SMTP/IMAP  │                      │
│  └─────────────┘           └─────────────┘                      │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Network OS vs Distributed OS:

| Aspect | Network OS | Distributed OS |
|--------|------------|----------------|
| User awareness | User knows resources are remote | User thinks it's all local |
| Access method | Explicit (mount, connect) | Transparent (just access) |
| Administration | Each machine managed separately | Single system image |
| Examples | Windows Server, Novell NetWare | Amoeba, Plan 9 |

---

## Chapter 6: Mobile Operating Systems

### Pocket Computers with Special Needs

Mobile OS must handle unique challenges: battery, touch, cellular, sensors, app stores.

```
Mobile OS Unique Concerns:

┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   POWER                    CONNECTIVITY                         │
│   ┌─────────┐              ┌─────────┐                          │
│   │ Battery │              │ WiFi +  │                          │
│   │ Limited │              │ Cellular│                          │
│   │         │              │ + BT    │                          │
│   └─────────┘              └─────────┘                          │
│   "Aggressive sleep!"      "Handle transitions!"                │
│                                                                 │
│   SECURITY                 TOUCH UI                             │
│   ┌─────────┐              ┌─────────┐                          │
│   │ Sandbox │              │ Gesture │                          │
│   │  Apps   │              │ Events  │                          │
│   └─────────┘              └─────────┘                          │
│   "Apps can't touch        "Different input model!"            │
│    each other!"                                                 │
│                                                                 │
│   SENSORS                  APP LIFECYCLE                        │
│   ┌─────────┐              ┌─────────┐                          │
│   │GPS,Accel│              │ Kill bg │                          │
│   │Gyro,Cam │              │  apps!  │                          │
│   └─────────┘              └─────────┘                          │
│   "Rich input!"            "Aggressive memory mgmt!"            │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Mobile App Lifecycle:

```
Android Activity Lifecycle:

                     ┌───────────────┐
                     │   onCreate()  │ ← App starting
                     └───────┬───────┘
                             ▼
                     ┌───────────────┐
                     │   onStart()   │ ← Becoming visible
                     └───────┬───────┘
                             ▼
                     ┌───────────────┐
            ┌───────►│  onResume()   │◄───────┐
            │        └───────┬───────┘        │
            │                │                │
            │         USER INTERACTING        │
            │                │                │
            │                ▼                │
            │        ┌───────────────┐        │
            │        │   onPause()   │────────┘
            │        └───────┬───────┘   (another app in front)
            │                ▼
            │        ┌───────────────┐
            └────────│   onStop()    │ ← Not visible
                     └───────┬───────┘
                             ▼
                     ┌───────────────┐
                     │  onDestroy()  │ ← App killed
                     └───────────────┘
                             │
                             ▼
                   (Process may be killed
                    anytime to free memory!)
```

### Examples:
- **Android** (Linux kernel based)
- **iOS** (XNU kernel, Darwin based)
- **HarmonyOS** (Huawei)

---

## Chapter 7: Embedded Operating Systems

### Invisible Computers Everywhere

Your car has 100+ computers. Your microwave has one. Your thermostat, your router, your TV remote - all embedded systems.

```
Where Embedded Systems Hide:

┌─────────────────────────────────────────────────────────────────┐
│                          YOUR CAR                                │
│                                                                 │
│  Engine Control    ┌───┐      Anti-lock Brakes    ┌───┐        │
│  Unit (ECU)        │ECU│      System              │ABS│        │
│                    └───┘                          └───┘        │
│                                                                 │
│  Infotainment  ┌───────────┐   Power Windows  ┌───┐ ┌───┐      │
│  System        │  Android  │                  │ μC│ │ μC│      │
│                │   Auto    │                  └───┘ └───┘      │
│                └───────────┘                                    │
│                                                                 │
│  100+ embedded processors in a modern car!                      │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                         YOUR HOME                                │
│                                                                 │
│  Smart Thermostat    WiFi Router      Smart TV                  │
│  ┌─────────────┐    ┌──────────┐    ┌──────────────┐           │
│  │ FreeRTOS    │    │ Linux    │    │ Tizen/WebOS  │           │
│  └─────────────┘    └──────────┘    └──────────────┘           │
│                                                                 │
│  Washing Machine     Microwave        Smoke Detector            │
│  ┌─────────────┐    ┌──────────┐    ┌──────────────┐           │
│  │ Bare metal  │    │Simple μC │    │ Bare metal   │           │
│  └─────────────┘    └──────────┘    └──────────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

### Embedded OS Constraints:

```
Resource Comparison:

                        Desktop         Mobile          Embedded
                        ───────         ──────          ────────
RAM                     16+ GB          4-8 GB          KB to MB
Storage                 512+ GB         64-256 GB       KB to MB
CPU                     Multi-GHz       Multi-GHz       MHz
Power                   Unlimited       Battery         μWatts-Watts
Cost sensitivity        Low             Medium          EXTREME
Real-time needs         No              Soft            Often Hard
```

### Types of Embedded OS:

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  BARE METAL (No OS)                                             │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Your code runs directly on hardware                      │   │
│  │ Super simple, super constrained                          │   │
│  │ Example: Simple sensors, toys                            │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  RTOS (Real-Time OS)                                            │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Minimal OS with scheduling, timing guarantees            │   │
│  │ FreeRTOS, Zephyr, VxWorks                                │   │
│  │ Example: Industrial controllers, automotive              │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  EMBEDDED LINUX                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Full Linux, stripped down                                │   │
│  │ Good for devices with more resources                     │   │
│  │ Example: Routers, smart TVs, Raspberry Pi                │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Chapter 8: Comparison Table - All OS Types

```
┌──────────────────┬─────────────┬─────────────┬─────────────┬─────────────┐
│    OS Type       │ Interaction │  Response   │ Key Focus   │  Example    │
│                  │             │    Time     │             │             │
├──────────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
│ Batch            │ None        │ Hours/Days  │ Throughput  │ IBM OS/360  │
├──────────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
│ Time-Sharing     │ Interactive │ Seconds     │ Fairness    │ UNIX, Linux │
├──────────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
│ Real-Time (Hard) │ Reactive    │ Microsecs   │ Deadlines   │ VxWorks     │
├──────────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
│ Real-Time (Soft) │ Interactive │ Millisecs   │ QoS         │ RTLinux     │
├──────────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
│ Distributed      │ Transparent │ Variable    │ Scalability │ Plan 9      │
├──────────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
│ Network          │ Explicit    │ Variable    │ Resource    │ Windows     │
│                  │             │             │ Sharing     │ Server      │
├──────────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
│ Mobile           │ Touch       │ Immediate   │ Battery &   │ Android,iOS │
│                  │             │             │ UX          │             │
├──────────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
│ Embedded         │ Minimal/    │ Varies      │ Cost &      │ FreeRTOS    │
│                  │ None        │             │ Size        │             │
└──────────────────┴─────────────┴─────────────┴─────────────┴─────────────┘
```

---

## Chapter 9: Dispatcher vs Scheduler - The Dynamic Duo

Many students confuse these. Let's clear it up with an analogy:

### The Restaurant Analogy

```
┌─────────────────────────────────────────────────────────────────┐
│                     THE RESTAURANT                               │
│                                                                 │
│  SCHEDULER = Host/Hostess                                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ "Let me check my list... Table for Johnson? You're next!"│   │
│  │                                                          │   │
│  │ Decides WHO gets seated next based on:                   │   │
│  │   - Reservation time                                     │   │
│  │   - Party size                                           │   │
│  │   - VIP status                                           │   │
│  │   - How long they've been waiting                        │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  DISPATCHER = Server who actually seats you                     │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ "Right this way, here are your menus, your server will  │   │
│  │  be right with you..."                                   │   │
│  │                                                          │   │
│  │ Actually PERFORMS the seating:                           │   │
│  │   - Walks you to the table                               │   │
│  │   - Pulls out chairs                                     │   │
│  │   - Hands over menus                                     │   │
│  │   - Gets you settled                                     │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### The Technical View:

```
┌─────────────────────────────────────────────────────────────────┐
│                        SCHEDULER                                 │
│                                                                 │
│  "Which process should run next?"                               │
│                                                                 │
│  Input: Ready Queue                                             │
│  Output: Selected Process                                       │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Ready Queue:                                             │   │
│  │                                                          │   │
│  │  [P1: priority=5] [P2: priority=10] [P3: priority=3]     │   │
│  │         │                │                  │            │   │
│  │         └────────────────┴──────────────────┘            │   │
│  │                          │                               │   │
│  │              ┌───────────▼───────────┐                   │   │
│  │              │  Scheduling Algorithm │                   │   │
│  │              │  (FCFS, SJF, Priority,│                   │   │
│  │              │   Round Robin, etc.)  │                   │   │
│  │              └───────────┬───────────┘                   │   │
│  │                          │                               │   │
│  │                          ▼                               │   │
│  │              "P2 should run next!"                       │   │
│  │                                                          │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  Types:                                                         │
│  - Long-term (Job scheduler): Which jobs enter the system       │
│  - Medium-term (Swapper): Which processes stay in memory        │
│  - Short-term (CPU scheduler): Which ready process gets CPU     │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘

                              │
                              │ "Run P2"
                              ▼

┌─────────────────────────────────────────────────────────────────┐
│                        DISPATCHER                                │
│                                                                 │
│  "Give CPU control to the selected process."                    │
│                                                                 │
│  Input: Selected Process (from scheduler)                       │
│  Output: Process running on CPU                                 │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                                                          │   │
│  │  Step 1: Context Switch                                  │   │
│  │  ┌─────────────────────────────────────────────────┐    │   │
│  │  │ Save current process state to PCB                │    │   │
│  │  │   - Program Counter                              │    │   │
│  │  │   - Registers                                    │    │   │
│  │  │   - Stack Pointer                                │    │   │
│  │  └─────────────────────────────────────────────────┘    │   │
│  │                                                          │   │
│  │  Step 2: Switch to User Mode                             │   │
│  │  ┌─────────────────────────────────────────────────┐    │   │
│  │  │ Kernel mode → User mode                          │    │   │
│  │  └─────────────────────────────────────────────────┘    │   │
│  │                                                          │   │
│  │  Step 3: Jump to New Process                             │   │
│  │  ┌─────────────────────────────────────────────────┐    │   │
│  │  │ Load P2's state from PCB                         │    │   │
│  │  │ Set Program Counter to P2's location             │    │   │
│  │  │ P2 is now running!                               │    │   │
│  │  └─────────────────────────────────────────────────┘    │   │
│  │                                                          │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Dispatch Latency

The time from when the scheduler decides to when the new process actually runs.

```
                    Scheduler          Dispatcher
                     Decides             Finishes
                        │                   │
Time: ─────────────────┼───────────────────┼────────────────────►
                        │                   │
                        │◄─ Dispatch Latency ─►│
                        │                   │
                        │   Consists of:    │
                        │   1. Save old state (context switch)
                        │   2. Load new state
                        │   3. Mode switch (kernel → user)
                        │   4. Jump to new location
                        │                   │
                        │   Typically: 1-100 microseconds
                        │   (want this as LOW as possible!)
```

### Quick Comparison:

| Aspect | Scheduler | Dispatcher |
|--------|-----------|------------|
| **Function** | Decides WHICH process | Gives control TO that process |
| **Frequency** | Less frequent | Every context switch |
| **Complexity** | High (algorithms) | Low (mechanism) |
| **Contains** | Queues, algorithms | Context switch code |
| **Output** | "Run process P" | *Process P is now running* |

---

## Chapter 10: The Boot Process - From Power Button to Desktop

### What Happens When You Press Power?

Your computer goes through an elaborate dance before you see anything useful.

```
THE BOOT SEQUENCE
═══════════════════════════════════════════════════════════════════

                    ┌─────────────────────┐
                    │  You press POWER    │
                    └──────────┬──────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────┐
│  STAGE 1: HARDWARE INITIALIZATION (BIOS/UEFI)                    │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │                                                            │  │
│  │  Power-On Self-Test (POST)                                 │  │
│  │  ┌──────────────────────────────────────────────────────┐ │  │
│  │  │ 1. CPU starts executing at reset vector (0xFFFFFFF0) │ │  │
│  │  │ 2. BIOS/UEFI firmware loads from flash ROM           │ │  │
│  │  │ 3. Hardware checks:                                   │ │  │
│  │  │    - RAM test (beep codes if failure!)               │ │  │
│  │  │    - CPU check                                        │ │  │
│  │  │    - Keyboard, display initialization                 │ │  │
│  │  │ 4. Enumerate devices (PCI, USB, etc.)                │ │  │
│  │  └──────────────────────────────────────────────────────┘ │  │
│  │                                                            │  │
│  │  BIOS vs UEFI:                                             │  │
│  │  ┌────────────────────┐    ┌────────────────────────────┐ │  │
│  │  │      BIOS          │    │          UEFI              │ │  │
│  │  │  (Legacy, 1981)    │    │    (Modern, 2005+)         │ │  │
│  │  ├────────────────────┤    ├────────────────────────────┤ │  │
│  │  │ 16-bit real mode   │    │ 32/64-bit mode             │ │  │
│  │  │ 1MB address limit  │    │ Full memory access         │ │  │
│  │  │ MBR (2TB limit)    │    │ GPT (9.4 ZB limit)        │ │  │
│  │  │ No secure boot     │    │ Secure boot support        │ │  │
│  │  │ Text-based setup   │    │ GUI possible               │ │  │
│  │  └────────────────────┘    └────────────────────────────┘ │  │
│  │                                                            │  │
│  └────────────────────────────────────────────────────────────┘  │
└───────────────────────────────────┬──────────────────────────────┘
                                    │
                                    ▼
┌──────────────────────────────────────────────────────────────────┐
│  STAGE 2: BOOTLOADER (GRUB, Windows Boot Manager, etc.)          │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │                                                            │  │
│  │  BIOS/UEFI reads bootloader from disk:                     │  │
│  │                                                            │  │
│  │  BIOS Mode:                    UEFI Mode:                  │  │
│  │  ┌────────────────────┐       ┌────────────────────────┐  │  │
│  │  │ Read first 512     │       │ Read EFI partition     │  │  │
│  │  │ bytes (MBR)        │       │ Load .efi file         │  │  │
│  │  │ Jump to bootloader │       │ (e.g., grubx64.efi)    │  │  │
│  │  └────────────────────┘       └────────────────────────┘  │  │
│  │                                                            │  │
│  │  GRUB (Grand Unified Bootloader):                          │  │
│  │  ┌──────────────────────────────────────────────────────┐ │  │
│  │  │                                                      │ │  │
│  │  │  ┌──────────────────────────────────────────────┐   │ │  │
│  │  │  │           GNU GRUB  version 2.06             │   │ │  │
│  │  │  ├──────────────────────────────────────────────┤   │ │  │
│  │  │  │  Ubuntu                                      │   │ │  │
│  │  │  │  Ubuntu (recovery mode)                      │   │ │  │
│  │  │  │  Windows Boot Manager                        │   │ │  │
│  │  │  │  Memory Test                                 │   │ │  │
│  │  │  └──────────────────────────────────────────────┘   │ │  │
│  │  │                                                      │ │  │
│  │  │  1. Display menu (or auto-select after timeout)      │ │  │
│  │  │  2. Load kernel image from disk (/boot/vmlinuz)      │ │  │
│  │  │  3. Load initial ramdisk (initrd/initramfs)          │ │  │
│  │  │  4. Pass control to kernel with parameters           │ │  │
│  │  │                                                      │ │  │
│  │  └──────────────────────────────────────────────────────┘ │  │
│  │                                                            │  │
│  └────────────────────────────────────────────────────────────┘  │
└───────────────────────────────────┬──────────────────────────────┘
                                    │
                                    ▼
┌──────────────────────────────────────────────────────────────────┐
│  STAGE 3: KERNEL LOADING & INITIALIZATION                        │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │                                                            │  │
│  │  Kernel takes over:                                        │  │
│  │                                                            │  │
│  │  1. Decompress kernel (if compressed)                      │  │
│  │     vmlinuz → vmlinux (the 'z' means zipped!)             │  │
│  │                                                            │  │
│  │  2. Setup CPU modes                                        │  │
│  │     Real mode → Protected mode → Long mode (64-bit)        │  │
│  │                                                            │  │
│  │  3. Initialize essential subsystems:                       │  │
│  │     ┌────────────────────────────────────────────────────┐│  │
│  │     │ • Memory management (page tables)                  ││  │
│  │     │ • Interrupt handlers (IDT)                         ││  │
│  │     │ • Scheduler                                        ││  │
│  │     │ • Device detection                                 ││  │
│  │     └────────────────────────────────────────────────────┘│  │
│  │                                                            │  │
│  │  4. Mount initramfs (temporary root filesystem)            │  │
│  │     Contains modules needed to mount real root             │  │
│  │                                                            │  │
│  │  5. Load necessary drivers from initramfs                  │  │
│  │     (disk drivers, filesystem drivers, etc.)               │  │
│  │                                                            │  │
│  │  6. Mount real root filesystem                             │  │
│  │     pivot_root or switch_root                              │  │
│  │                                                            │  │
│  │  7. Execute /sbin/init (or systemd)                        │  │
│  │                                                            │  │
│  └────────────────────────────────────────────────────────────┘  │
└───────────────────────────────────┬──────────────────────────────┘
                                    │
                                    ▼
┌──────────────────────────────────────────────────────────────────┐
│  STAGE 4: INIT SYSTEM (systemd, SysVinit, etc.)                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │                                                            │  │
│  │  PID 1 - The Mother of All Processes                       │  │
│  │                                                            │  │
│  │  Traditional SysVinit:           Modern systemd:           │  │
│  │  ┌──────────────────────┐       ┌───────────────────────┐ │  │
│  │  │ Sequential startup   │       │ Parallel startup      │ │  │
│  │  │                      │       │                       │ │  │
│  │  │ /etc/rc.d/rc3.d/     │       │ Units & dependencies: │ │  │
│  │  │ S01network           │       │                       │ │  │
│  │  │ S02sshd              │       │ network.target        │ │  │
│  │  │ S03mysql             │       │     │                 │ │  │
│  │  │ S04apache            │       │     ├── sshd.service  │ │  │
│  │  │ ...                  │       │     ├── mysql.service │ │  │
│  │  │                      │       │     └── apache.service│ │  │
│  │  │ (one by one)         │       │ (in parallel!)        │ │  │
│  │  └──────────────────────┘       └───────────────────────┘ │  │
│  │                                                            │  │
│  │  Startup sequence:                                         │  │
│  │  ┌──────────────────────────────────────────────────────┐ │  │
│  │  │ 1. Mount filesystems (/etc/fstab)                    │ │  │
│  │  │ 2. Start system services (daemons)                   │ │  │
│  │  │ 3. Network configuration                             │ │  │
│  │  │ 4. Start login services (getty, sshd)                │ │  │
│  │  │ 5. Start display manager (gdm, lightdm) if GUI       │ │  │
│  │  └──────────────────────────────────────────────────────┘ │  │
│  │                                                            │  │
│  └────────────────────────────────────────────────────────────┘  │
└───────────────────────────────────┬──────────────────────────────┘
                                    │
                                    ▼
                    ┌─────────────────────────────┐
                    │     LOGIN PROMPT / GUI      │
                    │                             │
                    │   Ready for user!           │
                    └─────────────────────────────┘
```

### Boot Timeline:

```
Power On                                                     Login Ready
    │                                                              │
    ▼                                                              ▼
────┬──────────┬───────────────┬─────────────────┬────────────────┬───►
    │          │               │                 │                │
    │ BIOS/UEFI│   Bootloader  │     Kernel      │   Init System  │
    │  (~2-5s) │    (~1-3s)    │    (~3-10s)     │    (~5-30s)    │
    │          │               │                 │                │
    │ POST     │ Load kernel   │ Initialize hw   │ Start services │
    │ Find boot│ Show menu     │ Mount root      │ Network        │
    │ device   │ Load initrd   │ Start init      │ Login manager  │
    │          │               │                 │                │
    ◄──────────────────────── Total: 10-60 seconds ─────────────────►
              (SSDs and systemd have made this much faster!)
```

### The initramfs/initrd Story:

```
Why do we need initramfs?

Problem:
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  Kernel needs to mount root filesystem                          │
│                                                                 │
│  BUT: Root might be on:                                         │
│    - RAID array (need RAID driver)                              │
│    - Encrypted disk (need crypto modules)                       │
│    - Network (need network + NFS drivers)                       │
│    - Exotic filesystem (need filesystem driver)                 │
│                                                                 │
│  CHICKEN & EGG: Need drivers from disk, but can't read disk!    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘

Solution: initramfs
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  Boot:                                                          │
│  ┌─────────────┐      ┌─────────────┐      ┌─────────────┐     │
│  │ Bootloader  │ ───► │  initramfs  │ ───► │  Real root  │     │
│  │ loads kernel│      │ (in RAM)    │      │ filesystem  │     │
│  │ + initramfs │      │             │      │             │     │
│  └─────────────┘      └─────────────┘      └─────────────┘     │
│                              │                                  │
│                              │ Contains:                        │
│                              │ - Essential drivers              │
│                              │ - Scripts to find real root      │
│                              │ - Tools (busybox)                │
│                              │ - Crypto/RAID setup              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### systemd Targets (Runlevels Reimagined):

```
Traditional Runlevels:          systemd Targets:
┌─────────────────────┐        ┌─────────────────────────────┐
│ 0 - Halt            │        │ poweroff.target             │
│ 1 - Single user     │   ═══► │ rescue.target               │
│ 3 - Multi-user CLI  │        │ multi-user.target           │
│ 5 - Multi-user GUI  │        │ graphical.target            │
│ 6 - Reboot          │        │ reboot.target               │
└─────────────────────┘        └─────────────────────────────┘

Common systemd commands:
$ systemctl get-default          # What target boots by default?
$ systemctl set-default graphical.target
$ systemctl list-units           # What's running?
$ systemctl status sshd          # Check a service
$ systemctl start/stop/restart nginx
$ journalctl -b                  # View boot logs
```

---

## Key Takeaways

1. **Different needs, different OSes** - A pacemaker needs an RTOS, your laptop needs time-sharing
2. **Batch systems pioneered SPOOLing** - The grandfather of async I/O
3. **Time-sharing gives illusion of dedicated computer** - Context switching at high speed
4. **Real-time is about predictability, not speed** - Hard RT: miss deadline = failure
5. **Distributed OS hides complexity** - Multiple machines look like one
6. **Mobile OS juggles unique constraints** - Battery, touch, sensors, app lifecycle
7. **Embedded systems are everywhere** - More computers in your car than on your desk
8. **Scheduler decides, Dispatcher executes** - Brain vs muscles
9. **Boot is a carefully choreographed dance** - BIOS/UEFI → Bootloader → Kernel → Init

---

## Fun Facts

- The first **UNIX time-sharing system** (1969) ran on a PDP-7 with 8KB of RAM
- **VxWorks** has run on Mars (Curiosity, Perseverance rovers) and won't crash!
- Your car's **ECU** (Engine Control Unit) makes thousands of decisions per second
- **systemd** was controversial - it replaced decades of UNIX tradition in ~5 years
- The **Nintendo Switch** runs on a modified **FreeBSD** kernel
- Most **WiFi routers** run Linux - your "dumb" router is actually a computer!

---

*Next deep dive: File Systems - Where Your Data Actually Lives*
