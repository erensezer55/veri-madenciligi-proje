"""arXiv sigorta/aktüerya özetleri: veri hazırlama (Kaggle notebook ortamı).

Çalışan notebook'un hücrelerinden derlenmiş, deneme hücreleri çıkarılmıştır.
Etiketleme bu betiğin dışındadır (etiketler Claude tarafından verilmiştir).
"""
import glob
import hashlib
import json
import os
import re

import pandas as pd

DATA_GLOB = "/kaggle/input/**/arxiv-metadata-oai-snapshot.json"
OUT_DIR = "/kaggle/working/dataset"
SEED = 42
VALIDATION_N = 250
EXPECTED = ["id", "title", "abstract", "categories", "update_date", "license"]

KW_RE = re.compile(
    r"\b(?:insurance|insurer|reinsur|actuar|solvency|annuit|life table|"
    r"loss reserv|chain.ladder|claims? (?:count|cost|frequenc|severit|reserv)|"
    r"ruin probabilit|longevity risk|lee.carter|age.specific mortality|"
    r"mortality (?:forecast|improvement))",
    re.IGNORECASE,
)

# Kılavuz ve filtre ayarında kullanılan 100 özet (sabit keşif kümesi)
KESIF_ID = """
2502.01829 2010.07383 1701.01891 2009.09572 1308.2572 0908.4538 2501.13143 2511.17554 2403.16673 2206.09441
2306.13208 1207.5164 2203.12750 2103.03635 1103.2872 1401.8026 1507.01853 1909.02403 2412.14916 1908.05534
2305.17261 2110.13477 2609.12149 1905.07157 2312.03843 1812.06157 1610.01390 2109.00314 1605.02319 2001.01646
2606.30650 2311.02484 1910.07419 2602.02398 2105.07524 0806.4125 1802.07009 1912.04281 1710.01845 0811.4039
1405.6370 2512.03267 1402.2093 2007.03330 2606.04715 2505.08227 1904.04609 2409.17304 1003.2930 2506.10528
1206.4283 2610.24679 2607.21612 1805.07301 2308.09783 2609.25026 2502.12277 2612.10511 1811.04223 2409.12896
1403.0065 2307.07047 1606.03475 1911.11652 2006.06151 2101.06690 1804.00223 2609.04933 2612.08100 2604.26188
2007.03369 2201.02647 2512.14662 2606.09223 2104.01579 2304.05986 2607.16601 1806.06477 2504.16530 2408.01007
2504.17669 1104.5409 cond-mat/0307226 2406.09105 1203.6507 1510.00616 2211.01116 2309.02814 2501.09434 2002.01647
2112.05319 2512.08890 2111.01239 1205.1533 2609.38582 1305.5915 1601.02149 1505.06298 0910.3752 1609.01807
""".split()


def norm(t):
    return re.sub(r"\s+", " ", (t or "").strip().lower())


def filtrele(data_path):
    stats = {"toplam_satir": 0, "json_hatasi": 0, "eksik_alan": 0,
             "ozet_bos": 0, "filtreden_gecen": 0}
    rows = []
    with open(data_path, encoding="utf-8") as f:
        for line in f:
            stats["toplam_satir"] += 1
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                stats["json_hatasi"] += 1
                continue
            if any(k not in r for k in EXPECTED):
                stats["eksik_alan"] += 1
                continue
            if not norm(r["abstract"]):
                stats["ozet_bos"] += 1
                continue
            text = norm(f"{r['title'] or ''} {r['abstract']}")
            # HIPAA yasasının adındaki "insurance" eşleşme sayılmaz
            text = re.sub(r"health insurance portability and accountability( act)?", "", text)
            if KW_RE.search(text):
                stats["filtreden_gecen"] += 1
                rows.append({k: r.get(k) for k in EXPECTED})
    return rows, stats


def temizle(rows):
    df = pd.DataFrame(rows)
    steps = [("Filtreden geçen ham kayıt", len(df))]
    df["id"] = df["id"].astype(str)
    df = df.drop_duplicates("id")
    steps.append(("Aynı id kopyaları çıkarıldı", len(df)))
    df["ozet_hash"] = df["abstract"].map(lambda t: hashlib.md5(norm(t).encode()).hexdigest())
    df = df.drop_duplicates("ozet_hash")
    steps.append(("Aynı özet kopyaları çıkarıldı", len(df)))
    df["update_date"] = pd.to_datetime(df["update_date"], errors="coerce")
    df["license"] = df["license"].fillna("(belirtilmemiş)")
    df["title"] = df["title"].fillna("")
    summary = pd.DataFrame(steps, columns=["adim", "satir"])
    summary["kayip"] = summary["satir"].diff().fillna(0).astype(int)
    print(summary.to_string(index=False))
    print("Geçersiz tarih:", int(df["update_date"].isna().sum()))
    return df.sort_values("id").reset_index(drop=True)


def main():
    paths = glob.glob(DATA_GLOB, recursive=True)
    if len(paths) != 1:
        raise RuntimeError(f"Tek dosya bekleniyordu, bulunan: {paths}")
    rows, stats = filtrele(paths[0])
    print(stats)
    df = temizle(rows)

    kesif = df[df["id"].isin(KESIF_ID)]
    orneklem = df[~df["id"].isin(KESIF_ID)].sample(VALIDATION_N, random_state=SEED).copy()
    orneklem["etiket"] = ""
    orneklem["etiket_notu"] = ""

    assert df["id"].is_unique, "id tekil değil"
    assert df["abstract"].str.len().min() > 0, "boş özet kaldı"
    assert not set(kesif["id"]) & set(orneklem["id"]), "örneklemler çakışıyor"

    os.makedirs(OUT_DIR, exist_ok=True)
    df.to_csv(f"{OUT_DIR}/arxiv_sigorta_temiz.csv", index=False)
    kesif.to_csv(f"{OUT_DIR}/kesif_ornekleme.csv", index=False)
    orneklem.to_csv(f"{OUT_DIR}/dogrulama_etiketlenecek.csv", index=False)
    print("temiz:", len(df), "| keşif:", len(kesif), "| örneklem:", len(orneklem))


if __name__ == "__main__":
    main()
