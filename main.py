import speech_recognition as sr
import webbrowser
import pygame
import os
import time
from gtts import gTTS
import subprocess
import musicLibrary
import Urllibrary

recognizer = sr.Recognizer()
 
def speak(text):
    try:
        tts = gTTS(text)
        filename = "temp.mp3"
        tts.save(filename)
        
        pygame.mixer.init()
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
        
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
            
        pygame.mixer.music.unload()
        os.remove(filename)
    except Exception as e:
        print(f"Speak Error: {e}")

# -----------paths--------------
brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
def processCommand(c):
    c = c.lower()
    print(f"Processing: {c}")
    
    if "play" in c:
        # Extract song name more safely
        song = c.replace("play", "").strip()
        if song in musicLibrary.music:
            webbrowser.open(musicLibrary.music[song])
        else:
            speak(f"Sorry, I couldn't find {song} in your library.")

    elif "open" in c:
        tab = c.replace("open", "").strip()
        if tab in Urllibrary.allurl:
            webbrowser.open(Urllibrary.allurl[tab])
        else:
            speak(f"Sorry, I couldn't find {tab} in your library.")

    elif "open slide in private" in c:
        subprocess.run([brave_path, "--incognito"])


if __name__ == "__main__":
    speak("Jarvis is online")

    while True:
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                print("Listening for wake word....")
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=3)

            word = recognizer.recognize_google(audio)

            if(word.lower() == "jarvis"):
                speak("Yes")
                # Listen for command
                with sr.Microphone() as source:
                    print("Jarvis is Active...")
                    audio = recognizer.listen(source)
                    command = recognizer.recognize_google(audio)

                    processCommand(command)

        except sr.UnknownValueError:
            pass

        except sr.WaitTimeoutError:
            print("Listening timed out")

        except Exception as e:
            print(f"Error: {e}")
            time.sleep(1)     