# run.py

import argparse
import uvicorn
import yaml
from pydantic import BaseModel
from typing import Any, Optional
from app.main import create_app
from app.config import load_config

# Define Settings model here (or import from app.config if preferred)


def main():
    parser = argparse.ArgumentParser(description="CeventOps Alert Management System")
    parser.add_argument(
        "-c", "--config",
        help="Path to config.yaml",
        default="config.yaml"
    )
    args = parser.parse_args()

    config = load_config(args.config)
    app = create_app(config)

    uvicorn.run(
        app,
        host=config.server.host,
        port=config.server.port,
        reload=False
    )

if __name__ == "__main__":
    main()
