import os, sys, string, stat
from PIL import Image, ImageTk
import tkinter as tk
import random

timer = 12 #time left in seconds for player
timeLeft = timer

displayString = "ROUND STARTED" #change this so it shows in label, default is ROUND STARTED

chamber = [0, 0, 0, 0, 0, 1] #chamber with bullets
random.shuffle(chamber)

shotFired = False #used once timer reaches 0

#TODO: GAME OVER SCREEN + FILE DELETE, GAME WIN SCREEN + QUIT APP, ART FOR FIRING BLANK, ART FOR FIRING LIVE
#TODO: ART FOR HIM FIRING BLANK, ART FOR HIM FIRING LIVE, ART FOR HIM DYING
#TODO: HIM RANDOM FIRING, HIM CHAMBER 

#starts everything
def Init():
    Start()

#starts timer, gets called after disclaimer
def TimeManager():
    global timeLeft
    if timeLeft > 0:
        timeLeft -= 1
        minutes = timeLeft // 60
        secs = timeLeft % 60
        return f"{minutes:02d}:{secs:02d}"
    else:
        return "00:00"

#resets timer
def ResetTimer():
    global timeLeft
    timeLeft = timer
    TimeManager()

#call this to shoot, uses chamber to give you 0 for blanks or 1 for live round
#you are aiming toward HIM, betting on a live round
def Shoot():
    global chamber
    return chamber.pop()

#call this when you need to skip, basically you are betting on shooting a blank in this case
def Skip():
    global chamber
    return chamber.pop()

#use this to reset chamber, call this after game over
def ResetChamber():
    global chamber
    chamber = [0, 0, 0, 0, 0, 1]
    random.shuffle(chamber)

#TODO: Make chamber for HIM, only if he runs out of bullet call GAME OVER, not when player runs out
#DONT USE FUNC BELOW
def CheckChamber(): 
    global chamber
    if len(chamber) == 0:
        print("GAME OVER")

#TODO: right now it only has logic to finding file, make sure to add deletion
def GameLost():
    drives = [f"{d}:\\"
              for d in string.ascii_uppercase
              if os.path.exists(f"{d}:\\")]
    if not drives:
        return

    chosenDrive = drives[0]

    for root, dirs, files in os.walk(chosenDrive, topdown=True):
        dirs[:] = [d for d in dirs if os.access(os.path.join(root, d), os.R_OK)]
        for f in files:
            path = os.path.join(root, f)
            if not os.access(path, os.R_OK):
                continue

            if not f[0].isalnum():
                continue
            try:
                attrs = os.stat(path).st_file_attributes
                if attrs & stat.FILE_ATTRIBUTE_HIDDEN:
                    continue
            except Exception:
                continue
            print("Found valid file:", path)
            print("Would delete:", path)
            #below is for detecting wheter its running as py or exe, to know how to relaunch app
            if sys.executable.endswith("python.exe") or sys.executable.endswith("pythonw.exe"):
                os.execv(sys.executable, [sys.executable] + sys.argv)
            else:
                os.execv(sys.argv[0], [sys.argv[0]] + sys.argv[1:])
            return
    print("No valid files found on", chosenDrive)

def GameWon():
    sys.exit()

def Start():
    #create window and everything, make it on top
    root = tk.Tk()
    root.overrideredirect(True)
    root.title("Virtual Russian Poker")
    root.configure(bg="black")
    window_width = 640
    window_height = 480
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width // 2) - (window_width // 2)
    y = (screen_height // 2) - (window_height // 2)
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")
    root.wm_attributes("-topmost", True)
    root.lift()

    #refresh to top every 1 second
    def RefreshToTop():
        root.wm_attributes("-topmost", True)
        root.lift()
        root.after(1000, RefreshToTop)
    root.after(50, RefreshToTop)

    #put back to top when losing focus to other apps
    def OnLosingFocus(_):
        root.wm_attributes("-topmost", True)
        root.lift()
    root.bind("<FocusOut>", OnLosingFocus)

    #use this to reference image paths, so you can use images safely in exe
    def ResourcePath(relativePath):
        if hasattr(sys, "_MEIPASS"):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base_path, relativePath)

    #all of the images should be referenced here
    disclaimerImagePath = Image.open(ResourcePath("assets/Disclaimer.png"))
    gunLoweredImagePath = Image.open(ResourcePath("assets/GunLowered.png"))
    manIdleImagePath = Image.open(ResourcePath("assets/ManIdle.png"))

    #makes image python tkinter compatible
    disclaimerImage = ImageTk.PhotoImage(disclaimerImagePath)
    gunLoweredImage = ImageTk.PhotoImage(gunLoweredImagePath)
    manIdleImage = ImageTk.PhotoImage(manIdleImagePath)

    #this lets you have transparent stuff
    canvas = tk.Canvas(root, width=window_width, height=window_height,
                       bg="white", highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    def IntroAndRender():
        #show disclaimer first
        disclaimerObject = canvas.create_image(window_width//2, window_height//2,
                                            image=disclaimerImage)

        #start rendering the room and start the game, this is the beginning
        def RenderRoom():
            canvas.itemconfigure(disclaimerObject, state="hidden")
            gunObject = canvas.create_image(320, 240, image=gunLoweredImage)
            manIdleObject = canvas.create_image(320, 240, image=manIdleImage)

            TimeManager()

            #zindex: the order of images being displayed
            canvas.tag_raise(disclaimerObject)
            canvas.tag_raise(gunObject, manIdleObject)

            def OnShoot():
                global displayString
                ResetTimer()
                liveShotResult = Shoot()
                if liveShotResult == 1:
                    displayString = "YOU KILLED HIM, GAME WON, QUITTING"
                    def WinDeclaration():
                        GameWon()
                    root.after(5000, WinDeclaration)
                else:
                    displayString = "YOU SHOT HIM WITH BLANK BULLET"

            def OnSkip():
                global displayString
                ResetTimer()
                blankShotResult = Skip()
                if blankShotResult == 1:
                    displayString = "GAME LOST, DELETING RANDOM FILE"
                    def LostDeclaration():
                        GameLost()
                    root.after(2500, LostDeclaration)
                else:
                    displayString = "YOU SHOT YOURSELF WITH BLANK BULLET"
            
            #gui needs to here, it is a necessity
            shootBtn = tk.Button(root, text="Shoot", font=("Arial", 14), command=OnShoot)
            shootBtn.place(x=85, y=100, width=150, height=30)

            skipBtn = tk.Button(root, text="Skip", font=("Times New Roman", 14), command=OnSkip)
            skipBtn.place(x=400, y=150, width=150, height=30)

            turnLabel = tk.Label(root, text="YOUR TURN", font=("Times New Roman", 19))
            turnLabel.place(x=50, y=200, width=200, height=30)

            timerLabel = tk.Label(root, text="00:00", font=("Arial", 24))
            timerLabel.place(x=400, y=50, width=200, height=30)

            infoLabel = tk.Label(root, text="TEST TEST", font=("Times New Roman", 12))
            infoLabel.place(x=175, y=420, width=325, height=20)

            def InfoLabelUpdate():
                infoLabel.config(text=displayString)
                root.after(100, InfoLabelUpdate)
            InfoLabelUpdate()
            
            def TimerAndTurns():
                global timeLeft, shotFired, displayString
                if timeLeft > 0:
                    timeLeft -= 1
                    minutes = timeLeft // 60
                    secs = timeLeft % 60
                    timerLabel.config(text=f"{minutes:02d}:{secs:02d}")
                    root.after(1000, TimerAndTurns)
                else:
                    timerLabel.config(text="00:00")
                    if not shotFired: #auto skips once timer hits 0
                        blankShotResult = Skip()
                        if blankShotResult == 1:
                            displayString = "GAME LOST, DELETING RANDOM FILE"
                            def LostDeclaration():
                                GameLost()
                            root.after(2500, LostDeclaration)
                        else:
                            displayString = "YOU SHOT YOURSELF WITH BLANK BULLET"
                        shotFired = True

                        def RestartLoop():
                            global shotFired
                            ResetTimer()
                            shotFired = False
                            TimerAndTurns()
                        root.after(5000, RestartLoop)
            TimerAndTurns() #start countdown
        root.after(1000, RenderRoom) #after how much time disclaimer goes away
    IntroAndRender()

    root.mainloop()

Init()