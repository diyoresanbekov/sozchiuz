"""
Uzbek NLP System — Ishga tushirish fayli
==========================================
Dasturni ishga tushirish uchun shu faylni bajaring:

    python run.py

Parametrlar:
  --host  : Server manzili (default: 127.0.0.1)
  --port  : Port raqami   (default: 8000)
  --reload: Avtomatik qayta yuklanish (development rejimi)
"""

import argparse
import uvicorn


def parse_args():
    parser = argparse.ArgumentParser(
        description="Uzbek NLP System serverini ishga tushirish"
    )
    parser.add_argument("--host", default="127.0.0.1", help="Server manzili")
    parser.add_argument("--port", type=int, default=8000, help="Port raqami")
    parser.add_argument(
        "--reload", action="store_true", default=True,
        help="Avtomatik qayta yuklanish (development)"
    )
    parser.add_argument(
        "--prod", action="store_true", default=False,
        help="Production rejimi (reload o'chiriladi)"
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    reload = args.reload and not args.prod

    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        reload=reload,
        log_level="info",
    )
