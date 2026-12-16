# Neuro Blender

<p align="center">
  <img src="docs/images/linear_probe.png" alt="Exploded view of a test probe, made by Neuro Blender" width="100%">
</p>

Neuro Blender makes an exploded-view image of a thin-film implant from its mask file (DXF or GDS) and your
answers to a series of questions. Blender (a free 3D program) renders the image. The tool has a window (GUI) and
the same questions in the terminal (TUI).

## What you need

- A computer with Windows or macOS.
- **Blender** 5.0 or newer (free): it renders the 3D image.
- **The mask file of your implant**: a DXF file or a GDS file.
- **Knowledge of your implant**: the tool asks about its layers, materials, thicknesses and colours.

## How it works

1. **File:** you select the mask file. The tool shows its mask layers.
2. **Device:** you select the mask layer of the device outline and the device to show.
3. **Stack:** you describe the layers of the device, from the bottom to the top: materials, thicknesses, colours
   and openings.
4. **Render:** you select one or more views from test images. Blender renders one 3D image for each view.
5. **Labels:** the tool puts the name and the real thickness of each layer on the image.

The tool saves each answer. The next time that you use the same mask file, you can render again with the same
answers, or change some of them.

## Install (one time)

There are 2 ways:
- **Way 1: download the program.** This is the easy way. You need no Python and no commands.
- **Way 2: install from the code.** This needs Python and some commands. Use it if you want to get each update with
  one command, or to use the tool in the terminal.

### Way 1: download the program (recommended)

1. Install **Blender** from https://www.blender.org/download. Use the default settings.
2. Open the [latest release page](https://github.com/LSBI-EPFL/neuro-blender/releases/latest). Download the ZIP file
   for your computer:
   - Windows: `NeuroBlender-Windows.zip`
   - Mac with an Apple chip (M1 or newer): `NeuroBlender-Mac-AppleSilicon.zip`
   - Mac with an Intel chip: `NeuroBlender-Mac-Intel.zip`

   To see the chip of your Mac, open the Apple menu, then **About This Mac**.
3. Extract the ZIP file.
   - Windows: put the `NeuroBlender` folder where you want to keep it. Keep all the files of the folder together.
   - Mac: move **Neuro Blender** into the **Applications** folder.
4. Start the program: double-click `NeuroBlender.exe` (Windows) or **Neuro Blender** (Mac).

The program has no Microsoft or Apple signature. So the first start needs one more step:
- Windows shows "Windows protected your PC". Click **More info**, then **Run anyway**.
- macOS shows that it cannot open the program. Open **System Settings**, then **Privacy & Security**. Click
  **Open Anyway** next to the message about Neuro Blender. Then macOS asks for access to your Documents folder: click
  **Allow**.

The program keeps your files in the folder `Documents/Neuro Blender`.

To update the program, download the new ZIP file and replace the old program. Your files in `Documents` stay.

### Way 2: install from the code

In the commands below, replace `path_of_your_choice` with the folder where you want to keep the tool.

#### 1. Install the programs

1. Install **Blender** from https://www.blender.org/download. Use the default settings.
2. Install **Miniconda** (or Anaconda) from https://www.anaconda.com/download. Use the default settings. It
   installs Python.
3. Recommended: install **Git** from https://git-scm.com/downloads. With Git, you can retrieve updates easily
   with `git pull` (see [Update the tool](#5-update-the-tool)).

#### 2. Download Neuro Blender

**Option A: with Git**
1. At the top of this page, click the green **Code** button and copy the HTTPS address.
2. Open the terminal: on Windows, open **Anaconda Prompt** from the Start menu; on a Mac, open **Terminal**.
3. Type these commands. Paste the address that you copied in place of `<address>`.
   ```
   cd path_of_your_choice
   git clone <address>
   ```
   Git makes the folder `path_of_your_choice/neuro-blender`, with the tool in it.

**Option B: without Git** (but why would you do this to yourself)
1. At the top of this page, click the green **Code** button, then **Download ZIP**.
2. Extract the ZIP file into your `path_of_your_choice` folder.
3. Rename the extracted folder from `neuro-blender-main` to `neuro-blender`.

#### 3. Make the Python environment

The environment is a separate Python installation with the packages that the tool needs.

1. Open the terminal: **Anaconda Prompt** on Windows, **Terminal** on a Mac.
2. Type these commands:
   ```
   cd path_of_your_choice/neuro-blender
   conda env create -f environment.yml
   ```
   This takes some minutes.

#### 4. Start the tool

**Option 1: double-click**


Double-click the start file in the `neuro-blender` folder:
- Windows: `Neuro Blender (Windows).bat`
- Mac: `Neuro Blender (Mac).command`

The start file activates the Python environment and opens the window.

On a Mac, the first start can be blocked by macOS. Right-click the file, then select **Open**.

**Option 2: the terminal**

```
cd path_of_your_choice/neuro-blender
conda activate neuro-blender
python main.py
```

To use the terminal (TUI) instead of the window (GUI), type `python main.py --terminal`.

#### 5. Update the tool

With Git, type these commands in the terminal. `git pull` gets the new version of the tool. The last command adds
the new packages that the tool needs, if there are any.
```
cd path_of_your_choice/neuro-blender
git pull
conda env update -f environment.yml
```

Without Git, download the ZIP file again (Option B of step 2). Then type the same commands, but not `git pull`.

## The first start

- If the tool does not find Blender, it asks you to select the Blender program. It asks one time only.
- Put your mask files into the folder `my_designs`, and the tool shows them in a list. You can also select a mask
  file from any other folder.

The folder `my_designs` is in `Documents/Neuro Blender` (Way 1) or in the `neuro-blender` folder (Way 2).

## Your results

The tool puts the results into the folder `projects/<name of your mask file>/`, next to `my_designs`:
- `6_exploded_view.png`: the exploded-view image, with the labels. With more than one view, each view has its
  own image, with the name of the view in the file name.
- `5_render.blend`: the 3D scene. Open it in Blender to change it by hand.
- `stack.yaml`: your answers.

## Documents

All the documents are in the folder [`docs/`](docs/):
- [`docs/manual.md`](docs/manual.md): the full manual. The questions, the keys, the results, the answers file,
  the folder map and the limits.
- [`docs/public/`](docs/public/): the guides for developers (people and AI agents) who change the code.
