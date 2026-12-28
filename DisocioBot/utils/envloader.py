# ==============================================================================
# ENVIRONMENT & LOGGING LOADER (`envloader.py`)
# ==============================================================================
# Reads ALL-CAPS variables from `.env`, exposes them as `snake_case` globals,
# generates a `.pyi` stub so Zed/basedpyright gives full autocomplete, and
# configures logging on import.

import logging
import os
from collections.abc import Callable
from pathlib import Path

from dotenv import dotenv_values

# Dedicated module logger (avoids Ruff LOG015 root-logger warnings)
logger = logging.getLogger(__name__)

# Dictionary mapping `{snake_case_name: value}` for all loaded `.env` keys
env_variables: dict[str, str] = {}


# Decorator that parses `.env`, injects `snake_case` variables into module scope,
# and updates the `.pyi` type stub before running the wrapped function
def load_env_decorator(
    func: Callable[..., dict[str, str]],
) -> Callable[..., dict[str, str]]:
    def wrapper(
        env_file_name: str = ".env", *args: object, **kwargs: object
    ) -> dict[str, str]:
        # Parse `.env` into a dict without touching `os.environ` yet
        raw_env = dotenv_values(env_file_name)
        g = func.__globals__

        # Base type declarations for `envloader.pyi`
        stub_lines = [
            "env_variables: dict[str, str]",
            "def load_base(env_file_name: str = ...) -> dict[str, str]: ...",
        ]

        for key, val in raw_env.items():
            # Only process non-empty ALL-CAPS keys (e.g., `TELEGRAM_BOT_TOKEN`)
            if val is not None and key.isupper():
                # Set in `os.environ` only if not already defined by the system
                _ = os.environ.setdefault(key, val)
                actual_val = os.environ[key]
                snake_key = key.lower()

                # Save to the dictionary, inject into module globals, and add to stub
                env_variables[snake_key] = actual_val
                g[snake_key] = actual_val
                stub_lines.append(f"{snake_key}: str")

        # Write `envloader.pyi` only if its content changed (avoids extra disk writes)
        stub_content = "\n".join(stub_lines) + "\n"
        stub_path = Path(__file__).with_suffix(".pyi")
        if (
            not stub_path.exists()
            or stub_path.read_text(encoding="utf-8") != stub_content
        ):
            _ = stub_path.write_text(stub_content, encoding="utf-8")

        return func(env_file_name, *args, **kwargs)

    return wrapper


# Configures root logging, silences noisy HTTP polling logs, and returns loaded vars
@load_env_decorator
def load_base(env_file_name: str = ".env") -> dict[str, str]:
    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=logging.INFO,
    )
    # Hide `httpx`/`httpcore` INFO logs so your bot token isn't printed in URLs
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logger.info("Loaded environment from %s", env_file_name)
    return env_variables


# Run automatically when `envloader` is imported
_ = load_base(".env")
