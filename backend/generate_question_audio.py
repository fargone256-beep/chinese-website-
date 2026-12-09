import asyncio
import os
from pathlib import Path

import django
import edge_tts

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django.setup()

from questions.models import Question


async def generate_audio(questions):
    output_dir = Path(__file__).resolve().parent.parent / "frontend" / "public" / "audio"
    output_dir.mkdir(parents=True, exist_ok=True)

    for question in questions:
        file_name = f"question_{question.id}.mp3"
        output_path = output_dir / file_name
        communicate = edge_tts.Communicate(
            question.prompt,
            voice="zh-CN-XiaoxiaoNeural",
        )
        await communicate.save(str(output_path))
        question.audio_url = f"/audio/{file_name}"
    return questions


if __name__ == "__main__":
    questions = list(Question.objects.exclude(prompt=""))
    asyncio.run(generate_audio(questions))
    Question.objects.bulk_update(questions, ["audio_url"])
