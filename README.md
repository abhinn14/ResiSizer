# ResiSizer

ML-guided ASIC gate-sizing research prototype.

## Requirements
- Python 3.10+
- Tkinter
- Dependencies listed in `requirements.txt`

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app/studio.py
```

On Ubuntu/WSL, install Tkinter if needed:

```bash
sudo apt install python3-tk
```

## Tests

```bash
python -m unittest discover -s app -p 'test_*.py'
```

## Note

Real ASIC benchmark runs require a compatible OpenROAD setup and ICCAD 2024 gate-sizing benchmark data. Software tests do not represent measured ASIC timing improvements.
