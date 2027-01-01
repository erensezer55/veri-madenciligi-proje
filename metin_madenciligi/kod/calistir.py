"""Tüm adımları sırayla çalıştırır, çıktıyı ciktilar/calisma_kaydi.txt'ye yazar, veri_paketi'nin değişmediğini sınar."""
import os
import platform
import subprocess
import sys

import numpy
import pandas
import scipy
import sklearn

from ortak import *

once = veri_ozetleri()
kayit = [f"python {platform.python_version()} | scikit-learn {sklearn.__version__} | pandas {pandas.__version__} "
         f"| numpy {numpy.__version__} | scipy {scipy.__version__}"]
for ad in ["01_ayirma.py", "02_ikili.py", "03_konu.py", "04_konu_modelleme.py", "05_hata_inceleme.py"]:
    r = subprocess.run([sys.executable, str(KOK / ad)], capture_output=True, text=True, encoding="utf-8",
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    kayit.append(f"\n########## {ad} (çıkış kodu {r.returncode})\n{r.stdout}{r.stderr}")
    if r.returncode:
        break
degisti = veri_ozetleri() != once
kayit.append(f"\nveri_paketi değişti mi: {degisti}")
(CIKTI / "calisma_kaydi.txt").write_text("\n".join(kayit), encoding="utf-8")
print("\n".join(kayit[-2:]))
sys.exit(int(degisti or r.returncode != 0))
