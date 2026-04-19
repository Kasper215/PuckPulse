# Hockey Club Information System

## Description
A Clean Architecture based system for managing a hockey club.

## Requirements
- Python 3.10+
- Tkinter (standard library)

## Installation
You can install the project in editable mode:
```bash
pip install -e .
```

## Running
```bash
python main.py
```
Or if installed:
```bash
puckpulse
```

## Building Executable (Windows)
To create a standalone `.exe` file, run the following command or use `compile.bat`:
```bash
pyinstaller --clean PuckPulse.spec
```
The result will be in the `dist` folder.


## Features
- Auth (admin/user)
- Player/Coach/Match management
- Equipment issuing
- JSON storage
- Logging
