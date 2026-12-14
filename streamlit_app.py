"""Root entrypoint untuk deployment 1-klik di Streamlit Community Cloud."""

from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

runpy.run_path(str(ROOT / "frontend" / "app.py"), run_name="__main__")
