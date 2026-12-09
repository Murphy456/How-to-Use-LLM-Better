"""Compatibility command: build all registered courses into dist."""
import json
from build_series import build
if __name__=='__main__':print(json.dumps(build(),ensure_ascii=False))
