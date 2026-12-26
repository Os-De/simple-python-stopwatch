# Pulse Stopwatch

[![tests](https://github.com/Os-De/simple-python-stopwatch/actions/workflows/tests.yml/badge.svg)](https://github.com/Os-De/simple-python-stopwatch/actions/workflows/tests.yml)

A small desktop stopwatch suite in one Python file, with no dependencies beyond the standard library. It has three modes:
- Stopwatch (laps + split times)
- Timer (countdown + presets)
- Counter (quick tally with steps)

## Run

Needs Python 3.11+ with Tkinter (included on Windows and macOS; on Debian/Ubuntu: `sudo apt install python3-tk`).

```powershell
python main.py
```

On Windows you can also double-click the batch file:

```powershell
run_stopwatch.bat
```

## Shortcuts
- Space: Start/Pause (on the Counter tab: add one step)
- R: Reset (current tab)
- L: Lap (Stopwatch tab)

## Examples 

### Stopwatch
![Stopwatch](examples/StopWatch.png)

### Timer
![Timer](examples/Timer.png)

### Counter
![Counter](examples/StepCounter.png)

## Tests

```bash
python -m unittest
```

## License

[MIT](LICENSE)
