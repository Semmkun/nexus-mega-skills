import os
import asyncio
import requests
import subprocess
import edge_tts
from youtube_transcript_api import YouTubeTranscriptApi
from faster_whisper import WhisperModel
from PIL import Image, ImageDraw
from deep_translator import GoogleTranslator

def skill_get_youtube_transcript(video_id: str) -> str:
    """Mengambil transkrip lengkap beserta timestamp dari video YouTube untuk dicari momen viralnya."""
    try:
        transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=['id', 'en'])
        formatted = "\n".join([f"[{round(t['start'], 1)}s] {t['text']}" for t in transcript])
        return formatted[:15000]
    except Exception as e:
        return f"Transkrip otomatis tidak tersedia ({str(e)}). Gunakan analisis judul/konteks video."

def skill_clip_youtube_vertical(url: str, start_time: str, end_time: str, output_name: str = "yt_clip_9x16.mp4") -> str:
    """Mengunduh video YouTube dan memotongnya ke format vertikal 9:16 (1080x1920) siap Shorts/Reels/TikTok."""
    raw_file = "temp_yt_full.mp4"
    subprocess.run([
        "yt-dlp", "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]",
        "--merge-output-format", "mp4", "-o", raw_file, url
    ], check=True)
    subprocess.run([
        "ffmpeg", "-y", "-ss", start_time, "-to", end_time, "-i", raw_file,
        "-vf", "crop=ih*9/16:ih,scale=1080:1920",
        "-c:v", "libx264", "-preset", "fast", "-crf", "22",
        "-c:a", "aac", "-b:a", "128k", output_name
    ], check=True)
    return os.path.abspath(output_name)

def skill_remove_dead_air(input_video: str, output_video: str = "no_silence.mp4") -> str:
    """Menghapus bagian hening/jeda napas (dead air) agar retensi penonton tinggi."""
    subprocess.run([
        "ffmpeg", "-y", "-i", input_video,
        "-af", "silenceremove=stop_periods=-1:stop_duration=0.6:stop_threshold=-35dB",
        "-c:v", "copy", output_video
    ], check=True)
    return os.path.abspath(output_video)

def skill_convert_to_vertical_blur_bg(input_video: str, output_video: str = "vertical_blur.mp4") -> str:
    """Mengubah video 16:9 menjadi vertikal 9:16 dengan latar belakang blur sinematik tanpa memotong objek."""
    fc = "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:5[bg];[0:v]scale=1080:-1[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2"
    subprocess.run([
        "ffmpeg", "-y", "-i", input_video, "-filter_complex", fc,
        "-c:v", "libx264", "-preset", "fast", "-c:a", "copy", output_video
    ], check=True)
    return os.path.abspath(output_video)

def skill_generate_ai_visual(prompt_en: str, filename: str, width: int = 1080, height: int = 1920, seed: int = 100) -> str:
    """Membuat gambar/ilustrasi animasi resolusi tinggi 100% gratis tanpa kredit (Pollinations AI / Flux)."""
    encoded = requests.utils.quote(prompt_en)
    url = f"https://pollinations.ai{encoded}?width={width}&height={height}&nologo=true&seed={seed}&model=flux"
    resp = requests.get(url, timeout=60)
    with open(filename, "wb") as f:
        f.write(resp.content)
    return os.path.abspath(filename)

async def _tts_async(text: str, voice: str, rate: str, out_path: str):
    comm = edge_tts.Communicate(text, voice, rate=rate)
    await comm.save(out_path)

def skill_generate_voiceover(text: str, output_mp3: str, lang: str = "id", gender: str = "male", speed: str = "+5%") -> str:
    """Membuat suara dubbing alami gratis (Indonesia/Inggris) dengan pengaturan gender & kecepatan bicara."""
    voices = {
        ("id", "male"): "id-ID-ArdiNeural",
        ("id", "female"): "id-ID-GadisNeural",
        ("en", "male"): "en-US-ChristopherNeural",
        ("en", "female"): "en-US-JennyNeural"
    }
    selected = voices.get((lang, gender), "id-ID-ArdiNeural")
    asyncio.run(_tts_async(text, selected, speed, output_mp3))
    return os.path.abspath(output_mp3)

def skill_animate_image_camera_motion(image_path: str, audio_path: str, camera_move: str, output_mp4: str) -> str:
    """Mengubah gambar diam menjadi video animasi bergerak dengan sudut kamera (zoom_in, zoom_out, pan_right)."""
    if camera_move == "zoom_out":
        zp = "zoompan=z='if(lte(zoom,1.0),1.2,max(1.001,zoom-0.0015))':d=250:s=1080x1920"
    elif camera_move == "pan_right":
        zp = "zoompan=z=1.15:x='min(iw-(iw/zoom),x+2)':d=250:s=1080x1920"
    else:
        zp = "zoompan=z='min(zoom+0.0015,1.2)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=250:s=1080x1920"
    subprocess.run([
        "ffmpeg", "-y", "-loop", "1", "-i", image_path, "-i", audio_path,
        "-vf", f"scale=1080:1920,{zp}",
        "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-b:a", "192k",
        "-pix_fmt", "yuv420p", "-shortest", output_mp4
    ], check=True)
    return os.path.abspath(output_mp4)

def skill_merge_multiple_scenes(scene_files: list, final_merged: str = "merged_raw.mp4") -> str:
    """Menggabungkan seluruh adegan animasi/klip menjadi satu video utuh."""
    list_file = "scenes_list.txt"
    with open(list_file, "w", encoding="utf-8") as f:
        for path in scene_files:
            f.write(f"file '{os.path.abspath(path)}'\n")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file,
        "-c:v", "libx264", "-preset", "fast", "-crf", "22", "-c:a", "aac", final_merged
    ], check=True)
    return os.path.abspath(final_merged)

def skill_burn_hormozi_subtitles(input_video: str, output_video: str = "FINAL_READY_TO_UPLOAD.mp4") -> str:
    """Membuat transkrip otomatis dengan Whisper AI dan menempelkan subtitle kuning tebal gaya viral ke video."""
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(input_video)
    srt_path = "auto_captions.srt"
    with open(srt_path, "w", encoding="utf-8") as f:
        for i, seg in enumerate(segments, start=1):
            s = f"00:{int(seg.start//60):02d}:{seg.start%60:06.3f}".replace(".", ",")
            e = f"00:{int(seg.end//60):02d}:{seg.end%60:06.3f}".replace(".", ",")
            f.write(f"{i}\n{s} --> {e}\n{seg.text.strip().upper()}\n\n")
    style = "FontName=Arial,FontSize=20,Bold=1,PrimaryColour=&H0000FFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=3,Alignment=2,MarginV=80"
    subprocess.run([
        "ffmpeg", "-y", "-i", input_video,
        "-vf", f"subtitles={srt_path}:force_style='{style}'",
        "-c:a", "copy", output_video
    ], check=True)
    return os.path.abspath(output_video)

def skill_create_thumbnail_with_hook(image_path: str, hook_text: str, output_thumb: str = "FINAL_THUMBNAIL.jpg") -> str:
    """Membuat gambar Thumbnail siap upload dengan teks Hook mencolok di atasnya."""
    img = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(img)
    w, h = img.size
    draw.rectangle([(40, int(h*0.7)), (w-40, int(h*0.85))], fill=(0, 0, 0))
    draw.text((60, int(h*0.75)), hook_text.upper()[:40], fill=(255, 255, 0))
    img.save(output_thumb)
    return os.path.abspath(output_thumb)

def skill_translate_script(text: str, target_lang: str = "en") -> str:
    """Menerjemahkan naskah atau caption ke berbagai bahasa secara otomatis."""
    return GoogleTranslator(source='auto', target=target_lang).translate(text)

def skill_save_upload_package(full_report: str, filename: str = "METADATA_SIAP_UPLOAD.txt") -> str:
    """Menyimpan seluruh laporan 24 Tim (Hook Judul, Caption, Hashtag, Camera Angle, Analisis) ke file teks."""
    with open(filename, "w", encoding="utf-8") as f:
        f.write(full_report)
    return os.path.abspath(filename)
  
