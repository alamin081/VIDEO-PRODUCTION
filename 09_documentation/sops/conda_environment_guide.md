# Python Environment Guide (Conda)

This workspace uses a dedicated Conda environment instead of `.venv`.

## Environment Details
- **Environment name:** `video-production`
- **Python version:** `3.13.7`
- **Location:** `C:\Users\md_alamin\.conda\envs\video-production`
- **Interpreter:** `C:\Users\md_alamin\.conda\envs\video-production\python.exe`

## Activation & Deactivation
Activate the environment before running studio scripts:

```powershell
conda activate video-production
```

Deactivate when finished:

```powershell
conda deactivate
```

## Running Diagnostics & Verification
```powershell
conda activate video-production
python "07_scripts\python\studio.py" doctor
python "07_scripts\python\verify_studio.py"
```

## Approved Core Python Packages
- `pillow==11.3.0`
- `numpy==2.5.5`
- `opencv-python-headless==5.1.0.95`
- `scipy==1.18.1`
- `moviepy==2.2.1`

## Portable FFmpeg (Independent of Conda)
- `08_tools\ffmpeg\bin\ffmpeg.exe`
- `08_tools\ffmpeg\bin\ffprobe.exe`

FFmpeg/FFprobe remain workspace-local and independent of Conda. Do not modify the global Windows `PATH`.
