# -*- coding: utf-8 -*-
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.join(current_dir, '../..') 
sys.path.insert(0, project_root)

from components.boards import HW2RISCVBoard
from components.processors import HW2TimingSimpleCPU
from components.cache_hierarchies import HW2MESITwoLevelCache
from components.memories import HW2DDR3_1600_8x8
from workloads.hello_world_workload import HelloWorkload
from gem5.simulate.simulator import Simulator

from workloads.roi_manager import exit_event_handler

if __name__ == "__m5_main__":
    # Create hardware components
    cpu = HW2TimingSimpleCPU()
    cache = HW2MESITwoLevelCache()
    memory = HW2DDR3_1600_8x8()
    
    # Configure motherboard
    board = HW2RISCVBoard(
        clk_freq="4GHz",
        processor=cpu,
        cache_hierarchy=cache,
        memory=memory
    )
    
    # Set workload
    workload = HelloWorkload()
    board.set_workload(workload)
    
    # Create simulator object (use SE mode)
    simulator = Simulator(board=board, full_system=False, on_exit_event=exit_event_handler)
    
    # Run simulation
    simulator.run()
    
    # Simulation completion prompt
    print("Finished simulation.")
