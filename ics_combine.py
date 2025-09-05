import sys
import os
from datetime import datetime

def extract_vevents(ics_content):
    vevents = []
    in_vevent = False
    vevent_lines = []
    for line in ics_content.splitlines():
        if line.strip() == "BEGIN:VEVENT":
            in_vevent = True
            vevent_lines = [line]
        elif line.strip() == "END:VEVENT" and in_vevent:
            vevent_lines.append(line)
            vevents.append('\n'.join(vevent_lines))
            in_vevent = False
        elif in_vevent:
            vevent_lines.append(line)
    return vevents

def main():
    if len(sys.argv) < 2:
        print("Usage: python ics_combine.py <file1.ics> <file2.ics> ...")
        sys.exit(1)

    all_vevents = []
    for ics_file in sys.argv[1:]:
        if not os.path.isfile(ics_file):
            print(f"File not found: {ics_file}")
            continue
        with open(ics_file, 'r', encoding='utf-8') as f:
            content = f.read()
            vevents = extract_vevents(content)
            all_vevents.extend(vevents)

    if not all_vevents:
        print("No VEVENT blocks found in provided files.")
        sys.exit(1)

    now_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"{now_str}_combined.ics"

    with open(output_filename, 'w', encoding='utf-8') as out:
        out.write("BEGIN:VCALENDAR\n")
        out.write("VERSION:2.0\n")
        out.write("PRODID:-//ics_combine//EN\n")
        for vevent in all_vevents:
            out.write(vevent + "\n")
        out.write("END:VCALENDAR\n")

    print(f"Combined ICS file written to: {output_filename}")

if __name__ == "__main__":
    main()