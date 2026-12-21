"""Run python film.py -h for all scene sampling and export options."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
from atlas.reel import main

if __name__ == "__main__":
    main()
