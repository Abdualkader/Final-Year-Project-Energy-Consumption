# data/raw/
Stores untouched, raw Building Data Genome Project 2 (BDG2) dataset files.

- `metadata.csv`: BDG2 building metadata (tracked in repository).
- `electricity.csv`: BDG2 raw electricity meter dataset (~166 MB). This file is excluded from Git tracking via `.gitignore` to comply with GitHub's 100 MB file limit.

To download `electricity.csv` on a fresh environment, run:
```bash
python scripts/download_bdg2.py
```
