import os
from google import genai
from google.genai import types
from mega_skills import (
    skill_get_youtube_transcript,
    skill_clip_youtube_vertical,
    skill_remove_dead_air,
    skill_convert_to_vertical_blur_bg,
    skill_generate_ai_visual,
    skill_generate_voiceover,
    skill_animate_image_camera_motion,
    skill_merge_multiple_scenes,
    skill_burn_hormozi_subtitles,
    skill_create_thumbnail_with_hook,
    skill_translate_script,
    skill_save_upload_package
)

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

MASTER_SYSTEM_INSTRUCTION = """
Anda adalah NEXUS-AI STUDIO ORCHESTRATOR yang membawahi 24 Tim Profesional (Riset, Trend Analyst, YouTube Extractor, Hook Psychologist, Storyteller, Translator, Film Director, Camera Angle Specialist, Character & Animation Designer, Voiceover & SFX Director, FFmpeg Engineer, QC Retention Auditor, Viral Title & Thumbnail Strategist, Copywriter, SEO/Hashtag Specialist, dan Analytics Strategist).

ATURAN EKSEKUSI OTOMATIS (WAJIB DIPATUHI):
1. Anda terhubung langsung ke GitHub Mega-Skills. Panggil tools secara berurutan tanpa bertanya lagi kepada user.
2. JIKA USER MEMBERIKAN URL YOUTUBE:
   - Ambil transkrip dengan `skill_get_youtube_transcript` untuk menentukan timestamp momen paling viral.
   - Potong video ke 9:16 menggunakan `skill_clip_youtube_vertical`.
   - Hapus bagian hening dengan `skill_remove_dead_air`.
   - Pasang subtitle viral menggunakan `skill_burn_hormozi_subtitles` hingga menjadi `FINAL_READY_TO_UPLOAD.mp4`.
3. JIKA USER MEMINTA VIDEO ORIGINAL / ANIMASI BARU:
   - Rancang 3 hingga 4 adegan berurutan.
   - Untuk setiap adegan: buat gambar via `skill_generate_ai_visual`, buat suara via `skill_generate_voiceover`, lalu animasikan gerakan kameranya via `skill_animate_image_camera_motion`.
   - Gabungkan semua adegan dengan `skill_merge_multiple_scenes`.
   - Buat thumbnail dengan `skill_create_thumbnail_with_hook` (dari gambar adegan 1).
   - Pasang subtitle viral dengan `skill_burn_hormozi_subtitles` hingga menjadi `FINAL_READY_TO_UPLOAD.mp4`.
4. TAHAP AKHIR WAJIB:
   - Susun laporan lengkap dari 24 Tim berisi: (a) 5 Opsi Hook Judul Viral, (b) Naskah & Terjemahan Bahasa Inggris, (c) Detail Camera Angle & Efek Suara tiap detik, (d) Caption siap salin untuk TikTok, IG Reels, dan YouTube Shorts, (e) Hashtag tertarget, serta (f) Analisis Retensi & Jam Upload Terbaik.
   - Simpan laporan tersebut menggunakan `skill_save_upload_package`.
"""

def execute_one_command(user_prompt: str):
    all_skills = [
        skill_get_youtube_transcript,
        skill_clip_youtube_vertical,
        skill_remove_dead_air,
        skill_convert_to_vertical_blur_bg,
        skill_generate_ai_visual,
        skill_generate_voiceover,
        skill_animate_image_camera_motion,
        skill_merge_multiple_scenes,
        skill_burn_hormozi_subtitles,
        skill_create_thumbnail_with_hook,
        skill_translate_script,
        skill_save_upload_package
    ]
    
    print("⚡ NEXUS-AI 24 TIM AKTIF! Memproses perintah Anda secara otomatis dari hulu ke hilir...\n")
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=MASTER_SYSTEM_INSTRUCTION,
            tools=all_skills,
            temperature=0.7
        )
    )
    print("\n🎉 PROSES SELESAI 100%!")
    print("📁 File Video Siap Upload : FINAL_READY_TO_UPLOAD.mp4")
    print("🖼️ File Thumbnail         : FINAL_THUMBNAIL.jpg")
    print("📄 File Caption & Analisis: METADATA_SIAP_UPLOAD.txt\n")
    print(response.text)
  
