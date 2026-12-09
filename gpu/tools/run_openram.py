#!/usr/bin/env python3
import sys
import openram

openram.init_openram(sys.argv[1])
from openram import sram
s = sram()
openram.end_openram()
