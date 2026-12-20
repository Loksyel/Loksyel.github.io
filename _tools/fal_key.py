"""fal.ai key for the tools. Reads ONE named variable from the private key file in the home folder.
The value is never printed or logged. Change KEY_NAME if your key file uses another name."""
import os

KEY_NAME = "Fal_API_KEY"


def env_key(name, path=os.path.expanduser("~/.env")):
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith(name + "="):
                return line.split("=", 1)[1].strip()
    raise KeyError(name)


KEY = env_key(KEY_NAME)
