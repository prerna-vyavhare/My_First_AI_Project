import pyttsx3

print("Starting voice test...")

engine = pyttsx3.init('sapi5')

engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)

voices = engine.getProperty('voices')

print("Available voices:")

for voice in voices:
    print(voice.name)

engine.say("Hello! Your AI assistant is working. I can speak now.")
engine.runAndWait()

print("Voice test completed!")