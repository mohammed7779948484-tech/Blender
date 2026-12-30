# On-demand projects on Windows

Use Windows x64, Blender 5.2 LTS, the Python launcher and Python 3.12 for the control script. Install a separate Python 3.13 environment for projects that specify it. The CLI itself uses only the standard library in Python 3.11 or later. Resolve optional wheels with `uv`. Run PowerShell from the studio root. Use a short local NTFS path for the studio state if deep trees exceed Windows path limits. Set `STUDIO_HOME` consistently with [studio-setup](../../studio-setup/references/start.md).

~~~powershell
$projects = "skills/studio-projects/scripts/projects.py"
$env:BLENDER_EXE = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$work = Join-Path $HOME "BlenderProjects\WaterStudy"
py -3 -B skills/studio-setup/scripts/project.py "$work"
py -3 -B $projects doctor
py -3 -B $projects find --gpu
py -3 -B $projects show P063
py -3 -B $projects test P063
~~~

`doctor` starts a factory session, enumerates Cycles devices and reads `nvidia-smi` when available. Hardware discovery alone cannot verify CuPy, Taichi, PyTorch, a viewport shader or a full render. `find --gpu` includes optional acceleration and known platform limitations. Read `gpu` before selecting a backend.

## Source and guide access

Check installed extensions and workspace libraries before downloading anything. Run `prepare` when you need only the source. `test` includes this step. `--source` reuses an existing exact regular-file export. `--archive` accepts a local GitHub commit tarball. Otherwise an absent cache triggers an HTTPS download from GitHub. All routes verify the pinned tree. A mismatch stops the operation and preserves existing files. An active development checkout may have Git filters, builds or bytecode that differ from the export. Leave it intact.

~~~powershell
py -3 -B $projects guides P001 nodebpy
py -3 -B $projects prepare P001 --apply
py -3 -B $projects read-guide P001 skills/nodebpy/SKILL.md
py -3 -B $projects test P001 --apply --out "$work\reports\grid-v1.json"
~~~

The source cache lives under `%LOCALAPPDATA%\BlenderAIStudio\sources` or `$env:STUDIO_HOME\sources`. The digest covers sorted UTF-8 relative file paths, each followed by a zero byte and the binary SHA-256 digest of its contents. The exporter omits symbolic links and submodule contents. Inspect `links`, `submodules`, `lfs` and `export_omissions` before a full build. Resolve extra data separately. Copy the source to a disposable build area for tools that generate files in place.

## Choose the installation method

| Method | When to use it | What changes |
|---|---|---|
| `test P042 --apply` | Verify an add-on operation from source | A verified cache and a disposable Blender process. No persistent activation. |
| `test P025 --with-deps --apply` | An entry lists `wheels` | A private wheel directory under `wheels/<id>`. The installer uses binary distributions only and records a local tree digest. |
| `test P025 --library D:\Tools\SciPy313 --apply` | The required dependency already exists locally | Uses the existing dependency directory. For P025 point to the directory containing the compatible SciPy package. |
| `test P048 --python D:\CAD\Scripts\python.exe --with-deps --apply` | A host task needs its own Python | Uses the named interpreter. Use the record's `wheel_python` version when available. |
| `package P063 --apply` | A reviewed release ZIP exists | Downloads or reuses the official ZIP and verifies its size and SHA-256. A local ZIP can be supplied with `--archive`. |
| `install P063 --apply` | A compatible package has `installable: true` and interactive access is needed | Runs Blender's local extension installer without enabling the add-on or saving preferences. |

The `--with-deps` resolver pins direct requirements. Transitive wheel selection depends on the platform and configured package index. Retain the dependency receipt and actual package versions for reproducible work. For a fully provisioned environment use `--python` or `--library` instead. Blender probes append the private library after bundled modules. Python probes prefer the selected library. The interpreter, OS, compiler and Blender build must match the binary ABI.

For P043 and P066 the source depends on a compiled module. On Windows the test obtains the matching verified x64 ZIP if needed. `--package-path` supplies a matching Windows or Linux x64 package explicitly. P081 accepts the disposable Node project's `node_modules` directory via `--library`. Use each record's setup steps for compilers, npm or native DLLs. Use only locally executable dependencies and freely available weights with appropriate terms.

## Interactive extensions

Save all work and close Blender first. Check custom repositories and legacy add-ons manually through the current session inventory. The installer checks the extension ID in factory-visible repositories, preserves another installed version and refuses multiple matches. It uses `user_default` for a missing package. Existing manifests establish identity and version only. The package version may differ from the source revision. Verify the actual installed operation separately, including activation and restart where necessary.

~~~powershell
py -3 -B $projects install P063
py -3 -B $projects install P063 --apply
~~~

The install command accepts 13 selected extension packages. The other pinned ZIPs include manual distributions and a separate local bridge. Read the upstream instructions before use. Never install an entire GitHub source archive as an extension by assumption. Keep MifBlender as the only active bridge unless a separate connection test is explicitly requested.

## GPU verification

For P063 first check the CPU reference. Install CuPy for the actual CUDA driver and Blender Python 3.13 into an isolated folder. Expose the directory containing `cupy` via `--library`. The following path is a placeholder for that prepared directory. P068 uses its own Taichi environment. A missing driver or backend must produce a failed CUDA check. Never report CPU fallback as GPU evidence.

~~~powershell
py -3 -B $projects test P063 --apply --out "$work\reports\flip-cpu.json"
py -3 -B $projects test P063 --cuda --library D:\Tools\CuPy313 --apply --out "$work\reports\flip-cuda.json"
py -3.12 -B $projects test P068 --cuda --with-deps --apply --timeout 300 --out "$work\reports\sand-cuda.json"
~~~

Compare counts, finite values, center-of-mass motion and elapsed time. Record device and driver. Scale only after a short cache survives reopening. P079 uses a dedicated PyTorch environment described in the [examples](examples.md). P035 currently reports Windows rendering as unsupported. Keep its compiler check separate from actual rendering.

## Failures and recovery

Probes use a temporary home and working folder, a limited environment and a separate interpreter. Blender starts with factory settings, background mode, automatic script execution disabled and offline mode. These controls do not sandbox explicitly invoked Python, subprocesses or native code. Review code, use a low-privilege environment and isolate unfamiliar binaries at the OS level. Keep credentials, customer files and active scenes out of experiments.

A failed test returns nonzero. Read `log_tail` or `error` and keep earlier reports. Use a new output filename for a repeat. Never replace a user's extension to fix a source test. For a damaged cache, move the affected project revision or wheel directory aside and repeat preparation. Keep installed releases, add-on preferences and source snapshots distinct. Unlinking Studio skills leaves the caches intact. Remove unused files only after checking that no project depends on them.
