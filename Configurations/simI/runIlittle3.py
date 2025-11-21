# -*- coding: utf-8 -*-
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.join(current_dir, '../..')  
sys.path.insert(0, project_root)

from components.boards import HW3RISCVBoard
from components.processors import HW3LittleCore
from components.cache_hierarchies import HW3MESICache
from components.memories import HW3DDR4
from workloads.bubble_sort_workload import BubbleSortWorkload
from gem5.simulate.simulator import Simulator

from workloads.roi_manager import exit_event_handler

if __name__ == "__m5_main__":
    # Create hardware components
    cpu = HW3LittleCore()
    cache = HW3MESICache()
    memory = HW3DDR4()
    
    # Configure motherboard
    board = HW3RISCVBoard(
        clk_freq="2GHz",
        processor=cpu,
        cache_hierarchy=cache,
        memory=memory
    )
    
    # Set workload
    workload = BubbleSortWorkload()
    board.set_workload(workload)
    
    # Create simulator object (use SE mode)
    simulator = Simulator(board=board, full_system=False, on_exit_event=exit_event_handler)
    
    # Run simulation
    simulator.run()
    
    # Simulation completion prompt
    print("Finished simulation.")
