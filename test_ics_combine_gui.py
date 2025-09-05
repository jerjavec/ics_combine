import unittest
import tempfile
import os
from ics_combine_gui import extract_vevents, ICSCombineApp
import tkinter as tk

class TestICSCombineGUI(unittest.TestCase):
    def setUp(self):
        # Patch messagebox methods to suppress dialogs
        self._orig_showerror = tk.messagebox.showerror
        self._orig_showinfo = tk.messagebox.showinfo
        tk.messagebox.showerror = lambda *a, **kw: None
        tk.messagebox.showinfo = lambda *a, **kw: None

    def tearDown(self):
        # Restore original messagebox methods
        tk.messagebox.showerror = self._orig_showerror
        tk.messagebox.showinfo = self._orig_showinfo
    def test_extract_vevents_single(self):
        ics = """BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:Test Event\nEND:VEVENT\nEND:VCALENDAR"""
        vevents = extract_vevents(ics)
        self.assertEqual(len(vevents), 1)
        self.assertIn("SUMMARY:Test Event", vevents[0])

    def test_extract_vevents_multiple(self):
        ics = """BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:Event 1\nEND:VEVENT\nBEGIN:VEVENT\nSUMMARY:Event 2\nEND:VEVENT\nEND:VCALENDAR"""
        vevents = extract_vevents(ics)
        self.assertEqual(len(vevents), 2)
        self.assertIn("SUMMARY:Event 1", vevents[0])
        self.assertIn("SUMMARY:Event 2", vevents[1])

    def test_combine_files_creates_output(self):
        # Create two temp .ics files
        with tempfile.TemporaryDirectory() as tmpdir:
            file1 = os.path.join(tmpdir, "a.ics")
            file2 = os.path.join(tmpdir, "b.ics")
            with open(file1, "w", encoding="utf-8") as f:
                f.write("BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:Event 1\nEND:VEVENT\nEND:VCALENDAR")
            with open(file2, "w", encoding="utf-8") as f:
                f.write("BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:Event 2\nEND:VEVENT\nEND:VCALENDAR")
            # Simulate GUI logic
            root = tk.Tk()
            root.withdraw()  # Hide main window
            app = ICSCombineApp(root)
            app.selected_files = [file1, file2]
            app.target_dir = tmpdir
            app.combine_files()
            # Check for output file
            found = False
            for fname in os.listdir(tmpdir):
                if fname.endswith("_combined.ics"):
                    found = True
                    with open(os.path.join(tmpdir, fname), "r", encoding="utf-8") as out:
                        content = out.read()
                        self.assertIn("SUMMARY:Event 1", content)
                        self.assertIn("SUMMARY:Event 2", content)
            self.assertTrue(found)

    def test_no_files_selected(self):
            root = tk.Tk()
            root.withdraw()
            app = ICSCombineApp(root)
            app.selected_files = []
            app.target_dir = os.path.expanduser("~")
            # Should show error dialog, but not raise exception
            try:
                app.combine_files()
            except Exception as e:
                self.fail(f"combine_files raised exception with no files selected: {e}")

    def test_no_vevent_in_files(self):
            with tempfile.TemporaryDirectory() as tmpdir:
                file1 = os.path.join(tmpdir, "empty.ics")
                with open(file1, "w", encoding="utf-8") as f:
                    f.write("BEGIN:VCALENDAR\nEND:VCALENDAR")
                root = tk.Tk()
                root.withdraw()
                app = ICSCombineApp(root)
                app.selected_files = [file1]
                app.target_dir = tmpdir
                try:
                    app.combine_files()
                except Exception as e:
                    self.fail(f"combine_files raised exception with no VEVENT: {e}")

    def test_select_directory(self):
            root = tk.Tk()
            root.withdraw()
            app = ICSCombineApp(root)
            # Simulate directory selection
            old_dir = app.target_dir
            app.target_dir = old_dir  # No change, but should not error
            app.dir_label.config(text=f"Target Directory: {app.target_dir}")
            self.assertEqual(app.dir_label.cget("text"), f"Target Directory: {app.target_dir}")

    def test_select_files(self):
            root = tk.Tk()
            root.withdraw()
            app = ICSCombineApp(root)
            # Simulate file selection
            app.selected_files = ["file1.ics", "file2.ics"]
            app.files_listbox.delete(0, tk.END)
            for f in app.selected_files:
                app.files_listbox.insert(tk.END, f)
            self.assertEqual(app.files_listbox.size(), 2)

    def test_malformed_ics_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            file1 = os.path.join(tmpdir, "bad.ics")
            with open(file1, "w", encoding="utf-8") as f:
                f.write("BEGIN:VEVENT\nSUMMARY:Bad\nEND:VCALENDAR")
            root = tk.Tk()
            root.withdraw()
            app = ICSCombineApp(root)
            app.selected_files = [file1]
            app.target_dir = tmpdir
            try:
                app.combine_files()
            except Exception as e:
                self.fail(f"combine_files raised exception with malformed ICS: {e}")

    def test_default_directory(self):
        root = tk.Tk()
        root.withdraw()
        app = ICSCombineApp(root)
        self.assertEqual(app.target_dir.lower(), r"c:\users\jerja\downloads")
        root = tk.Tk()
        root.withdraw()
        app = ICSCombineApp(root)
        self.assertEqual(app.target_dir.lower(), r"c:\users\jerja\downloads")

    def test_manual_dir_entry_and_refresh(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = tk.Tk()
            root.withdraw()
            app = ICSCombineApp(root)
            app.dir_entry.delete(0, tk.END)
            app.dir_entry.insert(0, tmpdir)
            app.manual_dir_entry()
            self.assertEqual(app.target_dir, tmpdir)
            # Create a .ics file and refresh
            testfile = os.path.join(tmpdir, "test.ics")
            with open(testfile, "w", encoding="utf-8") as f:
                f.write("BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:Test\nEND:VEVENT\nEND:VCALENDAR")
            app.refresh_file_list()
            found = False
            for i in range(app.files_listbox.size()):
                if app.files_listbox.get(i) == "test.ics":
                    found = True
            self.assertTrue(found)

if __name__ == "__main__":
    unittest.main()
