import sounddevice as sd
import soundfile as sf
import numpy as np
from pynput import keyboard
import requests
import subprocess
import os

SAMPLE_RATE = 44100
CHANNELS = 1
WEBHOOK_URL = "https://n8n.dizelequefez.com.br/webhook/agenda"
TEMP_WAV = "audio_temp.wav"
OUTPUT_FILE = "audio.flac"

recording = False
audio_data = []

def convert_to_flac(input_file, output_file):
    print("🔄 Convertendo para FLAC 16kHz...")
    try:
        subprocess.run([
            'ffmpeg', '-y',
            '-i', input_file,
            '-ar', '16000',
            '-ac', '1',
            '-map', '0:a',
            '-c:a', 'flac',
            output_file
        ], check=True, capture_output=True)
        os.remove(input_file)  # Remove WAV temporário
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro na conversão: {e.stderr.decode()}")
        return False

def play_audio(file_path):
    print("🔊 Reproduzindo resposta...")
    try:
        # Converter MPGA para WAV para reproduzir
        wav_file = "response.wav"
        subprocess.run([
            'ffmpeg', '-y',
            '-i', file_path,
            wav_file
        ], check=True, capture_output=True)
        
        data, samplerate = sf.read(wav_file)
        sd.play(data, samplerate)
        sd.wait()
        os.remove(wav_file)
    except Exception as e:
        print(f"❌ Erro ao reproduzir: {e}")

def send_audio(file_path):
    print("🔄 Enviando áudio...")
    try:
        with open(file_path, 'rb') as f:
            files = {'prompt': ('audio.flac', f, 'audio/flac')}
            response = requests.post(WEBHOOK_URL, files=files, stream=True)
        
        print(f"✅ Enviado! Status: {response.status_code}")
        
        # Salvar áudio de resposta
        response_audio = "response.mpga"
        with open(response_audio, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        print("✅ Áudio recebido.")
        play_audio(response_audio)
        return response
    except Exception as e:
        print(f"❌ Erro ao enviar: {e}")
        return None

def callback(indata, frames, time, status):
    if recording:
        audio_data.append(indata.copy())

def on_press(key):
    global recording, audio_data
    if key == keyboard.Key.shift and not recording:
        print("🎙️ Gravando...")
        recording = True
        audio_data = []

def on_release(key):
    global recording
    if key == keyboard.Key.shift and recording:
        recording = False
        
        if audio_data:
            audio = np.concatenate(audio_data, axis=0)
            sf.write(TEMP_WAV, audio, SAMPLE_RATE)
            print(f"✅ Áudio capturado.")
            if convert_to_flac(TEMP_WAV, OUTPUT_FILE):
                print(f"✅ Convertido para {OUTPUT_FILE}")
                send_audio(OUTPUT_FILE)
        else:
            print("⚠️ Nenhum áudio gravado.")

print("👉 Segure 'Shift' para gravar áudio. Solte para parar.")
print("   Pressione Ctrl+C para sair.")

with sd.InputStream(samplerate=SAMPLE_RATE, channels=CHANNELS, callback=callback):
    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()