from pathlib import Path
import runpy

arquivo_android = Path(__file__).parent / "android" / "main.py"

runpy.run_path(str(arquivo_android), run_name="__main__")
