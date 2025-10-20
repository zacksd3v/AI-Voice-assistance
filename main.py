import pygame
import speech_recognition as sr
import pyttsx3
import os
import random
import time
import threading
import sys
import webbrowser
import requests


# Initialize PyGame for animation
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Voice Assistant with Animation")
clock = pygame.time.Clock()

# Initialize voice engine
engine = pyttsx3.init()
engine.setProperty('rate', 150)  # Slower speech for clarity

# Animation elements
class AnimatedElement:
    def __init__(self):
        self.particles = []
        self.state = "idle"  # listening, processing, speaking
        self.visual_feedback = []
        
    def add_particles(self):
        self.particles.append({
            "x": random.randint(0, WIDTH),
            "y": random.randint(0, HEIGHT),
            "size": random.randint(2, 5),
            "speed": random.uniform(0.5, 2),
            "color": (random.randint(50, 200), random.randint(50, 200), random.randint(50, 200))
        })
        
    def update_particles(self):
        for p in self.particles[:]:
            p["y"] -= p["speed"]
            if p["y"] < 0:
                self.particles.remove(p)
                
    def draw_particles(self):
        for p in self.particles:
            pygame.draw.circle(screen, p["color"], (int(p["x"]), int(p["y"])), p["size"])
            
    def set_state(self, new_state):
        self.state = new_state
        self.visual_feedback = []
        
        if new_state == "listening":
            self.visual_feedback.append({"type": "pulse", "color": (0, 100, 255), "size": 50, "growth": 1})
        elif new_state == "processing":
            self.visual_feedback.append({"type": "spinner", "color": (0, 255, 100), "radius": 40, "speed": 5})
        elif new_state == "speaking":
            self.visual_feedback.append({"type": "waves", "color": (255, 100, 0), "count": 3})

# Voice Assistant Core
class VoiceAssistant:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.mic = sr.Microphone()
        self.animation = AnimatedElement()
        self.running = True
        
    def speak(self, text):
        self.animation.set_state("speaking")
        engine.say(text)
        engine.runAndWait()
        self.animation.set_state("idle")
        
    def listen(self):
        with self.mic as source:
            self.recognizer.adjust_for_ambient_noise(source)
            self.animation.set_state("listening")
            
            try:
                audio = self.recognizer.listen(source, timeout=5)
                self.animation.set_state("processing")
                text = self.recognizer.recognize_google(audio)
                return text.lower()
            except sr.WaitTimeoutError:
                return ""
            except Exception as e:
                print("Error:", e)
                return ""
                
    def handle_command(self, command):
        if not command:
            return
            
        print("Command:", command)
        
        if "open browser" in command:
            self.speak("Opening Chrome browser")
            os.system("start chrome")
            
        elif "open file" in command:
            self.speak("Opening documents folder")
            os.startfile(os.path.expanduser("~/Documents"))

        elif "open youtube" in command:
            self.speak("Youtube is opening")
            webbrowser.open("https://www.youtube.com")

        elif "open google.com" in command:
            self.speak("Google is opening")
            webbrowser.open("https://www.google.com")
        
        elif "open notepad" in command:
            self.speak("Notepad is opening now")
            os.system("notepad")

        elif "shutdown my computer" in command:
            self.speak("Shutting down your computer right now!")
            os.system("shutdown /s /t 0")

        elif "restart my computer" in command:
            self.speak("Restarting your computer right now!")
            os.system("shutdown /r /t 0")
            
        elif "news update" in command or "latest news" in command:
            self.speak("Wait a second i'am Fetching the latest news headlines...")
            try:
                api_key = "ff30362f33ba441aaf5c5a4063461cf3"
                url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={api_key}"
                response = requests.get(url)
                news_data = response.json()

                if news_data["status"] == "ok":
                    for article in news_data["articles"][:3]:  # Top 3 headlines
                        headline = article["title"]
                        self.speak(headline)
                        time.sleep(1)
                else:
                    self.speak("Sorry, I couldn't fetch the news.")
            except Exception as e:
                print("News error:", e)
                self.speak("There was a problem getting the news.")
            
        elif "exit" in command or "quit" in command:
            self.speak("Goodbye!")
            self.running = False
            
        else:
            self.speak("I didn't understand that command")

# Main Loop
def main():
    assistant = VoiceAssistant()
    
    # Animation thread
    def animation_loop():
        while assistant.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    assistant.running = False
            
            # Update animation
            screen.fill((25, 25, 40))  # Dark background
            
            # Add/update particles
            if random.random() < 0.1:
                assistant.animation.add_particles()
            assistant.animation.update_particles()
            assistant.animation.draw_particles()
            
            # State-based visual feedback
            current_time = time.time()
            
            if assistant.animation.state == "listening":
                # Pulse animation
                for fb in assistant.animation.visual_feedback:
                    size = fb["size"] + math.sin(current_time * 3) * 10
                    pygame.draw.circle(screen, fb["color"], (WIDTH//2, HEIGHT//2), int(size), 3)
            
            elif assistant.animation.state == "processing":
                # Spinner animation
                for fb in assistant.animation.visual_feedback:
                    angle = current_time * fb["speed"]
                    points = []
                    for i in range(3):
                        px = WIDTH//2 + math.cos(angle + i * 2 * math.pi/3) * fb["radius"]
                        py = HEIGHT//2 + math.sin(angle + i * 2 * math.pi/3) * fb["radius"]
                        points.append((px, py))
                    pygame.draw.polygon(screen, fb["color"], points)
            
            pygame.display.flip()
            clock.tick(60)
    
    # Start animation in separate thread
    anim_thread = threading.Thread(target=animation_loop)
    anim_thread.start()
    
    # Main voice loop
    try:
        assistant.speak("FUDMA Ai initialized. How can I help you?")
        
        while assistant.running:
            command = assistant.listen()
            if command:
                assistant.handle_command(command)
                
    except KeyboardInterrupt:
        assistant.running = False
    
    anim_thread.join()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    import math  # Needed for animations
    main()