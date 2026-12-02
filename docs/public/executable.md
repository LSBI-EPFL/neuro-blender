# Executable: plan and build guide

This guide tells how to make Neuro Blender into a program that a user can start with no Python and no conda.
At the start, it is a plan. Each phase gets the status "done" when its checks pass. At the end, it is the build guide.

## Decisions

| Item | Decision | Reason |
|---|---|---|
| Build tool | PyInstaller | It reads the imports of `main.py` and copies Python and all packages into one folder. |
| Form | One folder (PyInstaller "onedir"), sent as a ZIP file | It starts faster than one single file, and antivirus programs block it less. |
| Window | Tk, as now | The window is finished and tested. Python includes Tk. |
| Terminal mode | Not in the executable | The executable opens no terminal. `python main.py --terminal` stays for the code version. |
| Blender | Not in the executable | The user installs Blender 5.0 one time. The tool finds it, or asks for it, as now. |
| User files | `Documents/Neuro Blender/` (`my_designs/` and `projects/`) | A new version replaces the program folder. The user files must not be in it. |
| Code version | No change | `python main.py` keeps `my_designs/` and `projects/` in the repo folder. |
| Builds | GitHub Actions, on a Windows computer and on Mac computers | PyInstaller cannot build a Mac program on Windows. GitHub gives free Mac computers to public repos. |
| Mac types | Apple Silicon (M1 and newer), and Intel if GitHub has an Intel Mac computer | A Mac program runs only on its processor type. |
| Distribution | GitHub Releases | A tag (example: `v1.0.0`) starts the builds. The ZIP files go on the release page. |
| Signature | None | An Apple or Windows signature costs money each year. The manual tells how to open the program the first time. |
| Model | `docs/public/app.spec` (PyInstaller file of another lab tool) | Same structure: `Analysis`, `EXE`, `COLLECT`, and `BUNDLE` on Mac. |

## Who does what

- Claude: the code, the spec file, the local Windows build, the checks, the workflow file and the docs.
- The user: all git commands (commit, push, tag), one test run on Windows by hand, and the release.
- A Mac user: one test run on a Mac by hand.

## Phase 1: user files in Documents (done)

1. In `backend/flow.py`, add `user_folder()`:
   - Code version: the repo folder (as now).
   - Executable (`sys.frozen` is true): `Documents/Neuro Blender`.
   - Windows: get the real Documents folder from Windows (`SHGetFolderPathW`). OneDrive can move Documents.
   - Mac: `~/Documents/Neuro Blender`.
2. `DESIGNS` and `PROJECTS` use `user_folder()`.
3. Add a test in `tests/test_backend.py`: with `sys.frozen` set, both folders are in `Documents/Neuro Blender`.

Checks: `python tests/run_all.py` passes. The code version still uses the repo folder.

## Phase 2: the spec file (done)

1. Write `packaging/neuro_blender.spec`, with `docs/public/app.spec` as the model.
2. Changes from the model:
   - Start file `main.py`. Name `NeuroBlender`. Paths from `SPECPATH`, so the build works from any folder.
   - Remove `templates`, `static` and the `webview` imports.
   - Add `backend/blender_render.py` and `backend/blender_protocol.py` as plain files in `backend/`.
     Blender runs them with its own Python, so they must stay `.py` files.
   - The files of `tkinterdnd2` (the drop library: Tcl files and `tkdnd` libraries): the PyInstaller hook of
     `tkinterdnd2` collects them. The spec needs no line for them.
   - Remove Qt (`excludes`) and keep only the Agg back end of matplotlib (`hooksconfig`). The tool uses neither
     Qt nor a matplotlib window.
   - Icon: the spec draws the icon of the window (red square, white square, red centre) into a PNG file with
     Pillow. PyInstaller makes the `.ico` (Windows) or `.icns` (Mac) from it.
   - Mac: `BUNDLE` gives `Neuro Blender.app`, with `NSHighResolutionCapable` and a version number.
3. Add `packaging/build/` and `packaging/dist/` to `.gitignore`.

Checks: the spec file has no path of this computer.

## Phase 3: local Windows build (done)

1. Install PyInstaller in the `neuro-blender` environment: `conda install -c conda-forge pyinstaller`.
2. Build: `cd packaging` then `pyinstaller --noconfirm neuro_blender.spec`.
3. Read `packaging/build/neuro_blender/warn-neuro_blender.txt`. Each missing module that the tool uses is an error.

Checks:
- `packaging/dist/NeuroBlender/NeuroBlender.exe` exists.
- `_internal/backend/blender_render.py`, `_internal/backend/blender_protocol.py` and the `tkdnd` files exist.
- Record the folder size.

Result:
- The first build was 741 MB. The math library MKL (about 600 MB) and Qt (about 50 MB) came from the environment.
- `environment.yml` now asks for OpenBLAS (`libblas=*=*openblas`) and `matplotlib-base` (matplotlib with no Qt).
- The second build is 117 MB. All the files of the checks exist.
- The warn file lists no missing module of the tool. Its lines are optional modules, and names that the
  packages import with `from ... import *`.

## Phase 4: local checks (done)

The program writes into `Documents/Neuro Blender`. So the user does the local check, not Claude.
The GitHub workflow (phase 5) does the automatic start check on GitHub computers.

1. The user does one run by hand on Windows:
   - Start `NeuroBlender.exe` with a double-click.
   - Drop a mask file on the drop box. The box border becomes red.
   - Answer the questions. Select Preview quality.
   - Check: the image comes, and the results are in `Documents/Neuro Blender/projects/`.
   - Check: the program found Blender, or asked for it one time.

Result:
- The first run stopped at the mask file question: `IndexError` in `do_ask_file` (`frontends/window.py`). The new
  `Documents/Neuro Blender/my_designs` was empty, so the list had no file, and the drop box had no list to go
  above. The code version has the same error with an empty `my_designs`. Fixed, with a new window test.
- The second run gave the image.

## Phase 5: GitHub Actions workflow (done)

1. Write `.github/workflows/build.yml`. One job for each computer type:
   - `windows-latest`: Windows.
   - `macos-latest`: Mac with Apple Silicon.
   - `macos-15-intel`: Mac with Intel. (The GitHub docs list it for public repos on 2026-12-02.)
2. Each job:
   - Makes the conda environment from `environment.yml`, then installs PyInstaller.
   - Runs `python tests/run_all.py` (the tests that need no screen and no Blender).
   - Builds with the spec file.
   - Starts the program, waits 20 s, and checks that it still runs. Then it stops it.
   - Makes the ZIP file. On Mac, `ditto -c -k --keepParent` keeps the links inside the `.app` folder.
     A usual ZIP tool breaks them.
   - Uploads the ZIP file to the run.
3. Start: by hand on the Actions page (`workflow_dispatch`), and for each tag `v*`.
4. A tag also makes a GitHub release with the ZIP files.

Result (2026-12-02): all 3 jobs green; tests 139/139 on each computer. ZIP sizes: Windows 51 MB, Apple Silicon
62 MB, Intel 72 MB.

Checks: the user pushes. All jobs are green. The ZIP file names are `NeuroBlender-Windows.zip`,
`NeuroBlender-Mac-AppleSilicon.zip` and (if built) `NeuroBlender-Mac-Intel.zip`.

## Phase 6: Mac test (not done: no Mac user. The automatic start check on the GitHub Mac computers passed.)

1. A Mac user downloads `NeuroBlender-Mac-AppleSilicon.zip` from the run and opens it.
2. The first start: macOS blocks the program because it has no Apple signature.
   - Open System Settings, then Privacy & Security.
   - Click "Open Anyway" next to the message about Neuro Blender.
3. macOS asks for access to Documents. Click Allow.
4. The same run as in phase 4.

## Phase 7: docs (done)

1. `README.md`: a new first way to install: "Download the program" (link to the latest release, Blender, first
   start). The conda way stays for developers and for users who want `git pull`.
2. `docs/manual.md`: the folder map for the executable, and the first start on Windows and on Mac.
3. `docs/public/architecture.md`: `user_folder()` and the `packaging/` folder.
4. `docs/public/testing.md`: the start check of the executable.
5. This file: the status of each phase, then the final build guide.
6. `environment.yml`: OpenBLAS and `matplotlib-base` (phase 3). `requirements.txt`: no change, because pip gives
   neither MKL nor Qt. PyInstaller is for builds only: it is in neither file. The workflow installs it.

## Phase 8: first release (done: v1.0.1)

1. The user commits and pushes all changes.
2. The user makes the tag and pushes it: `git tag v1.0.1`, then `git push origin v1.0.1`.
   (`v1.0.0` was an old tag on an earlier commit.)
3. Check: the release page has the ZIP files.
4. Check: the README download link opens the release page.

## Risks

| Risk | Effect | What to do |
|---|---|---|
| A package loads a module by name at run time | The program stops at the start or later | Read the warn file. Add the module to `hiddenimports`. |
| The `tkdnd` files are missing | No drop. The box says "Click to select the file". | Collect the `tkinterdnd2` files in the spec. Check them in phase 3. |
| Windows SmartScreen | "Windows protected your PC" at the first start | Click "More info", then "Run anyway". The manual tells this. |
| Antivirus program | It deletes the program | One folder form, no UPX. Report it to the antivirus company if it occurs. |
| Size | 117 MB on Windows (phase 3) | Accept it. |
| A package of the environment brings MKL or Qt again | The program becomes 600 MB larger | Check the size after each build. |
| GitHub removes a Mac computer type | The Intel job fails | Remove that job. Apple Silicon stays. |
| macOS asks for Documents again after each new version | One more click for the user | Accept it. The manual tells this. |
