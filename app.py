import sys
import tkinter as tk
from tkinter import filedialog, messagebox
from repair import Path, read, parse, diagnose


def choose(title, folder=False):
    dialog = filedialog.askdirectory if folder else filedialog.askopenfilename
    value = dialog(title=title, parent=window)
    if not value:
        raise InterruptedError()
    return Path(value)


def show(stage, title, body, action, callback):
    step.config(text=stage)
    heading.config(text=title)
    details.config(state="normal")
    details.delete("1.0", "end")
    details.insert("1.0", body)
    details.config(state="disabled")
    primary.config(text=action, command=callback)


def home():
    show("01    /    INTAKE", "Investigate an incident",
         "Open a UTF-8 runbook with one incident ticket. You’ll select the affected root folder and review the proposed change before anything is written.\n\n"
         "EXAMPLE TICKET\n\nIncident INC-204\nHTTP 404 • Help page unavailable\nPath: /docs/help.html\n\n"
         "For a missing file, have a trusted backup ready. Missing directories can be recreated empty.",
         "Open runbook…", intake)


def stopped(error):
    show("SESSION OVERVIEW", "No change made", str(error) or "Selection cancelled.", "New session", home)


def intake():
    try:
        file = choose("Open a text or Markdown runbook")
        text = read(file, 2 << 20).decode("utf-8-sig").replace("\r\n", "\n")
        path, directory = parse(text)
        show("02    /    DIAGNOSIS", "404 This Runbook lied",
             f"Reported missing {'directory' if directory else 'file'}\n{path}\n\nSelect the affected root folder to check this path.\n\n{file.name}\n\n{text[:4000]}",
             "Select affected root…", lambda: review(file, text))
    except (ValueError, OSError) as error:
        stopped(error)


def review(file, text):
    try:
        root = choose("Select affected root folder", True)
        plan = diagnose(text, root)
        method = "Create an empty directory"
        if not plan.directory:
            source = choose(f"Select trusted backup of {plan.target.name}")
            plan = diagnose(text, root, source)
            method = f"Restore from\n{source}\n\nSHA-256\n{plan.digest}"
        show("03    /    APPROVAL", "Review the repair",
             f"Confirmed missing\n{plan.target}\n\n{method}\n\nOnly approve if this is the intended destination and you trust the source. No existing file will be replaced.",
             "Approve and repair", lambda: execute(file, plan))
    except (ValueError, OSError) as error:
        stopped(error)


def execute(file, plan):
    if not messagebox.askyesno("Confirm repair", f"Create this {'directory' if plan.directory else 'file'}?\n\n{plan.target}", default="no"):
        stopped("Repair declined.")
        return
    try:
        result = plan.apply()
        title = "Local repair verified"
    except (ValueError, OSError) as error:
        result = f"{error}\nInspect the destination for a partial change."
        title = "Repair unverified"
    show("04    /    SESSION OVERVIEW", title,
         f"Runbook  •  {file.name}\n\n{plan.target}\n\n{result}\n\nService availability was not tested.",
         "New session", home)


if __name__ == "__main__":
    if "--test" in sys.argv:
        assert parse("Incident 404\nPath: /")[0] == Path("index.html")
        sys.exit(0)
    window = tk.Tk()
    window.title("This Runbook Lied")
    window.geometry("760x620")
    window.minsize(560, 480)
    bg, ink, accent = "#101820", "#edf4fa", "#68e0bd"
    window.configure(bg=bg)
    def label(size, color, text=""):
        widget = tk.Label(window, text=text, bg=bg, fg=color, font=("Helvetica", size, "bold"))
        widget.pack(anchor="w", padx=32, pady=10)
        return widget
    label(15, ink, "This Runbook Lied   /   LOCAL")
    step = label(11, accent)
    heading = label(24, ink)
    bar = tk.Frame(window, bg=bg)
    bar.pack(side="bottom", fill="x", padx=32, pady=24)
    primary = tk.Button(bar, padx=14, pady=9, font=("Helvetica", 13, "bold"))
    primary.pack(side="right")
    tk.Button(bar, text="Reset", command=home, padx=12, pady=9).pack(side="left")
    details = tk.Text(window, wrap="word", bg="#192630", fg=ink, relief="flat",
                      padx=20, pady=18, font=("Helvetica", 14), spacing3=5)
    details.pack(fill="both", expand=True, padx=32)
    home()
    window.mainloop()
