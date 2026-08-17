class CPU:
    """Simulates a simple MIPS-like CPU with 8 registers."""

    def __init__(self, cache):
        self.cache = cache
        self.registers = [0] * 8      # R0 .. R7
        self.pc = 0                   # Program Counter (byte address)
        self.instructions = []
        self.running = True

    # ---------- loading ----------

    def load_instructions(self, filepath):
        """Reads instruction_input.txt into a list of [name, args...]."""
        with open(filepath, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split(",")
                name = parts[0].strip().upper()
                args = [p.strip() for p in parts[1:] if p.strip() and p.strip() != ";"]
                self.instructions.append([name, args])
        print(f"[CPU] Loaded {len(self.instructions)} instructions.\n")

    # ---------- helpers ----------

    def reg_index(self, name):
        """Turns 'R3' into 3."""
        return int(name[1:])

    def get(self, name):
        return self.registers[self.reg_index(name)]

    def set(self, name, value):
        index = self.reg_index(name)
        if index == 0:
            return               # R0 is always zero in MIPS
        self.registers[index] = value

    # ---------- the main loop ----------

    def run(self):
        while self.running:
            index = self.pc // 4              # byte address -> list index

            if index < 0 or index >= len(self.instructions):
                print(f"[CPU] PC {self.pc} is outside the program. Halting.")
                break

            name, args = self.instructions[index]
            print(f"\n[FETCH ] PC={self.pc} -> {name} {','.join(args)}")
            self.pc += 4                      # move to the next instruction first
            self.execute(name, args)

        print("\n[CPU] Execution finished.")

    def execute(self, name, args):
        print(f"[DECODE] {name}")

        if name == "ADD":
            rd, rs, rt = args
            self.set(rd, self.get(rs) + self.get(rt))
            print(f"[EXEC  ] {rd} = {self.get(rs)} + {self.get(rt)} = {self.get(rd)}")

        elif name == "ADDI":
            rt, rs, immd = args
            self.set(rt, self.get(rs) + int(immd))
            print(f"[EXEC  ] {rt} = {self.get(rs)} + {immd} = {self.get(rt)}")

        elif name == "SUB":
            rd, rs, rt = args
            self.set(rd, self.get(rs) - self.get(rt))
            print(f"[EXEC  ] {rd} = {self.get(rd)}")

        elif name == "SLT":
            rd, rs, rt = args
            self.set(rd, 1 if self.get(rs) < self.get(rt) else 0)
            print(f"[EXEC  ] {rd} = {self.get(rd)}")

        elif name == "BNE":
            rs, rt, offset = args
            if self.get(rs) != self.get(rt):
                self.pc = self.pc + (int(offset) * 4)
                print(f"[EXEC  ] Branch taken -> PC={self.pc}")
            else:
                print("[EXEC  ] Branch not taken")

        elif name == "J":
            target = int(args[0])
            self.pc = target * 4
            print(f"[EXEC  ] Jump -> PC={self.pc}")

        elif name == "JAL":
            target = int(args[0])
            self.registers[7] = self.pc
            self.pc = target * 4
            print(f"[EXEC  ] Jump and link -> PC={self.pc}, R7={self.registers[7]}")

        elif name == "LW":
            rt, location = args
            offset, base = location.replace(")", "").split("(")
            address = self.get(base) + int(offset)
            self.set(rt, self.cache.read(address))
            print(f"[EXEC  ] {rt} = MEM[{address}] = {self.get(rt)}")

        elif name == "SW":
            rt, location = args
            offset, base = location.replace(")", "").split("(")
            address = self.get(base) + int(offset)
            self.cache.write(address, self.get(rt))
            print(f"[EXEC  ] MEM[{address}] = {self.get(rt)}")

        elif name == "CACHE":
            self.cache.set_mode(int(args[0]))

        elif name == "HALT":
            self.running = False
            print("[EXEC  ] HALT")

        else:
            print(f"[ERROR ] Unknown instruction: {name}")

    def display_registers(self):
        print("\n--- Registers ---")
        for i, value in enumerate(self.registers):
            print(f"  R{i} : {value}")
        print("-----------------")