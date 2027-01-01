"""1. adım: insan etiketli 50 özeti ayır, sızıntı olmadığını sınama, insan-Claude uyumunu yeniden üret."""
from sklearn.metrics import cohen_kappa_score

from ortak import *

egitim, test = bolumler()
kesif = oku("kesif_claude_etiketli.csv")
havuz = oku("arxiv_sigorta_temiz.csv")

assert len(egitim) == 200 and len(test) == 50
for sutun in ["id", "ozet_hash"]:
    assert not set(egitim[sutun]) & set(test[sutun]), f"eğitim-test çakışması: {sutun}"
    assert not set(egitim[sutun]) & set(kesif[sutun]), f"eğitim-keşif çakışması: {sutun}"
    assert not set(test[sutun]) & set(kesif[sutun]), f"test-keşif çakışması: {sutun}"
print("Eğitim:", len(egitim), "| Ayrık test:", len(test), "| çakışma yok (id ve özet hash)")
print("Havuz:", len(havuz))

for ad, df in [("egitim", egitim), ("test", test)]:
    k = df["etiket"].map(kume)
    print(f"\n{ad}: ilgili={k.map(ilgili_mi).sum()} CIKAR={len(df) - k.map(ilgili_mi).sum()}")
    print({e: int(k.map(lambda s: e in s).sum()) for e in KONULAR})

d = test[test["insan_etiket"].map(kume).notna()]
c, i = d["etiket"].map(kume), d["insan_etiket"].map(kume)
print(f"\nİnsan-Claude ({len(d)} özet)")
print("birebir:", sum(a == b for a, b in zip(c, i)),
      "kappa:", round(cohen_kappa_score(c.map(yaz_kume), i.map(yaz_kume)), 3))
print("ilgili/CIKAR uyumu:", round((c.map(ilgili_mi) == i.map(ilgili_mi)).mean(), 3),
      "kappa:", round(cohen_kappa_score(c.map(ilgili_mi), i.map(ilgili_mi)), 3))
print("en az bir ortak:", sum(bool(a & b) for a, b in zip(c, i)))

egitim[["id"]].to_csv(CIKTI / "egitim_idleri.csv", index=False)
test[["id"]].to_csv(CIKTI / "test_idleri.csv", index=False)
