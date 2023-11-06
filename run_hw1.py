import os
print("current dir:"+os.getcwd())
import sys
#sys.path.append('/mnt/optane/wlx/workspace/gem5-assignment-template')
#sys.path.insert(0, '/mnt/optane/wlx/workspace/gem5/src/python')
from m5.util import addToPath

#addToPath("/mnt/optane/wlx/workspace/gem5/src/python")


from components.boards import HW1RISCVBoard
from components.processors import *
from components.cache_hierarchies import HW1MESITwoLevelCache
from components.memories import HW1DDR3_1600_8x8

from workloads.mat_mul_workload import MatMulWorkload

from gem5.simulate.simulator import Simulator

if __name__ == "__m5_main__":

    cpu = HW1MinorCPU()
    cache = HW1MESITwoLevelCache()
    memory = HW1DDR3_1600_8x8()
    board = HW1RISCVBoard(
        clk_freq="4GHz", processor=cpu, cache_hierarchy=cache, memory=memory
    )
    workload = MatMulWorkload(16)
    board.set_workload(workload)
    simulator = Simulator(board=board, full_system=False)
    simulator.run()

    print("Finished simulation.")
