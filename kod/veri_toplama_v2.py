"""
veri_toplama.py (v2)
Dünya Bankası (WB) göstergelerinden ülke-yıl paneli üretir.

Çalışma modları:
  1) İnternet açıksa (Kaggle'da Internet = ON): WB API v2'den çeker,
     ham JSON'ları data/raw/ altına kaydeder.
  2) İnternet yoksa: WB'den elle indirilen CSV dosyalarını data/raw/ altına koyun.

Hiçbir eksik değer sentetik olarak doldurulmaz.
"""
import glob
import json
import os
from datetime import date
from urllib import request, error

import pandas as pd

# ----------------------------------------------------------------------
# CONFIG
# ----------------------------------------------------------------------
YEAR_START, YEAR_END = 2000, 2023
RAW_DIR = "data/raw"
OUT_DIR = "data/processed"

# Y: regresyon hedefi
TARGET = "SP.DYN.LE00.IN"  # Yaşam beklentisi, doğumda, toplam (yıl)

# Etiket kaynağı: gelir grubu bu göstergeden üretilir.
# Bu gösterge X'lere GİRMEZ (sızıntı).
LABEL_SRC = "NY.GNP.PCAP.CD"  # GNI kişi başı, Atlas yöntemi, cari $

# X adayları (Öneri 1). Hepsi t-1 yılına gecikmeli alınacak.
FEATURES = {
    "SH.XPD.CHEX.GD.ZS": "saglik_harcamasi_gsyh",
    "SE.ADT.LITR.ZS": "yetiskin_okuryazarlik",
    "IT.NET.USER.ZS": "internet_kullanici",
    "SP.URB.TOTL.IN.ZS": "kentlesme",
    "EG.ELC.ACCS.ZS": "elektrik_erisimi",
    "SL.UEM.TOTL.ZS": "issizlik",
}

# Dışlanan (sızıntı riski) göstergeler, yalnızca not amaçlı:
EXCLUDED_FROM_X = ["NY.GDP.PCAP.CD", "SP.DYN.IMRT.IN"]

# Gelir grubu eşikleri (OGHIST'ten üretilen dosya). Betik eşik uydurmaz.
THRESHOLD_FILE = os.path.join(RAW_DIR, "wb_gelir_esikleri.csv")
# Beklenen sütunlar: year, low_max, lower_mid_max, upper_mid_max

GELIR_ETIKETLERI = ["Düşük", "Alt-orta", "Üst-orta", "Yüksek"]


def ensure_dirs():
    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)


# ----------------------------------------------------------------------
# 1) API ile çekme
# ----------------------------------------------------------------------
def fetch_api(code):
    url = (
        f"https://api.worldbank.org/v2/country/all/indicator/{code}"
        f"?format=json&per_page=20000&date={YEAR_START}:{YEAR_END}"
    )
    with request.urlopen(url, timeout=60) as resp:
        payload = json.load(resp)
    with open(os.path.join(RAW_DIR, f"api_{code}.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)
    rows = payload[1] or []
    df = pd.DataFrame(
        {
            "iso3": [r["countryiso3code"] for r in rows],
            "ulke": [r["country"]["value"] for r in rows],
            "year": [int(r["date"]) for r in rows],
            "value": [r["value"] for r in rows],
        }
    )
    name = rows[0]["indicator"]["value"] if rows else None
    return df, name


def fetch_country_meta_api():
    url = "https://api.worldbank.org/v2/country?format=json&per_page=400"
    with request.urlopen(url, timeout=60) as resp:
        payload = json.load(resp)
    rows = payload[1]
    with open(os.path.join(RAW_DIR, "api_country_meta.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)
    return pd.DataFrame(
        {
            "iso3": [r["id"] for r in rows],
            # WB toplulukları (agregalar) region.id == "NA" ile işaretlenir
            "is_aggregate": [r["region"]["id"] == "NA" for r in rows],
        }
    )


# ----------------------------------------------------------------------
# 2) Manuel CSV okuma (internet yoksa)
# ----------------------------------------------------------------------
def load_manual_indicator(code):
    """WB'nin CSV indirme biçimi: ilk 4 satır meta veri.
    Dosya adı örneği: API_SP.DYN.LE00.IN_DS2_en_csv_v2_*.csv
    """
    matches = glob.glob(os.path.join(RAW_DIR, f"API_{code}_DS2_*.csv"))
    if not matches:
        raise FileNotFoundError(f"{code} için manuel CSV bulunamadı ({RAW_DIR}).")
    raw = pd.read_csv(matches[0], skiprows=4)
    year_cols = [c for c in raw.columns
                 if str(c).isdigit() and YEAR_START <= int(c) <= YEAR_END]
    long = raw.melt(
        id_vars=["Country Name", "Country Code", "Indicator Name"],
        value_vars=year_cols,
        var_name="year",
        value_name="value",
    )
    df = pd.DataFrame(
        {
            "iso3": long["Country Code"],
            "ulke": long["Country Name"],
            "year": long["year"].astype(int),
            "value": long["value"],
        }
    )
    return df, raw["Indicator Name"].iloc[0]


def load_manual_country_meta():
    matches = glob.glob(os.path.join(RAW_DIR, "Metadata_Country_API_*.csv"))
    if not matches:
        raise FileNotFoundError("Metadata_Country_API_*.csv bulunamadı.")
    meta = pd.read_csv(matches[0])
    return pd.DataFrame(
        {
            "iso3": meta["Country Code"],
            # Agregalarda 'Region' boştur
            "is_aggregate": meta["Region"].isna(),
        }
    )


# ----------------------------------------------------------------------
# 3) Giriş noktaları: önce API, olmazsa manuel. Sessiz doldurma yok.
# ----------------------------------------------------------------------
def get_indicator(code, log):
    try:
        df, name = fetch_api(code)
        log.append({"kod": code, "kaynak": "WB API", "ad": name,
                    "erisim_tarihi": date.today().isoformat()})
        return df
    except (error.URLError, TimeoutError, OSError, ValueError) as e:
        print(f"[UYARI] API erişilemedi ({code}): {e}. Manuel CSV deneniyor.")
    df, name = load_manual_indicator(code)  # yoksa FileNotFoundError fırlatır
    log.append({"kod": code, "kaynak": "WB manuel CSV", "ad": name,
                "erisim_tarihi": date.today().isoformat()})
    return df


def get_country_meta():
    try:
        return fetch_country_meta_api()
    except (error.URLError, TimeoutError, OSError, ValueError):
        return load_manual_country_meta()


# ----------------------------------------------------------------------
# 4) Gelir grubu etiketi (eşikler dosyadan)
# ----------------------------------------------------------------------
def add_income_label(panel):
    # Birleştirmede LABEL_SRC sütunu "gni_pc" adıyla eklenir
    if not os.path.exists(THRESHOLD_FILE):
        print(f"[UYARI] {THRESHOLD_FILE} yok. gelir_grubu boş bırakıldı.")
        panel["gelir_grubu"] = pd.NA
        return panel
    esik = pd.read_csv(THRESHOLD_FILE).set_index("year")
    e = panel["year"].map(esik["low_max"])
    lm = panel["year"].map(esik["lower_mid_max"])
    um = panel["year"].map(esik["upper_mid_max"])
    gni = panel["gni_pc"]
    label = pd.Series(pd.NA, index=panel.index, dtype="object")
    label[gni <= e] = GELIR_ETIKETLERI[0]
    label[(gni > e) & (gni <= lm)] = GELIR_ETIKETLERI[1]
    label[(gni > lm) & (gni <= um)] = GELIR_ETIKETLERI[2]
    label[gni > um] = GELIR_ETIKETLERI[3]
    panel["gelir_grubu"] = label
    return panel


# ----------------------------------------------------------------------
# 5) Ana akış
# ----------------------------------------------------------------------
def main():
    ensure_dirs()
    log = []

    meta = get_country_meta()
    codes = [TARGET, LABEL_SRC] + list(FEATURES.keys())

    frames = {}
    for code in codes:
        df = get_indicator(code, log)
        df = df[df["iso3"].isin(meta.loc[~meta["is_aggregate"], "iso3"])]
        frames[code] = df

    # Ülke-yıl iskeleti
    base = frames[TARGET][["iso3", "ulke", "year"]].drop_duplicates()
    panel = base.copy()
    for code in codes:
        if code == TARGET:
            col = "y"
        elif code == LABEL_SRC:
            col = "gni_pc"
        else:
            col = FEATURES[code]
        part = frames[code][["iso3", "year", "value"]].rename(columns={"value": col})
        panel = panel.merge(part, on=["iso3", "year"], how="left")

    panel = panel.sort_values(["iso3", "year"]).reset_index(drop=True)
    panel = add_income_label(panel)

    # X'ler bir yıl gecikmeli (t-1): yıl bazlı birleştirme, satır kaydırma değil
    feat_cols = list(FEATURES.values())
    for c in feat_cols:
        lagged = panel[["iso3", "year", c]].copy()
        lagged["year"] = lagged["year"] + 1
        lagged = lagged.rename(columns={c: f"{c}_t1"})
        panel = panel.merge(lagged, on=["iso3", "year"], how="left")
    panel = panel.drop(columns=feat_cols)

    out_all = os.path.join(OUT_DIR, "panel_tum.csv")
    panel.to_csv(out_all, index=False)

    kapsama = (panel.drop(columns=["iso3", "ulke", "year"])
               .notna().mean().round(3).rename("doluluk_orani"))
    kapsama.to_csv(os.path.join(OUT_DIR, "eksik_veri_raporu.csv"))

    with open(os.path.join(OUT_DIR, "kaynak_log.json"), "w", encoding="utf-8") as f:
        json.dump({"gostergeler": log,
                   "etiket_kaynagi": LABEL_SRC,
                   "dislananlar": EXCLUDED_FROM_X}, f, ensure_ascii=False, indent=2)

    print(f"Panel: {panel.shape[0]} satır, {panel.shape[1]} sütun -> {out_all}")
    print(kapsama.to_string())


if __name__ == "__main__":
    main()
