"""3. adım: çok etiketli konu sınıflandırması (yalnızca ilgili kayıtlar) ve uçtan uca sınama."""
import importlib

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import cohen_kappa_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import StratifiedKFold

from ortak import *

ikili_model = importlib.import_module("02_ikili").ikili_model


def y_matris(kumeler):
    return np.array([[int(e in k) for e in KONULAR] for k in kumeler])


def konu_egit_tahmin(X_tr, Y_tr, X_te):
    """Bire-karşı-hepsi lojistik regresyon. Karar kuralları sonuçlardan önce sabitlendi:
    olasılık >= 0.5; hiçbiri geçmezse en olası tek etiket; DIGER başka kodla birleşmez."""
    vec = tfidf()
    A, B = vec.fit_transform(X_tr), vec.transform(X_te)
    P = np.column_stack([
        LogisticRegression(C=1.0, class_weight="balanced", max_iter=5000, random_state=SEED)
        .fit(A, Y_tr[:, j]).predict_proba(B)[:, 1] for j in range(len(KONULAR))])
    T = (P >= 0.5).astype(int)
    d = KONULAR.index("DIGER")
    for i in range(len(T)):
        if T[i].sum() == 0:
            T[i, P[i].argmax()] = 1
        elif T[i, d] and T[i].sum() > 1:
            if P[i].argmax() == d:
                T[i] = 0
                T[i, d] = 1
            else:
                T[i, d] = 0
    return T


def satir_kumeleri(T):
    return [frozenset(e for e, v in zip(KONULAR, r) if v) for r in T]


egitim, test = bolumler()
egitim["k"] = egitim["etiket"].map(kume)
ilg = egitim[egitim["k"].map(ilgili_mi) == 1].reset_index(drop=True)
X = metin(ilg).to_numpy()
Y = y_matris(ilg["k"])
n = len(ilg)
print("Konu eğitim kayıtları:", n, "| iki etiketli:", int((Y.sum(1) == 2).sum()))

# Çok etiketli katmanlama yerine: her kayıt, taşıdığı EN SEYREK etikete göre katmanlanır.
sayi = Y.sum(0)
katman = np.array([min(np.flatnonzero(r), key=lambda j: sayi[j]) for r in Y])

en_sik = int(sayi.argmax())
ozet, etiket_f1 = [], []
for tekrar in range(10):
    kat = StratifiedKFold(5, shuffle=True, random_state=SEED + tekrar)
    T = np.zeros_like(Y)
    B = np.zeros_like(Y)
    for tr, te in kat.split(X, katman):
        T[te] = konu_egit_tahmin(X[tr], Y[tr], X[te])
        B[te, Y[tr].sum(0).argmax()] = 1
    for ad, tahmin in [("tfidf_lojistik", T), ("en_sik_etiket", B), ("tum_etiketler", np.ones_like(Y))]:
        ozet.append({"model": ad, "makro_f1": f1_score(Y, tahmin, average="macro", zero_division=0),
                     "mikro_f1": f1_score(Y, tahmin, average="micro", zero_division=0),
                     "birebir": (Y == tahmin).all(1).mean(),
                     "en_az_bir_ortak": ((Y & tahmin).sum(1) > 0).mean()})
    etiket_f1.append(np.column_stack([
        f1_score(Y, T, average=None, zero_division=0),
        precision_score(Y, T, average=None, zero_division=0),
        recall_score(Y, T, average=None, zero_division=0)]))

ozet = pd.DataFrame(ozet).groupby("model").agg(["mean", "std"])
ozet.round(3).to_csv(CIKTI / "konu_cv.csv")
print("\nÇAPRAZ DOĞRULAMA - Claude etiketleriyle uyum, ort (std)")
for ad, s in ozet.iterrows():
    print(ad, {m: f"{s[m, 'mean']:.3f} ({s[m, 'std']:.3f})" for m in s.index.levels[0]})

E = np.stack(etiket_f1)
et = pd.DataFrame({"etiket": KONULAR, "ornek": sayi, "f1": E.mean(0)[:, 0], "f1_std": E.std(0, ddof=1)[:, 0],
                   "f1_min": E.min(0)[:, 0], "f1_max": E.max(0)[:, 0],
                   "kesinlik": E.mean(0)[:, 1], "duyarlilik": E.mean(0)[:, 2]})
et.round(3).to_csv(CIKTI / "konu_etiket_bazinda.csv", index=False)
print("\n" + et.round(3).to_string(index=False))

# ---- Uçtan uca: ikili + konu, ayrık 50 ----
Xt = metin(test).to_numpy()
y2 = egitim["k"].map(ilgili_mi).to_numpy()
ilgili_tahmin = ikili_model().fit(metin(egitim).to_numpy(), y2).predict(Xt)
konu_tahmin = satir_kumeleri(konu_egit_tahmin(X, Y, Xt))
model_k = [k if r else frozenset(["CIKAR"]) for r, k in zip(ilgili_tahmin, konu_tahmin)]
claude_k = list(test["etiket"].map(kume))
insan_k = list(test["insan_etiket"].map(kume))
dolu = [i for i, k in enumerate(insan_k) if k is not None]


def uyum(ad, a, b):
    sa, sb = [yaz_kume(k) for k in a], [yaz_kume(k) for k in b]
    return {"karsilastirma": ad, "n": len(a), "birebir": sum(x == y for x, y in zip(a, b)),
            "birebir_oran": np.mean([x == y for x, y in zip(a, b)]),
            "kappa": cohen_kappa_score(sa, sb),
            "en_az_bir_ortak": sum(bool(x & y) for x, y in zip(a, b))}


def sec(l, idx):
    return [l[i] for i in idx]


tablo = pd.DataFrame([
    uyum("model - Claude (50)", claude_k, model_k),
    uyum("model - Claude (48)", sec(claude_k, dolu), sec(model_k, dolu)),
    uyum("model - insan (48)", sec(insan_k, dolu), sec(model_k, dolu)),
    uyum("Claude - insan (48)", sec(insan_k, dolu), sec(claude_k, dolu)),
])
tablo.round(3).to_csv(CIKTI / "uctan_uca.csv", index=False)
print("\nUÇTAN UCA\n" + tablo.round(3).to_string(index=False))

# Yalnızca konu modeli: Claude'un ilgili dediği 25 test kaydı (CIKAR kapısı olmadan)
idx = [i for i, k in enumerate(claude_k) if "CIKAR" not in k]
A = y_matris(sec(claude_k, idx))
P = y_matris(sec(konu_tahmin, idx))
var = [j for j in range(len(KONULAR)) if A[:, j].sum() > 0]
s = {"n": len(idx), "makro_f1_testte_bulunan_etiketler": f1_score(A, P, labels=var, average="macro", zero_division=0),
     "mikro_f1": f1_score(A, P, average="micro", zero_division=0),
     "birebir": int((A == P).all(1).sum()), "en_az_bir_ortak": int(((A & P).sum(1) > 0).sum())}
pd.DataFrame([s]).round(3).to_csv(CIKTI / "konu_ayrik_test.csv", index=False)
print("\nKonu modeli, Claude'un ilgili dediği test kayıtları:", {k: (round(float(v), 3)) for k, v in s.items()})

# İnsanla ikili uyumsuzluğun ayrışımı
y_i = np.array([ilgili_mi(insan_k[i]) for i in dolu])
y_c = np.array([ilgili_mi(claude_k[i]) for i in dolu])
p = ilgili_tahmin[dolu]
print("\nKarışıklık insan(satır)-model(sütun) [CIKAR, ilgili]:\n", confusion_matrix(y_i, p, labels=[0, 1]))
print("Karışıklık Claude(satır)-model(sütun):\n", confusion_matrix(y_c, p, labels=[0, 1]))
print("Karışıklık insan(satır)-Claude(sütun):\n", confusion_matrix(y_i, y_c, labels=[0, 1]))

cikti = test[["id", "title", "etiket", "insan_etiket"]].copy()
cikti["model_etiket"] = [yaz_kume(k) for k in model_k]
cikti.to_csv(CIKTI / "test_tahminleri.csv", index=False)
