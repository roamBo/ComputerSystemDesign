import sys
#sys.path.append('/mnt/optane/wlx/workspace/gem5-assignment-template')
#sys.path.insert(0, '/mnt/optane/wlx/workspace/gem5/src/python')
from m5.util import addToPath

#addToPath("/mnt/optane/wlx/workspace/gem5/src/python")


from components.boards import *
from components.processors import *
from components.cache_hierarchies import *
from components.memories import *

from workloads.bfs_workload import *
from workloads.roi_manager import exit_event_handler

from gem5.simulate.simulator import Simulator

if __name__ == "__m5_main__":

    width = 3
    rob_size=2
    num_int_regs=64
    num_fp_regs=64
    cpu = HW3O3CPU(width, rob_size, num_int_regs, num_fp_regs)
    #cpu = HW2TimingSimpleCPU()
    cache = HW3MESICache()
    memory = HW3DDR4()
    bfs_workload = BFSWorkload()
    board = HW3RISCVBoard(
        clk_freq="2GHz", processor=cpu, cache_hierarchy=cache, memory=memory
    )
    board.set_workload(bfs_workload)
    simulator = Simulator(board=board, full_system=False, on_exit_event=exit_event_handler)
    #simulator = Simulator(board=board, full_system=False)
    simulator.run()
    print("Finished simulation.")