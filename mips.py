import random
import math

class CacheSimulator:
    def __init__(self, cache_size, block_size, mapping_type, set_size=None, replacement_policy="LRU"):
        
        self.cache_size = cache_size
        self.block_size = block_size
        self.num_blocks = cache_size // block_size
        self.mapping_type = mapping_type
        self.replacement_policy = replacement_policy
        
        # Initialize cache with random values
        self.cache = [[random.randint(0, 255) for _ in range(block_size)] 
                      for _ in range(self.num_blocks)]
        
        # Valid bits for each cache block
        self.valid = [True] * self.num_blocks
        
        # Tag array to store address tags
        self.tags = [random.randint(0, 1000) for _ in range(self.num_blocks)]
        
        if mapping_type == "set_associative":
            if set_size is None:
                raise ValueError("Set size must be specified for set associative mapping")
            self.set_size = set_size
            self.blocks_per_set = set_size // block_size
            self.num_sets = self.num_blocks // self.blocks_per_set
            
            # Metadata for replacement policies
            if replacement_policy == "LRU":
                # Store access time for each block
                self.access_time = [[0 for _ in range(self.blocks_per_set)] 
                                   for _ in range(self.num_sets)]
                self.time_counter = 0
            elif replacement_policy == "FIFO":
                # Store insertion order
                self.fifo_queue = [list(range(self.blocks_per_set)) 
                                  for _ in range(self.num_sets)]
        else:
            # For direct mapping, metadata for replacement
            if replacement_policy == "LRU":
                self.access_time = [0] * self.num_blocks
                self.time_counter = 0
        
        print(f"Cache initialized successfully!")
        print(f"Cache Size: {cache_size} Bytes")
        print(f"Block Size: {block_size} Bytes")
        print(f"Number of Blocks: {self.num_blocks}")
        print(f"Mapping: {mapping_type}")
        if mapping_type == "set_associative":
            print(f"Set Size: {set_size} Bytes")
            print(f"Blocks per Set: {self.blocks_per_set}")
            print(f"Number of Sets: {self.num_sets}")
        print(f"Replacement Policy: {replacement_policy}")
        print()
    
    def get_block_index(self, address):
        """Calculate block index from address"""
        return (address // self.block_size) % self.num_blocks
    
    def get_tag(self, address):
        """Calculate tag from address"""
        return address // (self.block_size * self.num_blocks)
    
    def get_offset(self, address):
        """Calculate offset within block"""
        return address % self.block_size
    
    def get_set_index(self, address):
        """Calculate set index for set associative mapping"""
        return (address // self.block_size) % self.num_sets
    
    def get_tag_set_associative(self, address):
        """Calculate tag for set associative mapping"""
        return address // (self.block_size * self.num_sets)
    
    def find_in_set(self, set_index, tag):
        """Find if tag exists in given set, return block index or -1"""
        start_block = set_index * self.blocks_per_set
        for i in range(self.blocks_per_set):
            block_idx = start_block + i
            if self.valid[block_idx] and self.tags[block_idx] == tag:
                return block_idx
        return -1
    
    def get_replacement_block(self, set_index):
        """Get block to replace based on replacement policy"""
        start_block = set_index * self.blocks_per_set
        
        if self.replacement_policy == "LRU":
            # Find block with minimum access time
            min_time = float('inf')
            replace_idx = 0
            for i in range(self.blocks_per_set):
                if self.access_time[set_index][i] < min_time:
                    min_time = self.access_time[set_index][i]
                    replace_idx = i
            return start_block + replace_idx
        
        elif self.replacement_policy == "FIFO":
            # Get first in queue and move to end
            replace_idx = self.fifo_queue[set_index].pop(0)
            self.fifo_queue[set_index].append(replace_idx)
            return start_block + replace_idx
        
        else:  # Random
            replace_idx = random.randint(0, self.blocks_per_set - 1)
            return start_block + replace_idx
    
    def read(self, address):
        """Read one byte from given address"""
        print(f"\nReading from address {address}...")
        
        if self.mapping_type == "direct":
            block_idx = self.get_block_index(address)
            tag = self.get_tag(address)
            offset = self.get_offset(address)
            
            # Check for hit
            if self.valid[block_idx] and self.tags[block_idx] == tag:
                print(f"HIT! Block Index: {block_idx}, Offset: {offset}")
                data = self.cache[block_idx][offset]
                
                # Update LRU
                if self.replacement_policy == "LRU":
                    self.time_counter += 1
                    self.access_time[block_idx] = self.time_counter
                
                print(f"Data: {data}")
                return data
            else:
                print(f"MISS! Block Index: {block_idx}")
                # Load block of 0's
                self.cache[block_idx] = [0] * self.block_size
                self.tags[block_idx] = tag
                self.valid[block_idx] = True
                
                if self.replacement_policy == "LRU":
                    self.time_counter += 1
                    self.access_time[block_idx] = self.time_counter
                
                print(f"Block of 0's loaded into cache")
                print(f"Data: 0")
                return 0
        
        else:  # set_associative
            set_idx = self.get_set_index(address)
            tag = self.get_tag_set_associative(address)
            offset = self.get_offset(address)
            
            # Check for hit in set
            block_idx = self.find_in_set(set_idx, tag)
            
            if block_idx != -1:
                print(f"HIT! Set: {set_idx}, Block Index: {block_idx}, Offset: {offset}")
                data = self.cache[block_idx][offset]
                
                # Update LRU
                if self.replacement_policy == "LRU":
                    self.time_counter += 1
                    local_idx = block_idx - (set_idx * self.blocks_per_set)
                    self.access_time[set_idx][local_idx] = self.time_counter
                
                print(f"Data: {data}")
                return data
            else:
                print(f"MISS! Set: {set_idx}")
                # Get block to replace
                block_idx = self.get_replacement_block(set_idx)
                
                # Load block of 0's
                self.cache[block_idx] = [0] * self.block_size
                self.tags[block_idx] = tag
                self.valid[block_idx] = True
                
                if self.replacement_policy == "LRU":
                    self.time_counter += 1
                    local_idx = block_idx - (set_idx * self.blocks_per_set)
                    self.access_time[set_idx][local_idx] = self.time_counter
                
                print(f"Block of 0's loaded into Block Index: {block_idx}")
                print(f"Data: 0")
                return 0
    
    def write(self, address, data):
        """Write one byte to given address"""
        print(f"\nWriting {data} to address {address}...")
        
        if self.mapping_type == "direct":
            block_idx = self.get_block_index(address)
            tag = self.get_tag(address)
            offset = self.get_offset(address)
            
            # Check for hit
            if self.valid[block_idx] and self.tags[block_idx] == tag:
                print(f"HIT! Block Index: {block_idx}, Offset: {offset}")
            else:
                print(f"MISS! Block Index: {block_idx}")
                # Load block of 0's first
                self.cache[block_idx] = [0] * self.block_size
                self.tags[block_idx] = tag
                self.valid[block_idx] = True
                print(f"Block of 0's loaded into cache")
            
            # Write data
            self.cache[block_idx][offset] = data
            
            if self.replacement_policy == "LRU":
                self.time_counter += 1
                self.access_time[block_idx] = self.time_counter
            
            print(f"Data written successfully")
        
        else:  # set_associative
            set_idx = self.get_set_index(address)
            tag = self.get_tag_set_associative(address)
            offset = self.get_offset(address)
            
            # Check for hit in set
            block_idx = self.find_in_set(set_idx, tag)
            
            if block_idx != -1:
                print(f"HIT! Set: {set_idx}, Block Index: {block_idx}, Offset: {offset}")
            else:
                print(f"MISS! Set: {set_idx}")
                # Get block to replace
                block_idx = self.get_replacement_block(set_idx)
                
                # Load block of 0's first
                self.cache[block_idx] = [0] * self.block_size
                self.tags[block_idx] = tag
                self.valid[block_idx] = True
                print(f"Block of 0's loaded into Block Index: {block_idx}")
            
            # Write data
            self.cache[block_idx][offset] = data
            
            if self.replacement_policy == "LRU":
                self.time_counter += 1
                local_idx = block_idx - (set_idx * self.blocks_per_set)
                self.access_time[set_idx][local_idx] = self.time_counter
            
            print(f"Data written successfully")
    
    def print_bytes(self, start_address, num_bytes):
        """Print specified number of bytes starting from given address"""
        print(f"\nPrinting {num_bytes} bytes from address {start_address}:")
        
        result = []
        for i in range(num_bytes):
            address = start_address + i
            
            if self.mapping_type == "direct":
                block_idx = self.get_block_index(address)
                tag = self.get_tag(address)
                offset = self.get_offset(address)
                
                if self.valid[block_idx] and self.tags[block_idx] == tag:
                    data = self.cache[block_idx][offset]
                else:
                    data = 0  # Return 0 for invalid/miss
            else:
                set_idx = self.get_set_index(address)
                tag = self.get_tag_set_associative(address)
                offset = self.get_offset(address)
                
                block_idx = self.find_in_set(set_idx, tag)
                if block_idx != -1:
                    data = self.cache[block_idx][offset]
                else:
                    data = 0
            
            result.append(data)
        
        # Print in hex format
        print("Address | Data (Dec) | Data (Hex)")
        print("-" * 40)
        for i, byte in enumerate(result):
            addr = start_address + i
            print(f"{addr:6d}  | {byte:10d} | 0x{byte:02X}")
    
    def print_blocks(self, start_address, num_blocks):
        """Print specified number of blocks starting from given address"""
        print(f"\nPrinting {num_blocks} blocks from address {start_address}:")
        
        start_block = start_address // self.block_size
        
        for i in range(num_blocks):
            block_idx = (start_block + i) % self.num_blocks
            print(f"\n--- Block {block_idx} (Tag: {self.tags[block_idx]}, Valid: {self.valid[block_idx]}) ---")
            
            # Print in rows of 8 bytes
            for j in range(0, self.block_size, 8):
                row = self.cache[block_idx][j:min(j+8, self.block_size)]
                hex_str = ' '.join(f"{byte:02X}" for byte in row)
                dec_str = ' '.join(f"{byte:3d}" for byte in row)
                print(f"Offset {j:2d}-{min(j+7, self.block_size-1):2d}: {hex_str:23s} | {dec_str}")


def main():
    print("=" * 60)
    print("CACHE SIMULATOR")
    print("=" * 60)
    print()
    
    # Get cache configuration
    print("Enter cache configuration:")
    try:
        cache_size = int(input("Cache size (in Bytes): "))
        block_size = int(input("Block size (in Bytes): "))
    except ValueError:
        print("Error: Please enter valid integers")
        return
    
    print("\nMapping type:")
    print("1. Direct Mapping")
    print("2. Set Associative Mapping")
    mapping_choice = input("Enter choice (1 or 2): ")
    
    set_size = None
    if mapping_choice == "1":
        mapping_type = "direct"
    else:
        mapping_type = "set_associative"
        try:
            set_size = int(input("Set size (in Bytes): "))
        except ValueError:
            print("Error: Please enter a valid integer")
            return
    
    print("\nReplacement policy:")
    print("1. LRU (Least Recently Used)")
    print("2. FIFO (First In First Out)")
    print("3. Random")
    policy_choice = input("Enter choice (1, 2, or 3): ")
    
    policy_map = {"1": "LRU", "2": "FIFO", "3": "Random"}
    replacement_policy = policy_map.get(policy_choice, "LRU")
    
    print("\n" + "=" * 60)
    
    # Initialize cache
    cache = CacheSimulator(cache_size, block_size, mapping_type, set_size, replacement_policy)
    
    # Command loop
    print("\nAvailable commands:")
    print("  Read <address>")
    print("  Write <address> <data>")
    print("  Print <address> <number>")
    print("  PrintBlock <address> <number>")
    print("  Quit")
    print()
    
    while True:
        try:
            command = input("\nEnter command: ").strip().split()
            
            if not command:
                continue
            
            cmd = command[0].lower()
            
            if cmd == "quit":
                print("Exiting cache simulator...")
                break
            
            elif cmd == "read":
                if len(command) != 2:
                    print("Usage: Read <address>")
                    continue
                address = int(command[1])
                cache.read(address)
            
            elif cmd == "write":
                if len(command) != 3:
                    print("Usage: Write <address> <data>")
                    continue
                address = int(command[1])
                data = int(command[2])
                if data < 0 or data > 255:
                    print("Error: Data must be between 0 and 255")
                    continue
                cache.write(address, data)
            
            elif cmd == "print":
                if len(command) != 3:
                    print("Usage: Print <address> <number>")
                    continue
                address = int(command[1])
                num_bytes = int(command[2])
                cache.print_bytes(address, num_bytes)
            
            elif cmd == "printblock":
                if len(command) != 3:
                    print("Usage: PrintBlock <address> <number>")
                    continue
                address = int(command[1])
                num_blocks = int(command[2])
                cache.print_blocks(address, num_blocks)
            
            else:
                print(f"Unknown command: {cmd}")
                print("Available commands: Read, Write, Print, PrintBlock, Quit")
        
        except ValueError as e:
            print(f"Error: Invalid input - {e}")
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()