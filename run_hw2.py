import sys
#sys.path.append('/mnt/optane/wlx/workspace/gem5-assignment-template')
#sys.path.insert(0, '/mnt/optane/wlx/workspace/gem5/src/python')
from m5.util import addToPath

#addToPath("/mnt/optane/wlx/workspace/gem5/src/python")


from components.boards import *
from components.processors import *
from components.cache_hierarchies import *
from components.memories import *

from workloads.daxpy_workload import *
from workloads.roi_manager import exit_event_handler

from gem5.simulate.simulator import Simulator

if __name__ == "__m5_main__":


    #cpu = HW2MinorCPU()
    cpu = HW2TimingSimpleCPU()
    cache = HW2MESITwoLevelCache()
    memory = HW2DDR3_1600_8x8()
    daxpy_workload = DAXPYWorkload()
    board = HW2RISCVBoard(
        clk_freq="4GHz", processor=cpu, cache_hierarchy=cache, memory=memory
    )
    board.set_workload(daxpy_workload)
    simulator = Simulator(board=board, full_system=False, on_exit_event=exit_event_handler)
    #simulator = Simulator(board=board, full_system=False)
    simulator.run()
    print("Finished simulation.")