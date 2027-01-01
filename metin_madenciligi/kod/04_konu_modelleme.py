"""4. adım: 3.453 kayıtta NMF ile konu modelleme ve etiket şemasıyla karşılaştırma.

Denetimsizdir; etiket kullanmaz. Betimleyici olduğu için tüm havuzda öğrenilir (eğitim/test ayrımı yoktur),
bu nedenle buradan bir başarım (performans) iddiası çıkarılmaz.
"""
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.decomposition import NMF
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, CountVectorizer, TfidfVectorizer
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

from ortak import *

AKADEMIK = ["paper", "study", "results", "result", "model", "models", "based", "using", "approach",
            "method", "methods", "propose", "proposed", "show", "shows", "consider", "provide", "use",
            "used", "new", "analysis", "problem", "data", "obtain", "obtained", "present", "article", "work"]
K_ARALIGI = range(4, 13)

havuz = oku("arxiv_sigorta_temiz.csv")
vec = TfidfVectorizer(stop_words=list(ENGLISH_STOP_WORDS | set(AKADEMIK)), min_df=5, max_df=0.5,
                      sublinear_tf=True, token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z\-]+\b")
X = vec.fit_transform(metin(havuz))
sozluk = vec.get_feature_names_out()
B = CountVectorizer(vocabulary=vec.vocabulary_, token_pattern=vec.token_pattern, binary=True).transform(metin(havuz))
print("Belge x terim:", X.shape)


def nmf(M, k):
    m = NMF(n_components=k, init="nndsvda", random_state=SEED, max_iter=1000)
    return m.fit_transform(M), m.components_


def ust_terim(H, n=10):
    return [np.argsort(h)[::-1][:n] for h in H]


def npmi(H):
    skor = []
    N = B.shape[0]
    for t in ust_terim(H):
        C = (B[:, t].T @ B[:, t]).toarray() / N
        p = np.diag(C)
        v = [(np.log(C[i, j] / (p[i] * p[j])) / -np.log(C[i, j])) if C[i, j] > 0 else -1
             for i in range(len(t)) for j in range(i + 1, len(t))]
        skor.append(np.mean(v))
    return float(np.mean(skor))


def kararlilik(H, k, tekrar=5):
    """%80'lik alt örneklerde bulunan konuların, tam veri konularıyla ilk-10 terim Jaccard benzerliği."""
    rng = np.random.default_rng(SEED)
    a = [set(t) for t in ust_terim(H)]
    skor = []
    for _ in range(tekrar):
        idx = rng.choice(X.shape[0], int(0.8 * X.shape[0]), replace=False)
        b = [set(t) for t in ust_terim(nmf(X[idx], k)[1])]
        J = np.array([[len(x & y) / len(x | y) for y in b] for x in a])
        r, c = linear_sum_assignment(-J)
        skor.append(J[r, c].mean())
    return float(np.mean(skor))


modeller, secim = {}, []
for k in K_ARALIGI:
    W, H = nmf(X, k)
    modeller[k] = (W, H)
    secim.append({"k": k, "npmi": npmi(H), "kararlilik": kararlilik(H, k)})
secim = pd.DataFrame(secim)
secim.round(3).to_csv(CIKTI / "nmf_k_secimi.csv", index=False)
print(secim.round(3).to_string(index=False))

etiketli = oku("claude_etiketli_orneklem.csv")
sira = {i: n for n, i in enumerate(havuz["id"])}
assert etiketli["id"].isin(sira).all()
satir = etiketli["id"].map(sira).to_numpy()
kumeler = etiketli["etiket"].map(kume)
tek = kumeler.map(len).eq(1).to_numpy()
tek_etiket = kumeler[tek].map(yaz_kume).to_numpy()

k_en_iyi = int(secim.loc[secim["npmi"].idxmax(), "k"])
k_sema = 7  # altı konu kodu + CIKAR
print("\nNPMI kuralına göre k =", k_en_iyi, "| şema karşılaştırması için k =", k_sema)

karsilastirma = []
for k in sorted({k_en_iyi, k_sema}):
    W, H = modeller[k]
    # Her sütun aynı ölçeğe getirilir; aksi halde baskın konu ölçek farkından etkilenir.
    atama = (W / np.linalg.norm(W, axis=0)).argmax(1)
    terimler = [", ".join(sozluk[t]) for t in ust_terim(H)]
    boyut = np.bincount(atama, minlength=k)
    ozet = pd.DataFrame({"konu": range(k), "kayit": boyut, "oran": boyut / len(havuz), "ilk_10_terim": terimler})
    ozet.round(3).to_csv(CIKTI / f"nmf_k{k}_konular.csv", index=False)
    print(f"\n=== k={k} ===")
    for r in ozet.itertuples():
        print(f"{r.konu}: n={r.kayit} ({r.oran:.1%}) {r.ilk_10_terim}")

    a = atama[satir]
    uzun = pd.DataFrame({"nmf_konusu": a, "etiket": kumeler.map(list)}).explode("etiket")
    capraz = pd.crosstab(uzun["nmf_konusu"], uzun["etiket"])
    capraz.to_csv(CIKTI / f"nmf_k{k}_claude_capraz.csv")
    print("\nÇapraz tablo (250; iki etiketliler iki sütunda da sayılır):\n", capraz.to_string())
    ilgili_tek = tek_etiket != "CIKAR"
    s = {"k": k, "n_tek_etiketli": int(tek.sum()),
         "nmi": normalized_mutual_info_score(tek_etiket, a[tek]),
         "ari": adjusted_rand_score(tek_etiket, a[tek]),
         "saflik": pd.crosstab(a[tek], tek_etiket).max(axis=1).sum() / tek.sum(),
         "en_sik_sinif_saflik": pd.Series(tek_etiket).value_counts().max() / tek.sum(),
         "n_ilgili_tek": int(ilgili_tek.sum()),
         "nmi_ilgili": normalized_mutual_info_score(tek_etiket[ilgili_tek], a[tek][ilgili_tek]),
         "ari_ilgili": adjusted_rand_score(tek_etiket[ilgili_tek], a[tek][ilgili_tek])}
    karsilastirma.append(s)
    print({m: round(float(v), 3) for m, v in s.items()})
pd.DataFrame(karsilastirma).round(3).to_csv(CIKTI / "nmf_sema_uyumu.csv", index=False)
