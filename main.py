"""
CPU Simulator — CS104 Computer Architecture Portfolio Project
Simulates the fetch-decode-execute cycle of a MIPS-like processor.
"""

import sys

from memory_bus import MemoryBus
from cache import Cache
from cpu import CPU


def main():
    instruction_file = sys.argv[1] if len(sys.argv) > 1 else "data/instruction_input.txt"

    print("=" * 50)
    print("  CPU SIMULATOR")
    print("=" * 50)
    print(f"\nProgram: {instruction_file}")

    print("\n[1/3] Initialising the Memory Bus...")
    memory_bus = MemoryBus()
    memory_bus.load_from_file("data/data_input.txt")

    print("\n[2/3] Attaching the Cache...")
    cache = Cache(memory_bus)

    print("\n[3/3] Loading instructions into the CPU...")
    cpu = CPU(cache)
    cpu.load_instructions(instruction_file)

    memory_bus.display()

    print("=" * 50)
    print("  STARTING EXECUTION")
    print("=" * 50)

    cpu.run()

    print("=" * 50)
    print("  FINAL STATE")
    print("=" * 50)

    cpu.display_registers()
    memory_bus.display()
    cache.stats()


if __name__ == "__main__":
    main()