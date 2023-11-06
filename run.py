import os
print("current dir:"+os.getcwd())
import sys
#sys.path.append('/mnt/optane/wlx/workspace/gem5-assignment-template')
#sys.path.insert(0, '/mnt/optane/wlx/workspace/gem5/src/python')
from m5.util import addToPath

#addToPath("/mnt/optane/wlx/workspace/gem5/src/python")


from components.boards import HW0RISCVBoard
from components.processors import HW0TimingSimpleCPU
from components.cache_hierarchies import HW0MESITwoLevelCache
from components.memories import HW0DDR3_1600_8x8

from workloads.hello_world_workload import HelloWorldWorkload

from gem5.simulate.simulator import Simulator

if __name__ == "__m5_main__":

    cpu = HW0TimingSimpleCPU()
    cache = HW0MESITwoLevelCache()
    memory = HW0DDR3_1600_8x8()
    board = HW0RISCVBoard(
        clk_freq="2GHz", processor=cpu, cache_hierarchy=cache, memory=memory
    )
    workload = HelloWorldWorkload()
    board.set_workload(workload)
    simulator = Simulator(board=board, full_system=False)
    simulator.run()

    print("Finished simulation.")
