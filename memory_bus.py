class MemoryBus:
    """Simulates the main memory of the CPU."""

    def __init__(self):
        self.memory = {}

    def load_from_file(self, filepath):
        """Reads data_input.txt and fills the memory."""
        with open(filepath, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                binary_address, value = line.split(",")
                address = int(binary_address, 2)
                self.memory[address] = int(value)
        print(f"[MemoryBus] Loaded {len(self.memory)} memory locations.")

    def read(self, address):
        """Returns the value at an address, or 0 if never set."""
        value = self.memory.get(address, 0)
        print(f"[MemoryBus] READ  address {address} -> {value}")
        return value

    def write(self, address, value):
        """Stores a value at an address."""
        self.memory[address] = value
        print(f"[MemoryBus] WRITE address {address} <- {value}")

    def display(self):
        """Prints the whole memory, sorted by address."""
        print("\n--- Memory Bus Contents ---")
        for address in sorted(self.memory):
            print(f"  {address:>4} : {self.memory[address]}")
        print("---------------------------\n")