import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk
import json
import threading
#for this code to run, you must run "pip install pillow"

STATE_FILE = Path(__file__).with_name('status.json')

controls = {
    "up": False,
    "down": False,
    "left": False,
    "right": False,
    "play": False,
    "stop": False
}
def writeState():
    STATE_FILE.write_text(json.dumps(controls, indent=2))


root = tk.Tk()
root.title("GUI")
root.geometry("1920x1080")

icons = {}
def load_png(path, subsample=4):
    img = tk.PhotoImage(file=path).subsample(subsample, subsample)
    icons[path] = img
    return img

upIcon = load_png("up-arrow.png", subsample=4)
leftIcon = load_png("left-arrow.png", subsample=4)
playIcon = load_png("play-arrow.png", subsample=6)
stopIcon = load_png("stop-arrow.png", subsample=3)
rightIcon = load_png("right-arrow.png", subsample=4)
downIcon = load_png("down-arrow.png", subsample=4)
topLeftImageVariable = tk.PhotoImage(file="road.png").subsample(2, 2)
bottomLeftImageVariable = tk.PhotoImage(file="road.png").subsample(2, 2)

def onUp():
    controls["up"] = not controls["up"]
    writeState()
def onDown():
    controls["down"] = not controls["down"]
    writeState()
def onLeft():
    controls["left"] = not controls["left"]
    writeState()
def onRight():
    controls["right"] = not controls["right"]
    writeState()
def onPlay():
    controls["play"] = not controls["play"]
    writeState()
def onStop():
    controls["stop"] = not controls["stop"]
    writeState()

#topleft
topLeftFrame = tk.Frame(root, bd=2, relief="groove")
topLeftFrame.grid(row=0, column=0)
topLeftLabel = tk.Label(topLeftFrame, text="VIDEO STREAM")
topLeftLabel.pack(side="top", fill="both")
topLeftImage = tk.Label(topLeftFrame, image=topLeftImageVariable).pack(side="bottom")

#bottomLeft
bottomLeftFrame = tk.Frame(root, bd=2, relief="groove")
bottomLeftFrame.grid(row=0, column=1)
bottomLeftLabel = tk.Label(bottomLeftFrame, text="VIDEO STREAM")
bottomLeftLabel.pack(side="top", fill="both")
bottomLeftImage = tk.Label(bottomLeftFrame, image=bottomLeftImageVariable).pack(side="bottom")

#topRight
topRightFrame = tk.Frame(root)
topRightFrame.grid(row=1, column=0)

row1 = tk.Frame(topRightFrame)
row1.pack(side="top", fill="x", pady=(16, 8))
tk.Button(row1, image=upIcon, bd=0, command=onUp).pack(anchor="center")

row2 = tk.Frame(topRightFrame)
row2.pack(side="top", pady=8)
tk.Button(row2, image=leftIcon,  bd=0, command=onLeft).pack(side="left", padx=8)
tk.Button(row2, image=playIcon,  bd=0, command=onPlay).pack(side="left", padx=8)
tk.Button(row2, image=stopIcon,  bd=0, command=onStop).pack(side="left", padx=8)
tk.Button(row2, image=rightIcon, bd=0, command=onRight).pack(side="left", padx=8)

row3 = tk.Frame(topRightFrame)
row3.pack(side="top", fill="x", pady=(8, 16))
tk.Button(row3, image=downIcon, bd=0, command=onDown).pack(anchor="center")

tk.Frame(topRightFrame).pack(expand=True, fill="both")

#bottomRight
bottomRightFrame = tk.Frame(root)
bottomRightFrame.grid(row=1, column=1)
logTitleLabel = tk.Label(root, text="USER LOG")
logText = tk.Text(bottomRightFrame, wrap="word", height=20, width=60)
logText.pack(expand=True, fill="both")
logText.insert("end", "USER LOG")

root.grid_columnconfigure(0, minsize=960)
root.grid_columnconfigure(1, minsize=960)
root.grid_columnconfigure(0, minsize=540)
root.grid_columnconfigure(1, minsize=540)
topLeftFrame.grid(row=0, column=0, sticky="nsew")
topRightFrame.grid(row=0, column=1, sticky="nsew")
bottomLeftFrame.grid(row=1, column=0, sticky="nsew")
bottomRightFrame.grid(row=1, column=1, sticky="nsew")

root.mainloop()