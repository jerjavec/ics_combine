# ics_combine

## Overview

`ics_combine.py` is a Python script for merging multiple `.ics` calendar files into a single file. This is useful for consolidating events from different sources before importing into Google Calendar or other calendar applications.

## Features
- Combines any number of `.ics` files into one
- Extracts all `VEVENT` blocks from each file
- Outputs a new `.ics` file with all events merged

## Usage

Run the script from the command line:

```sh
python ics_combine.py <file1.ics> <file2.ics> ...
```

The script will:
- Read each provided `.ics` file
- Extract all calendar events (`VEVENT` blocks)
- Write a new combined `.ics` file named with the current date and time (e.g., `20250904_153000_combined.ics`)

## Example

```sh
python ics_combine.py calendar1.ics calendar2.ics
```

## Output

The combined file will be created in the current directory. You can then import this file into Google Calendar or any other calendar app that supports `.ics` files.

## Requirements
- Python 3.x

## License
MIT
