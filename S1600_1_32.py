# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from components.boards import HW1RISCVBoard
from components.processors import HW1TimingSimpleCPU
from components.cache_hierarchies import HW1MESITwoLevelCache
from components.memories import HW1LPDDR3_1600_1x32
from workloads.mat_mul_workload import MatMulWorkload
from gem5.simulate.simulator import Simulator

if __name__ == "__m5_main__":
    # Configuration: TimingSimpleCPU @ 4GHz + LPDDR3_1600_1x32
    mat_size = 224
    cpu_type = "timing"
    freq = "4GHz"
    memory_type = "LPDDR3_1600_1x32"
    
    print("=" * 60)
    print("Configuration: TimingSimpleCPU @ 4GHz + LPDDR3_1600_1x32")
    print("Matrix size: 224x224")
    print("Output directory: m5out (default)")
    print("=" * 60)
    
    # Create hardware components
    cpu = HW1TimingSimpleCPU()
    cache = HW1MESITwoLevelCache()
    memory = HW1LPDDR3_1600_1x32()

    # Configure motherboard
    board = HW1RISCVBoard(
        clk_freq=freq,
        processor=cpu,
        cache_hierarchy=cache,
        memory=memory
    )

    # Set workload
    workload = MatMulWorkload(mat_size=mat_size)
    board.set_workload(workload)

    # Create simulator - use default output directory
    simulator = Simulator(board=board, full_system=False)

    # Run simulation
    print("Starting simulation... This may take several minutes.")
    simulator.run()

    print("Simulation completed successfully!")
    print("Results saved to default directory: m5out/")
