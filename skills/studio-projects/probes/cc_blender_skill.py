from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import cv2
import numpy as np

sys.path.insert(0, str(source / "src"))
from wireframe_analyzer import WireframeAnalyzer

pixels = np.full((256, 256, 3), 255, np.uint8)
cv2.rectangle(pixels, (40, 35), (202, 195), (0, 0, 0), 4)
assert cv2.imwrite("shape.png", pixels)
analyzer = WireframeAnalyzer("shape.png")
result = analyzer.process()
assert result["contours"] and result["bezier_curves"]
analyzer.export_json(result, "curves.json")
assert Path("curves.json").stat().st_size > 32
print("STUDIO_OK", len(result["contours"]), len(result["bezier_curves"]))
