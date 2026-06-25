import os
import asyncio
import edge_tts
import speech_recognition as sr
import pygame
import tempfile

class AudioInterface:
    def __init__(self, voice="en-US-AriaNeural"):
        self.voice = voice
        self.recognizer = sr.Recognizer()
        pygame.mixer.init()

    def listen(self):
        """Listens to the microphone and returns the recognized text."""
        with sr.Microphone() as source:
            print("[PROXY is listening...]")
            # Adjust for ambient noise
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                print("[Processing speech...]")
                text = self.recognizer.recognize_google(audio)
                print(f"You said: {text}")
                return text
            except sr.WaitTimeoutError:
                return None
            except sr.UnknownValueError:
                print("[Could not understand audio]")
                return None
            except sr.RequestError as e:
                print(f"[Speech recognition error: {e}]")
                return None

    def speak(self, text):
        """Speaks the text using edge-tts with a smooth female voice."""
        print(f"PROXY says: {text}")
        if not text.strip():
            return

        async def _speak():
            communicate = edge_tts.Communicate(text, self.voice)
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_audio:
                temp_file_path = temp_audio.name
                
            await communicate.save(temp_file_path)
            
            # Play the audio using pygame
            pygame.mixer.music.load(temp_file_path)
            pygame.mixer.music.play()
            
            # Wait for audio to finish playing
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
                
            # Unload and clean up
            pygame.mixer.music.unload()
            try:
                os.remove(temp_file_path)
            except Exception:
                pass

        asyncio.run(_speak())

if __name__ == "__main__":
    # Simple test
    audio = AudioInterface()
    audio.speak("Hello Master, I am online and ready.")
    text = audio.listen()
    if text:
        audio.speak(f"I heard you say: {text}")
