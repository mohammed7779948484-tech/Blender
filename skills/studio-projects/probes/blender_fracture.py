from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import subprocess
import shutil
import tempfile

exe = shutil.which("g++")
if not exe:
    raise RuntimeError("Install a C++ compiler such as MinGW-w64 and put g++ on PATH.")
src = source / "extern" / "voro++" / "src"
with tempfile.TemporaryDirectory() as work:
    code = Path(work) / "probe.cpp"
    code.write_text(
        """
#include <iostream>
#include "voro++.hh"
int main() {
    voro::container box(0,1,0,1,0,1,2,2,2,false,false,false,8);
    box.put(0,0.2,0.5,0.5);
    box.put(1,0.8,0.5,0.5);
    std::cout << box.sum_cell_volumes();
}
""",
        encoding="ascii",
    )
    binary = Path(work) / "probe.exe"
    subprocess.run(
        [
            exe,
            "-std=c++11",
            "-I",
            str(src),
            str(code),
            str(src / "voro++.cc"),
            "-o",
            str(binary),
        ],
        check=True,
    )
    total = float(subprocess.check_output([str(binary)]))
    assert abs(total - 1) < 1e-6
    print("STUDIO_OK", total)
