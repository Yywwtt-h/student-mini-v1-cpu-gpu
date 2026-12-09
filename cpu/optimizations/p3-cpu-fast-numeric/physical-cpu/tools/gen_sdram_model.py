import sys
sys.path.insert(0, '/home/ywt/cpu-resignoff/mini/.venv/lib/python3.14/site-packages')
from litedram.modules import MT48LC16M16
from litedram.phy.model import SDRAMPHYModel
from migen import Module
from migen.fhdl.verilog import convert
from litex.soc.integration.common import get_mem_data

module = MT48LC16M16(100e6, '1:1')
init = get_mem_data('/home/ywt/cpu-resignoff/mini/sqrt5-image/image.bin', data_width=32,
                    endianness='little', mem_size=256*1024*1024)

class Top(Module):
    def __init__(self):
        self.submodules.sdrphy = SDRAMPHYModel(module=module, data_width=128,
            clk_freq=100e6, verbosity=0, init=init)
        self.dfi = self.sdrphy.dfi

top = Top()
ios = set()
for name, _width, _dir in top.dfi.layout[0][1]:
    ios.add(getattr(top.dfi.p0, name))
convert(top, ios=ios, name='sdram_model').write('/home/ywt/cpu-resignoff/mini/physical-cpu/sdram_model.v')
print('written')
