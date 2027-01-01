"""2. adım: ilgili (1) / CIKAR (0). TF-IDF + lojistik regresyon, 200 kayıtta 5 katlı x 10 tekrar."""
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, cohen_kappa_score,
                             confusion_matrix, f1_score)
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline

from ortak import *


def ikili_model():
    return make_pipeline(
        tfidf(), LogisticRegression(C=1.0, class_weight="balanced", max_iter=5000, random_state=SEED))


def olc(y, p):
    return {"dogruluk": accuracy_score(y, p),
            "dengeli_dogruluk": balanced_accuracy_score(y, p),
            "f1_ilgili": f1_score(y, p, pos_label=1, zero_division=0),
            "f1_cikar": f1_score(y, p, pos_label=0, zero_division=0),
            "makro_f1": f1_score(y, p, average="macro", zero_division=0),
            "kappa": cohen_kappa_score(y, p)}


if __name__ == "__main__":
    egitim, test = bolumler()
    X = metin(egitim).to_numpy()
    y = egitim["etiket"].map(kume).map(ilgili_mi).to_numpy()

    satirlar, karisiklik = [], np.zeros((2, 2))
    for tekrar in range(10):
        kat = StratifiedKFold(5, shuffle=True, random_state=SEED + tekrar)
        for ad, kur in [("en_sik_sinif", lambda: DummyClassifier(strategy="most_frequent")),
                        ("tfidf_lojistik", ikili_model)]:
            tahmin = np.empty_like(y)
            for tr, te in kat.split(X, y):
                # Sözlük ve IDF yalnızca bu katın eğitim kısmında öğrenilir (pipeline).
                tahmin[te] = kur().fit(X[tr], y[tr]).predict(X[te])
            satirlar.append({"model": ad, "tekrar": tekrar, **olc(y, tahmin)})
            if ad == "tfidf_lojistik":
                karisiklik += confusion_matrix(y, tahmin, labels=[0, 1])

    cv = pd.DataFrame(satirlar).drop(columns="tekrar").groupby("model").agg(["mean", "std"])
    cv.round(3).to_csv(CIKTI / "ikili_cv.csv")
    print("ÇAPRAZ DOĞRULAMA (200) - Claude etiketleriyle uyum, ort (std)")
    for ad, s in cv.iterrows():
        print(ad, {m: f"{s[m, 'mean']:.3f} ({s[m, 'std']:.3f})" for m in s.index.levels[0]})
    print("Ortalama karışıklık [satır=Claude CIKAR,ilgili; sütun=model]:\n", (karisiklik / 10).round(1))

    # Son model: 200'ün tamamı; ayrık 50 yalnızca burada kullanılır.
    son = ikili_model().fit(X, y)
    pred = son.predict(metin(test).to_numpy())
    y_c = test["etiket"].map(kume).map(ilgili_mi).to_numpy()
    maske = test["insan_etiket"].map(kume).notna().to_numpy()
    y_i = test.loc[maske, "insan_etiket"].map(kume).map(ilgili_mi).to_numpy()

    rng = np.random.default_rng(SEED)

    def aralik(a, b):
        idx = rng.integers(0, len(a), (5000, len(a)))
        return np.percentile((a[idx] == b[idx]).mean(axis=1), [2.5, 97.5])

    karsilastirma = [
        ("model - Claude (50)", y_c, pred),
        ("model - Claude (48)", y_c[maske], pred[maske]),
        ("model - insan (48)", y_i, pred[maske]),
        ("Claude - insan (48)", y_i, y_c[maske]),
        ("en sık sınıf - Claude (50)", y_c, np.ones_like(y_c)),
        ("en sık sınıf - insan (48)", y_i, np.ones_like(y_i)),
    ]
    tablo = []
    for ad, a, b in karsilastirma:
        alt, ust = aralik(a, b)
        tablo.append({"karsilastirma": ad, "n": len(a), **olc(a, b), "dogruluk_alt95": alt, "dogruluk_ust95": ust})
    tablo = pd.DataFrame(tablo)
    tablo.round(3).to_csv(CIKTI / "ikili_ayrik_test.csv", index=False)
    print("\nAYRIK 50")
    print(tablo.round(3).to_string(index=False))

    sozluk = son[0].get_feature_names_out()
    kats = son[1].coef_[0]
    sira = np.argsort(kats)
    print("\nSözlük boyutu:", len(sozluk))
    print("İlgili yönünde:", ", ".join(sozluk[sira[-20:][::-1]]))
    print("CIKAR yönünde:", ", ".join(sozluk[sira[:20]]))
    pd.DataFrame({"terim": np.r_[sozluk[sira[-20:][::-1]], sozluk[sira[:20]]],
                  "katsayi": np.r_[kats[sira[-20:][::-1]], kats[sira[:20]]]}).round(3).to_csv(
        CIKTI / "ikili_terimler.csv", index=False)
