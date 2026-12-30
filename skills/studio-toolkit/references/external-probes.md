# External process checks

Run from studio-toolkit using a trusted local Python interpreter outside Blender. Only `route=external` entries are eligible. Use FFmpeg from PATH or an explicit executable. The runner uses the invoking interpreter unless a different path is supplied. Each check starts in a separate process with its own temporary directory. The probes run locally without installing packages or contacting a provider. Review `scripts/external/checks.py` before running. Launch it through `verify.py` so the runner supplies the fixture and isolation settings. The default timeout is 60 seconds per test.

```powershell
python scripts/external/verify.py --all
python scripts/external/verify.py --tool CadQuery --python C:\Studio\CAD\Scripts\python.exe --strict
python scripts/external/verify.py --tool 46 --ffmpeg C:\Studio\Tools\ffmpeg.exe --out "$env:TEMP\studio-video-$([guid]::NewGuid()).json"
```

Repeat `--tool` with names or row numbers. Set `--timeout 120` for longer checks. With `--out`, choose a new JSON path and read the printed summary. Otherwise the command prints the full report. A `passed` result establishes only the tested example. A `skipped` result identifies a missing prerequisite. A `failed` result indicates an execution or measurement error and returns 2. Strict mode also returns 2 for skipped tests. Python `-I` excludes the user site and PYTHONPATH. Choose the interpreter from the environment containing the packages.

| Rows | Probe | Scope |
|---|---|---|
| 31 | Drill a plate using CadQuery and verify STL dimensions and volume. | Check Blender import scale separately. |
| 38, 39, 40 | Matrix multiplication and small randomly initialized BERT and UNet passes. | No downloaded weights or claim about output quality or GPU readiness. |
| 42 | Read configuration from a synthetic local cache. | No account or download test. |
| 43, 44, 46 | MoviePy frames, two Librosa pulses and FFmpeg FFV1 round trip. | Limited codec and audio coverage. |
| 48, 50, 52 | In-memory ASGI request, mock response and WebSocket frames. | No open ports or live MCP test. |
| 53, 54 | Two pytest cases and a Rich table. | Independent of the user's project. |
| 156 | A dimensioned mesh in a standalone bpy process. | Separate from the interactive Blender session. |

Keep separate reports for different CAD and machine learning environments. Successful external tests do not establish that standalone bpy or native CAD libraries are safe to import in the editor.
