import sys
import os
from extractor import extract_all_subtitles
from translator import translate_to_english
from srt_writer import write_srt

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <video_file>")
        sys.exit(1)

    video_path = sys.argv[1]
    if not os.path.exists(video_path):
        print(f"File not found: {video_path}")
        sys.exit(1)

    print("=== Step 1: Extracting subtitles from video ===")
    raw_subtitles = extract_all_subtitles(video_path)

    print(f"\n=== Step 2: Translating {len(raw_subtitles)} segments ===")
    translated = []
    for start, end, korean in raw_subtitles:
        english = translate_to_english(korean)
        print(f"  KO: {korean}")
        print(f"  EN: {english}\n")
        translated.append((start, end, english))

    output_path = os.path.splitext(video_path)[0] + ".srt"
    print("=== Step 3: Writing SRT ===")
    write_srt(translated, output_path)

if __name__ == "__main__":
    main()