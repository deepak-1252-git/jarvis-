import customtkinter as ctk
import tkinter as tk
import threading
import speech_recognition as sr
import pygame
import os
from gtts import gTTS
import webbrowser
import random
import datetime
import subprocess
import pvporcupine
import pyaudio
import music_Library
import Url_library
import system_library


recognizer = sr.Recognizer()
listening = False
animating = False

# -----------paths--------------
brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"

# -----------Waveform Animation--------------
def animate_wave():
    global animating
    if not animating:
        return

    height = 100
    bar_width = 8
    gap = 4

    canvas.delete("wave")

    for i in range(30):
        x1 = i * (bar_width + gap)
        x2 = x1 + bar_width

        bar_height = random.randint(10, 80)
        y1 = (height - bar_height) // 2
        y2 = y1 + bar_height

        canvas.create_rectangle(x1, y1, x2, y2, fill="cyan", tags="wave")

    app.after(100, animate_wave)

# ----------- Speak -----------
def speak(text):
    global animating
    try:
        update_chat("Jarvis", text)

        animating = True
        animate_wave()

        tts = gTTS(text)
        file = "temp.mp3"
        tts.save(file)

        pygame.mixer.init()
        pygame.mixer.music.load(file)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)

        pygame.mixer.music.unload()
        os.remove(file)

        animating = False
        canvas.delete("wave")

    except Exception as e:
        update_chat("Error", str(e))
# ---------------------------------------------------------
#                             Brain 
# ----------------------------------------------------------
def get_response(text):
    text = text.lower()

    if "hello" in text:
        return "Hello, how can I help you?"
    
    elif "your name" in text:
        return "I am Jarvis"

    elif "time" in text:
        return f"The time is {datetime.datetime.now().strftime('%H:%M')}"

# -------------music---------------------------
    elif "play" in text:
        song = text.replace("play", "").strip()
        if song in music_Library.music:
            webbrowser.open(music_Library.music[song])
            return f"Playing {song}"
        else:
            return f"Song {song} not found"
# --------------website------------------------
    elif "open" in text:
        word = text.replace("open", "").strip()

        if word in Url_library.allurl:
            webbrowser.open(Url_library.allurl[word])
            return f"Opening {word}"
        
        elif word in system_library.system:
            os.system(system_library.system[word])
            return f"Opening {word}"
        
        elif "brave" == word:
            subprocess.run([brave_path])
            return "Opening Brave browser"
        
        elif word in ["private", "private window", "incognito"]:
            subprocess.run([brave_path , "--incognito"])
            return "Opening private window"
        else:
            return f"{word} not found"
#-------shutdown -----restart----sleep----lock------
    elif "system" in text:
        word = text.replace("system", "").strip()
        if word in system_library.system:
            os.system(system_library.system[word])
            return f"System going to {word}"
        else:
            return f"System command {word} not found"
    
    elif "stop jarvis" in text:
        stop()
        return "Jarvis is no more"

    else:
        return "Sorry, I didn't understand"

# ----------- Listen -----------
def listen():
    global listening, animating

    speak("Jarvis is online")

    while listening:
        try:
            with sr.Microphone() as source:
                status_var.set("🎤 Listening for wake word...")
                animating = True
                animate_wave()
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)

            word = recognizer.recognize_google(audio)

            if word.lower() == "jarvis":
                speak("Yes")

                with sr.Microphone() as source:
                    status_var.set("🎯 Command mode...")
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)

                    text = recognizer.recognize_google(audio)
                    update_chat("You", text)

                    reply = get_response(text)
                    if reply:
                        speak(reply)

            animating = False
            canvas.delete("wave")

        except Exception as e:
            status_var.set("⚠️ Error")
            update_chat("Error", str(e))

# ----------- UI Actions -----------
def start():
    global listening
    if not listening:
        listening = True
        threading.Thread(target=listen, daemon=True).start()
        status_var.set("🟢 Active")

def stop():
    global listening, animating
    listening = False
    animating = False
    canvas.delete("wave")
    status_var.set("🔴 Stopped")

# ----------- Chat UI -----------
def update_chat(sender, message):
    chat_box.insert("end", f"{sender}: {message}\n\n")
    chat_box.see("end")

# ----------- UI Design -----------
ctk.set_appearance_mode("dark")

app = ctk.CTk()
app.geometry("600x600")
app.title("Jarvis Voice Assistant")

title = ctk.CTkLabel(app, text="🤖 JARVIS", font=("Arial", 24, "bold"))
title.pack(pady=10)

status_var = ctk.StringVar(value="Idle")

status_label = ctk.CTkLabel(app, textvariable=status_var)
status_label.pack()

canvas = tk.Canvas(app, width=400, height=100, bg="#191818", highlightthickness=0)
canvas.pack(pady=10)

chat_box = ctk.CTkTextbox(app, width=500, height=150)
chat_box.pack(pady=10)

ctk.CTkButton(app, text="Start Listening", command=start).pack(pady=10)
ctk.CTkButton(app, text="Stop", command=stop, fg_color="red").pack(pady=5)

app.mainloop()