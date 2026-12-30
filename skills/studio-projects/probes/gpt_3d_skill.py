import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import unittest

suite = unittest.TestLoader().discover(str(root / "tests"), "test_skills.py")
result = unittest.TextTestRunner().run(suite)
assert result.testsRun and result.wasSuccessful()
print("STUDIO_OK", result.testsRun)
