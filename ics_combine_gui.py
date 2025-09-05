import os
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox

# Function to extract VEVENT blocks from ICS content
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

# Main application class
class ICSCombineApp:

    def __init__(self, root):
        self.root = root
        self.root.title("ICS Combine")
        self.selected_files = []
        self.target_dir = r"c:\users\jerja\downloads"

        self.dir_label = tk.Label(root, text=f"Target Directory: {self.target_dir}")
        self.dir_label.pack(pady=5)

        self.dir_entry = tk.Entry(root, width=60)
        self.dir_entry.insert(0, self.target_dir)
        self.dir_entry.pack(pady=5)
        self.dir_entry.bind('<Return>', self.manual_dir_entry)

        self.select_dir_btn = tk.Button(root, text="Select Directory", command=self.select_directory)
        self.select_dir_btn.pack(pady=5)

        self.refresh_files_btn = tk.Button(root, text="Refresh File List", command=self.refresh_file_list)
        self.refresh_files_btn.pack(pady=5)

        self.files_listbox = tk.Listbox(root, width=60, height=12, selectmode=tk.MULTIPLE)
        self.files_listbox.pack(pady=5)

        self.combine_btn = tk.Button(root, text="Combine Selected", command=self.combine_selected_files)
        self.combine_btn.pack(pady=10)

        self.refresh_file_list()

    def manual_dir_entry(self, event=None):
        path = self.dir_entry.get()
        if os.path.isdir(path):
            self.target_dir = path
            self.dir_label.config(text=f"Target Directory: {self.target_dir}")
            self.refresh_file_list()
        else:
            messagebox.showerror("Error", f"Invalid directory: {path}")

    def select_directory(self):
        # Use askopenfilename to show both .ics files and directories
        file_path = filedialog.askopenfilename(
            initialdir=self.target_dir,
            title="Select Directory or ICS File",
            filetypes=[("ICS files", "*.ics"), ("All files", "*.*")]
        )
        if file_path:
            # If a file is selected, use its directory
            dir_path = os.path.dirname(file_path)
            self.target_dir = dir_path
            self.dir_entry.delete(0, tk.END)
            self.dir_entry.insert(0, self.target_dir)
            self.dir_label.config(text=f"Target Directory: {self.target_dir}")
            self.refresh_file_list()

    def refresh_file_list(self):
        self.files_listbox.delete(0, tk.END)
        try:
            entries = os.listdir(self.target_dir)
            dirs = [e for e in entries if os.path.isdir(os.path.join(self.target_dir, e))]
            ics_files = [e for e in entries if e.lower().endswith('.ics') and os.path.isfile(os.path.join(self.target_dir, e))]
            for d in sorted(dirs):
                self.files_listbox.insert(tk.END, f"[DIR] {d}")
            for f in sorted(ics_files):
                self.files_listbox.insert(tk.END, f)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to list directory: {e}")

    def combine_selected_files(self):
        selected_indices = self.files_listbox.curselection()
        selected_files = []
        for idx in selected_indices:
            entry = self.files_listbox.get(idx)
            if entry.startswith('[DIR] '):
                continue
            selected_files.append(os.path.join(self.target_dir, entry))
        self.selected_files = selected_files
        self.combine_files()

    # Removed duplicate select_directory method

    def combine_files(self):
        if not self.selected_files:
            messagebox.showerror("Error", "No files selected.")
            return
        all_vevents = []
        for ics_file in self.selected_files:
            try:
                with open(ics_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    vevents = extract_vevents(content)
                    all_vevents.extend(vevents)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to read {ics_file}: {e}")
                return
        if not all_vevents:
            messagebox.showinfo("No Events", "No VEVENT blocks found in selected files.")
            return
        now_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = os.path.join(self.target_dir, f"{now_str}_combined.ics")
        try:
            with open(output_filename, 'w', encoding='utf-8') as out:
                out.write("BEGIN:VCALENDAR\n")
                out.write("VERSION:2.0\n")
                out.write("PRODID:-//ics_combine//EN\n")
                for vevent in all_vevents:
                    out.write(vevent + "\n")
                out.write("END:VCALENDAR\n")
            messagebox.showinfo("Success", f"Combined ICS file saved to:\n{output_filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to write output file: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ICSCombineApp(root)
    root.mainloop()
