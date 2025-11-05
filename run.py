# -*- coding: utf-8 -*-
from components.boards import HW0RISCVBoard
from components.processors import HW0TimingSimpleCPU
from components.cache_hierarchies import HW0MESITwoLevelCache
from components.memories import HW0DDR3_1600_8x8
from workloads.hello_world_workload import HelloWorldWorkload
from gem5.simulate.simulator import Simulator

if __name__ == "__m5_main__":
    # Create hardware components
    cpu = HW0TimingSimpleCPU()
    cache = HW0MESITwoLevelCache()
    memory = HW0DDR3_1600_8x8()
    
    # Configure motherboard
    board = HW0RISCVBoard(
        clk_freq="2GHz",
        processor=cpu,
        cache_hierarchy=cache,
        memory=memory
    )
    
    # Set workload
    workload = HelloWorldWorkload()
    board.set_workload(workload)
    
    # Create simulator object (use SE mode)
    simulator = Simulator(board=board, full_system=False)
    
    # Run simulation
    simulator.run()
    
    # Simulation completion prompt
    print("Finished simulation.")

