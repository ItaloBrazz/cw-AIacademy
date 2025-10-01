import pyaudio
import wave
import time
from datetime import datetime
from typing import Optional
import sys
import select
import threading

def record_audio() -> Optional[str]:
    """Records audio from microphone when user presses Enter and stops when Enter is pressed again.
    
    Returns:
        str: Path to the saved WAV file, or None if recording failed
    """
    CHUNK = 1024
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 44100
    
    audio = pyaudio.PyAudio()
    frames = []
    recording = False
    stop_visual = False
    
    def visual_feedback():
        """Shows visual feedback while recording"""
        symbols = ['●', '○', '●', '○']
        i = 0
        while recording and not stop_visual:
            print(f"\r🔴 Recording {symbols[i % len(symbols)]} ", end='', flush=True)
            i += 1
            time.sleep(0.5)
        if recording:  # Only print newline if we were recording
            print()  # New line after recording stops
    
    def callback(in_data, frame_count, time_info, status):
        if recording:
            frames.append(in_data)
        return (in_data, pyaudio.paContinue)
    
    try:
        stream = audio.open(
            format=FORMAT,
            channels=CHANNELS, 
            rate=RATE,
            input=True,
            frames_per_buffer=CHUNK,
            stream_callback=callback
        )
        
        stream.start_stream()
        print("🎤 Press Enter to start recording, press Enter again to stop...")
        
        visual_thread = None
        
        while True:
            # Check if Enter key was pressed
            if select.select([sys.stdin], [], [], 0.1)[0]:
                sys.stdin.readline()
                if not recording:
                    recording = True
                    stop_visual = False
                    print("🎬 Starting recording...")
                    # Start visual feedback in a separate thread
                    visual_thread = threading.Thread(target=visual_feedback, daemon=True)
                    visual_thread.start()
                else:
                    print("\n⏹️  Stopping recording...")
                    stop_visual = True
                    recording = False
                    break
            time.sleep(0.1)  # Reduce CPU usage
                
        stream.stop_stream()
        stream.close()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"recording_{timestamp}.wav"
        
        print("💾 Saving audio file...")
        with wave.open(filename, 'wb') as wf:
            wf.setnchannels(CHANNELS)
            wf.setsampwidth(audio.get_sample_size(FORMAT))
            wf.setframerate(RATE)
            wf.writeframes(b''.join(frames))
            
        print(f"✅ Audio saved successfully: {filename}")
        return filename
        
    finally:
        audio.terminate()
        
    return None
