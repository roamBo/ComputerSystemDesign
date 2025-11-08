i# -*- coding: utf-8 -*-
from components.boards import HW1RISCVBoard
from components.processors import HW1TimingSimpleCPU, HW1MinorCPU
from components.cache_hierarchies import HW1MESITwoLevelCache
from components.memories import HW1DDR3_1600_8x8
from workloads.mat_mul_workload import MatMulWorkload
from gem5.simulate.simulator import Simulator
import os

# Define 6 configurations
configurations = [
    # Single-cycle CPU configurations
    {"cpu_type": "timing", "freq": "1GHz", "cpu_class": HW1TimingSimpleCPU},
    {"cpu_type": "timing", "freq": "2GHz", "cpu_class": HW1TimingSimpleCPU},
    {"cpu_type": "timing", "freq": "4GHz", "cpu_class": HW1TimingSimpleCPU},
    # In-order pipeline CPU configurations
    {"cpu_type": "minor", "freq": "1GHz", "cpu_class": HW1MinorCPU},
    {"cpu_type": "minor", "freq": "2GHz", "cpu_class": HW1MinorCPU},
    {"cpu_type": "minor", "freq": "4GHz", "cpu_class": HW1MinorCPU},
]

if __name__ == "__m5_main__":
    # Set matrix size to 224
    mat_size = 224
    
    # Iterate through all configurations
    for i, config in enumerate(configurations):
        print(f"\n=== Starting simulation {i+1}/6: {config['cpu_type']} CPU @ {config['freq']} ===")
        
        # Create hardware components
        cpu = config['cpu_class']()
        cache = HW1MESITwoLevelCache()
        memory = HW1DDR3_1600_8x8()

        # Configure motherboard
        board = HW1RISCVBoard(
            clk_freq=config['freq'],
            processor=cpu,
            cache_hierarchy=cache,
            memory=memory
        )

        # Set workload - use matrix size 224
        workload = MatMulWorkload(mat_size=mat_size)
        board.set_workload(workload)

        # Set output directory with configuration info
        output_dir = f"m5out_{config['cpu_type']}_{config['freq'].replace('GHz', '')}GHz"
        
        # Set output directory using environment variable
        os.environ['M5_OUTPUT_DIR'] = output_dir
        
        # Create simulator object - remove output_directory parameter
        simulator = Simulator(
            board=board, 
            full_system=False
        )

        # Run simulation
        simulator.run()

        print(f"=== Configuration {i+1}/6 completed, output directory: {output_dir} ===\n")

    print("All 6 configurations simulation completed!")
