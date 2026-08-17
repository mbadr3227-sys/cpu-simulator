class Cache:
    """A small, fast layer that sits between the CPU and the Memory Bus."""

    def __init__(self, memory_bus):
        self.memory_bus = memory_bus
        self.storage = {}
        self.enabled = False
        self.hits = 0
        self.misses = 0

    def set_mode(self, code):
        """CACHE instruction: 0 = off, 1 = on, 2 = flush."""
        if code == 0:
            self.enabled = False
            print("[Cache] Disabled.")
        elif code == 1:
            self.enabled = True
            print("[Cache] Enabled.")
        elif code == 2:
            self.storage.clear()
            print("[Cache] Flushed.")
        else:
            print(f"[Cache] Unknown cache code: {code}")

    def read(self, address):
        """Checks the cache first, then falls back to the memory bus."""
        if not self.enabled:
            return self.memory_bus.read(address)

        if address in self.storage:
            self.hits += 1
            print(f"[Cache] HIT   address {address} -> {self.storage[address]}")
            return self.storage[address]

        self.misses += 1
        print(f"[Cache] MISS  address {address}")
        value = self.memory_bus.read(address)
        self.storage[address] = value
        return value

    def write(self, address, value):
        """Write-through: updates both the cache and the memory bus."""
        if self.enabled:
            self.storage[address] = value
            print(f"[Cache] UPDATE address {address} <- {value}")
        self.memory_bus.write(address, value)

    def stats(self):
        """Prints how well the cache performed."""
        total = self.hits + self.misses
        rate = (self.hits / total * 100) if total > 0 else 0
        print(f"\n[Cache] Hits: {self.hits} | Misses: {self.misses} | Hit rate: {rate:.1f}%")