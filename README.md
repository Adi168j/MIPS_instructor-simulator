# Cache Simulator

A Python-based interactive cache memory simulator that models key concepts in computer architecture, including direct mapping, set-associative mapping, and multiple cache replacement policies.

---

## Features

- **Two mapping types:** Direct Mapping and Set-Associative Mapping
- **Three replacement policies:** LRU (Least Recently Used), FIFO (First In First Out), and Random
- **Interactive CLI** with read, write, and memory inspection commands
- **Cache hit/miss reporting** on every memory access
- **Hex and decimal memory dump** for byte-level and block-level inspection

---

## Requirements

- Python 3.x
- No external dependencies (uses only `random` and `math` from the standard library)

---

## Usage

Run the simulator from the command line:

```bash
python mips.py
```

### Setup Prompts

On launch, you will be prompted to configure the cache:

| Prompt | Description |
|---|---|
| `Cache size (in Bytes)` | Total size of the cache (e.g., `256`) |
| `Block size (in Bytes)` | Size of each cache block (e.g., `16`) |
| `Mapping type` | `1` for Direct, `2` for Set-Associative |
| `Set size (in Bytes)` | Required only for Set-Associative mapping |
| `Replacement policy` | `1` = LRU, `2` = FIFO, `3` = Random |

### Example Configuration

```
Cache size (in Bytes): 256
Block size (in Bytes): 16
Mapping type: 2 (Set Associative)
Set size (in Bytes): 32
Replacement policy: 1 (LRU)
```

---

## Commands

Once the cache is initialized, you can interact using the following commands:

| Command | Syntax | Description |
|---|---|---|
| `Read` | `Read <address>` | Reads one byte from the given memory address |
| `Write` | `Write <address> <data>` | Writes a byte value (0–255) to the given address |
| `Print` | `Print <address> <number>` | Prints `<number>` bytes starting from `<address>` |
| `PrintBlock` | `PrintBlock <address> <number>` | Prints `<number>` cache blocks starting from `<address>` |
| `Quit` | `Quit` | Exits the simulator |

### Example Session

```
Enter command: Write 100 42
Writing 42 to address 100...
MISS! Block Index: 6
Block of 0's loaded into cache
Data written successfully

Enter command: Read 100
Reading from address 100...
HIT! Block Index: 6, Offset: 4
Data: 42

Enter command: Print 96 8
Printing 8 bytes from address 96:
Address | Data (Dec) | Data (Hex)
----------------------------------------
     96  |          0 | 0x00
    ...
    100  |         42 | 0x2A
    ...

Enter command: Quit
Exiting cache simulator...
```

---

## How It Works

### Address Decomposition

Each memory address is broken into three components depending on the mapping type:

- **Tag** — identifies which memory block is in the cache
- **Index / Set Index** — identifies which cache line or set to look in
- **Offset** — identifies the specific byte within a block

### Cache Miss Behavior

On a miss, the simulator loads a block of zeros into the cache at the target location. For set-associative misses, the replacement policy determines which existing block is evicted.

### Replacement Policies

- **LRU:** Evicts the block that was least recently accessed, tracked via timestamps
- **FIFO:** Evicts the block that has been in the cache the longest, tracked via a queue
- **Random:** Evicts a randomly chosen block from the set

---

## Project Structure

```
B23ES1004.py
├── CacheSimulator (class)
│   ├── __init__       — Initialize cache with given configuration
│   ├── get_block_index / get_tag / get_offset     — Direct mapping address helpers
│   ├── get_set_index / get_tag_set_associative    — Set-associative address helpers
│   ├── find_in_set    — Search a set for a matching tag
│   ├── get_replacement_block  — Apply replacement policy to choose eviction target
│   ├── read           — Handle a read access (hit or miss)
│   ├── write          — Handle a write access (hit or miss)
│   ├── print_bytes    — Dump bytes from cache in hex/decimal
│   └── print_blocks   — Dump full cache blocks with metadata
└── main()             — CLI entry point and command loop
```

---

## Notes

- Data values must be in the range **0–255** (one byte).
- Cache is initialized with **random data and tags** to simulate a realistic cold-start state.
- This is a **write-allocate** simulator: on a write miss, the target block is loaded before writing.
