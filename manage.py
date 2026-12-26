import argparse
import os

from app import create_app

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GoodBuy product rankings")
    parser.add_argument(
        "--demo", action="store_true", help="Use a separate demo database"
    )
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    app = create_app("demo" if args.demo else os.getenv("FLASK_CONFIG", "default"))
    app.run(host="127.0.0.1", port=args.port)
else:
    app = create_app(os.getenv("FLASK_CONFIG", "default"))
