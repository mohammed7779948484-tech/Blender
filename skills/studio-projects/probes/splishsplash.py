from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

# Test the source kernel independently of any binary Python binding.
import math
import shutil
import subprocess
import tempfile

compiler = shutil.which("g++")
if not compiler:
    raise RuntimeError("The kernel test requires g++ on PATH.")
with tempfile.TemporaryDirectory() as work:
    code = Path(work) / "kernel.cpp"
    binary = Path(work) / "kernel.exe"
    code.write_text(
        """
#include <iostream>
#include "SPlisHSPlasH/SPHKernels.h"
int main() {
    SPH::CubicKernel::setRadius(1.0f);
    double sum = 0;
    for (int i = 0; i < 1000; ++i) {
        double r = (i + 0.5) / 1000;
        sum += r * r * SPH::CubicKernel::W(r);
    }
    std::cout << sum / 1000 << " " << SPH::CubicKernel::W(1.01f);
}
""",
        encoding="ascii",
    )
    subprocess.run(
        [
            compiler,
            "-std=c++17",
            "-I",
            str(source),
            "-I",
            str(source / "extern/eigen"),
            str(code),
            str(source / "SPlisHSPlasH/SPHKernels.cpp"),
            "-o",
            str(binary),
        ],
        check=True,
    )
    integral, outside = map(float, subprocess.check_output([str(binary)]).split())
    mass = 4 * math.pi * integral
    assert abs(mass - 1) < 1e-4 and outside == 0
    print("STUDIO_OK", mass, outside)
