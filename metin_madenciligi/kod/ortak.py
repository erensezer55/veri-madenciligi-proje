"""Ortak ayarlar ve yardımcı işlevler. veri_paketi yalnızca OKUNUR."""
import hashlib
import os
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

KOK = Path(__file__).resolve().parent
# Kaggle'da veri başka klasördedir; VERI_DIZINI ortam değişkeniyle verilir.
VERI = Path(os.environ.get("VERI_DIZINI") or KOK.parent / "veri")
CIKTI = KOK / "ciktilar"
CIKTI.mkdir(exist_ok=True)

SEED = 42
KONULAR = ["PRIM", "HASAR", "REZERV", "MORTALITE", "RISK", "DIGER"]


def oku(ad):
    return pd.read_csv(VERI / ad, dtype={"id": str})


def metin(df):
    """Analiz metni: başlık + özet, satır sonları sadeleştirilmiş."""
    return (df["title"] + " . " + df["abstract"]).str.replace(r"\s+", " ", regex=True)


def kume(etiket):
    """'RISK;PRIM' -> frozenset; boş etiket -> None."""
    if pd.isna(etiket) or not str(etiket).strip():
        return None
    return frozenset(p.strip() for p in str(etiket).split(";") if p.strip())


def yaz_kume(k):
    return ";".join(sorted(k))


def ilgili_mi(k):
    return int("CIKAR" not in k)


def tfidf():
    # Ayarlar sonuçlara bakılmadan sabitlendi.
    return TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2),
        min_df=2,
        sublinear_tf=True,
        token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z\-]+\b",
    )


def veri_ozetleri():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(VERI.iterdir()) if p.is_file()}


def bolumler():
    """250 örneklemi, insan etiketli 50 (ayrık test) ve kalan 200 (eğitim) olarak böl."""
    orn = oku("claude_etiketli_orneklem.csv")
    insan = oku("insan_etiketleri_50.csv")
    test_maske = orn["id"].isin(insan["id"])
    egitim = orn[~test_maske].reset_index(drop=True)
    test = orn[test_maske].reset_index(drop=True)
    insan_etiket = insan.set_index("id")["etiket"]
    test["insan_etiket"] = test["id"].map(insan_etiket)
    return egitim, test
