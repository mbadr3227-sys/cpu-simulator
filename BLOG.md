# The Bug That Didn't Crash: Building a CPU Simulator in Python

I spent an evening building a CPU simulator in Python — a program that reads
assembly instructions, executes them one at a time, and prints what happens
inside the processor at each stage. It was the portfolio project for the
computer architecture unit of my Codecademy CS path.

The interesting part wasn't getting it working. It was the twenty minutes
where it *looked* like it was working and wasn't.

## The shape of the thing

A CPU, stripped down to its essentials, is a loop:

1. **Fetch** the instruction at the address in the program counter
2. **Decode** it into an operation and its operands
3. **Execute** it
4. Repeat

That's it. Everything else — pipelining, branch prediction, out-of-order
execution — is an optimisation on top of that loop. So my simulator is
literally a `while` loop with a large `if/elif` chain inside it.

I split the design across three classes:

- **`MemoryBus`** — a dictionary mapping integer addresses to values. The
  input file gives addresses in binary (`00000101,2`), so it converts them
  on load with `int(binary_string, 2)`.
- **`Cache`** — sits between the CPU and memory. Serves reads it has seen
  before, passes the rest down, and counts hits and misses.
- **`CPU`** — eight registers, a program counter, and the instruction set.

The constraint I set for myself: the CPU never touches the memory bus
directly. Every read and write goes through the cache. When the cache is
switched off it becomes a transparent pass-through. That mirrors real
hardware, where the CPU has no idea whether a value came from L1 or from
RAM — it just asks and waits.

## Program counters count in bytes

The first thing that caught me out is that a program counter doesn't count
instructions. It counts *bytes*.

Each instruction in this architecture is four bytes wide, so instruction
number three lives at address 12, not address 3. Jumping to "target 8" means
setting the PC to 32. My instruction list is a Python list indexed 0, 1, 2,
so every fetch needs a conversion:

```python
index = self.pc // 4
```

This felt like pointless bookkeeping until I hit the branch instructions,
where it stops being bookkeeping and starts being the whole problem.

## The bug

I wrote a small assembly program to exercise the instruction set: a loop
that walks through memory addresses 1 to 7, sums the values, and stores the
result. The expected answer was 36.

I ran it. No errors. No stack trace. Clean exit.

```
R3 : 0
100 : 0
[Cache] Hits: 0 | Misses: 7 | Hit rate: 0.0%
```

Zero. But not a *crashing* zero — a confident, well-formatted, entirely
wrong zero. The loop had clearly run: seven cache misses meant seven memory
reads had happened. The values were being fetched. They just weren't being
added to anything.

The culprit was one character:

```
BNE,R4,R0,2
```

Here's the subtlety. In my fetch loop I advance the program counter *before*
executing the instruction:

```python
name, args = self.instructions[index]
self.pc += 4          # advance first
self.execute(name, args)
```

That isn't an arbitrary choice — it's how real hardware behaves. The PC
increments during the fetch stage, while the instruction is still being
decoded. By the time the branch actually executes, the PC is already pointing
at the *next* instruction.

Which means a branch offset is relative to `PC + 4`, not to the branch itself.
An offset of 2 doesn't skip forward two instructions from the branch — it
skips forward two from the one *after* it. My loop was jumping clean over the
`LW` that loaded each value. Every iteration, faithfully, read nothing and
added nothing.

Changing the 2 to a 1 fixed it:

```
R3 : 36
100 : 36
[Cache] Hits: 6 | Misses: 8 | Hit rate: 42.9%
```

## Why this one stuck with me

I've had plenty of bugs that announce themselves. A `KeyError`, an
`IndexError`, a stack trace pointing at the exact line. Those are
inconvenient, not hard.

This one was different in kind. Every individual component was correct. The
memory bus loaded correctly. The cache counted correctly. The branch
instruction did exactly what the ISA specification said it should. The *bug
was in my assembly program*, not in my simulator — I had written the machine
correctly and then fed it a program that was subtly wrong, and the machine
had done precisely what I told it to.

That's the thing about writing at this level. There's no type system, no
linter, no runtime check standing between an intention and a wrong answer.
The processor doesn't know what you meant. It executes what's there.

Modern assemblers hide this specific problem entirely — you write a label,
`loop:`, and the assembler computes the offset for you. I understand *why*
that abstraction exists now in a way I didn't before, which is a different
kind of understanding than reading that it exists.

## What I'd add next

The simulator handles a single-cycle model: each instruction completes fully
before the next one is fetched. Real processors overlap these stages in a
pipeline, which is where branch prediction becomes necessary — you don't know
whether a branch is taken until it has been executed, but you've already
fetched the next two instructions.

Modelling that properly would mean tracking stalls and flushes, and would let
the simulator report something more interesting than a cache hit rate. That
feels like the natural next project.

---

*Source code: [github.com/mbadr3227-sys/cpu-simulator](https://github.com/mbadr3227-sys/cpu-simulator)*