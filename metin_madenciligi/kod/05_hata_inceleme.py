"""5. adım: ayrık 48 kayıtta insan-model ikili uyumsuzluğunun ayrışımı (yalnızca sayım, model değişmez)."""
import pandas as pd

from ortak import *

d = pd.read_csv(CIKTI / "test_tahminleri.csv", dtype={"id": str})
d = d[d["insan_etiket"].map(kume).notna()].copy()
for sutun, ad in [("insan_etiket", "insan"), ("etiket", "claude"), ("model_etiket", "model")]:
    d[ad] = d[sutun].map(kume).map(ilgili_mi)
    print(f"{ad}: ilgili={d[ad].sum()} / {len(d)}")

kacan = d[(d["insan"] == 1) & (d["model"] == 0)]
print("\nİnsan ilgili, model CIKAR:", len(kacan), "| bunların Claude'da da CIKAR olanı:", int((kacan["claude"] == 0).sum()))
fazla = d[(d["insan"] == 0) & (d["model"] == 1)]
print("İnsan CIKAR, model ilgili:", len(fazla), "| bunların Claude'da CIKAR olanı:", int((fazla["claude"] == 0).sum()))
print()
for r in kacan.itertuples():
    print(f"- {r.id} | insan={r.insan_etiket} | claude={r.etiket} | {' '.join(r.title.split())}")
