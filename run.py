import sys
from pathlib import Path
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
import os
os.chdir(root)
from src.main import main
if __name__ == "__main__":
    main()
