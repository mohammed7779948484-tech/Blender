import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

sys.path.insert(0, str(source / "extension"))
import numpy as np
from audio_viz.blender_audio_viz import analizar_muestras

samples = np.sin(np.arange(48000) * (2 * np.pi * 1000 / 48000))
db, edges = analizar_muestras(samples, 48000, 24, 8, 4096, 40, 16000)
peak = int(db[12].argmax())
assert db.shape[1] == 8 and edges[peak] <= 1000 <= edges[peak + 1]
from audio_viz.blender_audio_viz import detectar_tempo

pulse = np.zeros(192)
pulse[::12] = 1
tempo, phase, confidence = detectar_tempo(pulse, 24)
assert abs(tempo - 120) < 1
import audio_viz
import tempfile
import wave

audio_viz.register()
with tempfile.TemporaryDirectory() as work:
    path = Path(work) / "tone.wav"
    with wave.open(str(path), "wb") as stream:
        stream.setparams((1, 2, 48000, 0, "NONE", "not compressed"))
        stream.writeframes((samples * 16000).astype("<i2").tobytes())
    assert bpy.ops.audioviz.analizar_audio(filepath=str(path)) == {"FINISHED"}
    assert bpy.ops.audioviz.crear_barras() == {"FINISHED"}
    assert bpy.ops.audioviz.crear_paisaje() == {"FINISHED"}
    obj = bpy.data.objects["AV_Landscape"]
    assert len(obj.data.vertices) == 4096
    bpy.context.scene.frame_end = 12
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    assert bpy.ops.audioviz.hornear(todo_el_rango=True) == {"FINISHED"}
    baked = bpy.data.objects["AV_Landscape_Baked"].data.shape_keys
    assert not baked.use_relative and len(baked.key_blocks) == 13
    print("STUDIO_OK", db.shape, peak, tempo, len(baked.key_blocks))
