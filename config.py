import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
FRAME_INTERVAL = 0.5        # 몇 초마다 프레임 캡처할지
SUBTITLE_CROP_RATIO = 0.75  # 화면 아래 몇 % 부터 자막 영역으로 볼지