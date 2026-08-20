import sys
import tkinter as tk
from app.ui import ResizerUI


def main():
    """Main entry point for launching the Image Resizer application."""
    root = tk.Tk()
    app = ResizerUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
