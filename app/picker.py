"""Native local file selection in a separate GUI process."""
import sys, tkinter as tk
from tkinter import filedialog
root=tk.Tk(); root.withdraw(); root.attributes('-topmost',True)
try:
    result=filedialog.askopenfilename(filetypes=[('Catalogue','*.zip *.sqlite'),('All files','*.*')],parent=root) if sys.argv[1]=='file' else filedialog.askdirectory(mustexist=True,parent=root)
    sys.stdout.reconfigure(encoding='utf-8'); print(result)
finally: root.destroy()
