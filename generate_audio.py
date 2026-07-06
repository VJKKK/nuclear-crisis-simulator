import wave
import struct
import math
import random
import os

SAMPLE_RATE = 44100

def generate_frontline_audio(filename, duration=15):
    """
    第一線清理人：【毀滅與絕望】
    包含：燃燒劈啪聲、遠處痛苦哭喊(FM合成)、耳鳴與空間窄化(白噪音接管)
    """
    print(f"Generating {filename} ...")
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        
        num_samples = duration * SAMPLE_RATE
        brown_noise_state = 0.0
        
        for i in range(num_samples):
            t = i / SAMPLE_RATE
            
            # 1. 火焰悶燒聲 (利用布朗噪音近似法 + 隨機木柴劈啪聲)
            white = random.uniform(-1.0, 1.0)
            brown_noise_state = (brown_noise_state + (0.02 * white)) / 1.02
            fire = brown_noise_state * 12000
            if random.random() < 0.005:  # 劈啪爆音
                fire += random.uniform(10000, 25000)
                
            # 2. 遠處的哭喊與尖叫 (利用頻率調變 FM Synthesis 模擬痛苦高音)
            # 使用包絡線(Envelope)讓尖叫聲一波一波地傳來
            scream_env = max(0, math.sin(2 * math.pi * 0.15 * t)) ** 4
            scream_carrier = 1200 + 200 * math.sin(2 * math.pi * 0.5 * t) # 音高扭曲變化
            scream_mod = 10 * math.sin(2 * math.pi * 6 * t) # 顫音 (Vibrato)
            scream = math.sin(2 * math.pi * scream_carrier * t + scream_mod) * 4500 * scream_env
            
            # 3. 空間縮小 / 聽覺窄化 (漸強的高頻耳鳴與白噪音)
            fade_factor = max(0, 1.0 - (t / duration) * 1.2) # 火焰與尖叫逐漸遠去
            ringing_env = (t / duration) ** 2 # 耳鳴感指數上升
            ringing = math.sin(2 * math.pi * 4000 * t) * 3000 * ringing_env + random.uniform(-4000, 4000) * ringing_env
            
            # 混音
            sample = (fire + scream) * fade_factor + ringing
            
            # 限制振幅防止破音
            sample = max(-32767, min(32767, int(sample)))
            data = struct.pack('<h', sample)
            wav_file.writeframesraw(data)

def generate_commander_audio(filename, duration=15):
    """
    應變中心指揮官：【深淵的凝視】
    包含：多頻率干涉的深淵脈動(找不到規律)、高頻理智斷線金屬摩擦聲
    """
    print(f"Generating {filename} ...")
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        
        num_samples = duration * SAMPLE_RATE
        for i in range(num_samples):
            t = i / SAMPLE_RATE
            
            # 1. 深淵的凝視 (30Hz, 37Hz, 43Hz 互相干涉，產生不規律的低頻脈動 Beat Frequencies)
            drone = math.sin(2 * math.pi * 30 * t) + math.sin(2 * math.pi * 37 * t) + math.sin(2 * math.pi * 43 * t)
            drone = drone / 3.0
            
            # 巨獸呼吸般的音量起伏 (Surge)
            surge = (math.sin(2 * math.pi * 0.1 * t) + 1) / 2 # 10秒一個大循環
            drone_mixed = drone * surge * 22000
            
            # 2. 理智斷線的金屬摩擦聲 (極端不協和音程)
            scrape_freq = 2500 + 500 * math.sin(2 * math.pi * 0.3 * t)
            scrape = math.sin(2 * math.pi * scrape_freq * t)
            scrape *= random.uniform(0.5, 1.0) # 加入雜訊破壞完美波形
            
            # 摩擦聲會在低頻安靜時突然出現，刺痛神經
            scrape_env = max(0, math.sin(2 * math.pi * 0.2 * t + 1)) ** 8
            scrape_mixed = scrape * scrape_env * 4000
            
            # 混音
            sample = drone_mixed + scrape_mixed
            
            sample = max(-32767, min(32767, int(sample)))
            data = struct.pack('<h', sample)
            wav_file.writeframesraw(data)

if __name__ == "__main__":
    dir_path = os.path.dirname(os.path.abspath(__file__))
    generate_frontline_audio(os.path.join(dir_path, "frontline.wav"))
    generate_commander_audio(os.path.join(dir_path, "commander.wav"))
    print("Audio generated successfully.")
