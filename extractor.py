import cv2
import base64
import re
from openai import OpenAI
from config import OPENAI_API_KEY, FRAME_INTERVAL, SUBTITLE_CROP_RATIO

client = OpenAI(api_key=OPENAI_API_KEY)

def encode_image(frame):
    _, buffer = cv2.imencode(".jpg", frame)
    return base64.b64encode(buffer).decode("utf-8")

def crop_subtitle_area(frame):
    h, w = frame.shape[:2]
    crop_y = int(h * SUBTITLE_CROP_RATIO)
    return frame[crop_y:h, 0:w]

def extract_subtitle_from_frame(frame):
    cropped = crop_subtitle_area(frame)
    b64 = encode_image(cropped)

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{b64}",
                            "detail": "low"   # 비용 절감
                        }
                    },
                    {
                        "type": "text",
                        "text": (
                            "Extract ONLY the Korean subtitle text from this image. "
                            "Do not describe the image. "
                            "If no subtitle exists, return exactly: EMPTY"
                        )
                    }
                ]
            }
        ],
        max_tokens=200
    )

    result = response.choices[0].message.content.strip()
    return None if result == "EMPTY" else result

def extract_all_subtitles(video_path):
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_step = int(fps * FRAME_INTERVAL)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    subtitles = []   # [(start_sec, end_sec, korean_text)]
    prev_text = None
    segment_start = None
    frame_idx = 0

    print(f"FPS: {fps:.1f} | Total frames: {total_frames}")
    print(f"Sampling every {FRAME_INTERVAL}s ({frame_step} frames)\n")

    while True:
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if not ret:
            break

        current_sec = frame_idx / fps
        text = extract_subtitle_from_frame(frame)

        print(f"[{current_sec:.1f}s] {text or '(none)'}")

        # 새로운 자막 등장 또는 자막 변경
        if text != prev_text:
            if prev_text is not None and segment_start is not None:
                subtitles.append((segment_start, current_sec, prev_text))
            segment_start = current_sec if text else None
            prev_text = text

        frame_idx += frame_step

    # 마지막 세그먼트 처리
    if prev_text and segment_start is not None:
        subtitles.append((segment_start, frame_idx / fps, prev_text))

    cap.release()
    return subtitles