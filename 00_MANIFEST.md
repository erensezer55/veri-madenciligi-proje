# 00 MANIFEST: Veri Madenciliği Projesi (Gelir Grubu ve Yaşam Beklentisi)

Bu dosya paketteki her dosyanın kaynağını ve durumunu listeler.

**Kaynak sütunu anlamı:**
- *Dosya*: Çalıştırılan Kaggle notebook'undan veya betikten doğrudan indirilip eklendi.
- *Sohbet çıktısı*: Notebook'un yazdırdığı çıktı, kullanıcı tarafından metin olarak paylaşıldı ve birebir CSV/JSON'a aktarıldı.
- *Ara sürüm*: Eski ya da çalıştırma ayarı farklı bir sürümden. Nihai sonuç olarak kullanılmamalı.

## kod/

| Dosya | Kaynak | Açıklama |
|---|---|---|
| veri_toplama_v2.py | Dosya | WB API v2'den çekme (internet yoksa elle indirilen CSV'ler), ülke-yıl paneli üretimi, t-1 gecikme |
| siniflandirma.ipynb | Dosya | Gelir grubu sınıflandırması: ülke bazlı CV, rastgele bölme karşılaştırması, hiperparametre, zaman bazlı doğrulama, kayma tanısı, nihai model |
| regresyon.ipynb | Dosya | Yaşam beklentisi regresyonu: 14 model (+3 opsiyonel), ülke bazlı CV, Friedman/Holm, zaman pencereleri, tek adım, öğrenme eğrisi, seed/test oranı, hata analizi |

## veri/

| Dosya | Kaynak | Açıklama |
|---|---|---|
| wb_gelir_esikleri.csv | Dosya | WB OGHIST tablosundan, 2000–2023 gelir grubu eşikleri |
| kaynak_log.json | Dosya | Her gösterge için kod, ad, kaynak ve erişim tarihi (betik çıktısı) |
| eksik_veri_raporu_ilk_calisma.csv | Dosya | İlk çalıştırmadaki doluluk oranları (gelir_grubu o an boştu) |
| panel_tum.csv | **Eksik, paketin dışında** | 5.208 satırlık ana veri. Kaggle dataset `veri-madenciligi-proje1` içinde |

## belgeler/

| Dosya | Kaynak | Açıklama |
|---|---|---|
| KAYNAKLAR.md | Dosya | Her gösterge ve eşik kaynağı; kurum adları teyit edilecek (aşağıya bakın) |
| VERI_KARTI_gelir_grubu_yasam_beklentisi.md | Dosya | Veri seti kartı: değişkenler, etiket tanımı, eksik veri, sızıntı önlemleri, sınırlılıklar |

## sonuclar/siniflandirma/

| Dosya | Kaynak | Açıklama |
|---|---|---|
| cv_sonuclari_10kat.csv | Dosya | 10 katlı ülke bazlı CV, 15 model (ana sonuç) |
| cv_sonuclari_ilk_5kat_ara.csv | Ara sürüm | İlk 5 katlı çalıştırma (FAST_MODE). Karşılaştırma amaçlı |
| ulke_vs_rastgele.csv | Dosya | Ülke bazlı CV ile rastgele bölme karşılaştırması |
| summary_ara_catboost.json | Ara sürüm | İlk çalıştırmanın özeti (CatBoost). Nihai model Extra Trees olduğu için geçerli değil |
| final_metrik.json | Sohbet çıktısı | Nihai model (Extra Trees), 2019–2023 test sonucu |
| hiperparametre_sonuclari.csv | Sohbet çıktısı | Ayarlı ve varsayılan model karşılaştırması |
| zaman_bazli_dogrulama.csv | Sohbet çıktısı | 4 pencere, 7 model |
| dagilim_kaymasi.csv | Sohbet çıktısı | Pencere bazında sınıf oranları, eğitim vs test |
| yil_bazli_dogruluk.csv | Sohbet çıktısı | Extra Trees'in yıl bazlı doğruluğu |
| tek_adim_vs_cok_adim.csv | Sohbet çıktısı | Yıllık yeniden eğitim ile sabit model karşılaştırması |
| permutasyon_final.csv | Sohbet çıktısı | Nihai modelin permütasyon önemi |

**Kaggle'dan eklendi:** PNG grafikler (eda, karmaşıklık matrisleri, yıl bazlı doğruluk).

**Kaggle son çalıştırması (5 kat, `kaggle_son_calistirma_5kat/` klasörü):** Bu klasör Kaggle'daki son çalıştırmanın tam çıktısıdır, bilgi amaçlı saklanıyor. Bu çalıştırma 5 katlı CV ile yapıldı ve `summary.json`, `permutasyon_onemi.csv`, `cv_sonuclari.csv`, `ulke_vs_rastgele.csv` dosyaları bu çalıştırmaya aittir. Rapordaki sayılar için **ana klasörde** (10 kat, sonuclar/siniflandirma/ içinde) yer alan dosyalar kullanılmalıdır. Örneğin "Extra Trees 10 kat CV = 0.704" sayısı `cv_sonuclari_10kat.csv` dosyasından gelir. Kaggle 5 kat klasöründeki değerler farklıdır (ör. 0.695) ve raporda karıştırılmamalıdır.

## sonuclar/regresyon/

| Dosya | Kaynak | Açıklama |
|---|---|---|
| cv_sonuclari.csv | Dosya | Ülke bazlı CV, 17 model (R², MAE, RMSE, MAPE) |
| ulke_vs_rastgele_reg.csv | Dosya | Ülke bazlı ve rastgele bölme R² karşılaştırması |
| seed_test_orani.csv | Dosya | 10 seed × 4 test oranı, R² dağılımı |
| hata_ulke.csv | Dosya | Ülke bazında ortalama mutlak hata (test) |
| zaman_bazli_reg.csv | Dosya | 4 pencere, 7 model, R² ve MAE |
| final_metrik.json | Sohbet çıktısı | Nihai model (Extra Trees), test: R² 0.750, MAE 2.66 yıl |
| hiperparametre_reg.csv | Sohbet çıktısı | Ayarlı ve varsayılan karşılaştırma |
| permutasyon_onemi.csv | Sohbet çıktısı | Nihai modelin permütasyon önemi |
| tek_adim_reg.csv | Sohbet çıktısı | Yıllık yeniden eğitim ile sabit model |
| final_metrik_catboost_ara.json | Ara sürüm | İlk çalıştırmadaki CatBoost sonucu. Nihai değil |

**Kaggle'dan eklendi:** `eda.png`, `artik_analizi.png`, `ogrenme_egrisi.png`, `summary.json`, `hata_yil.csv`.

**Önemli: Regresyon sonuçları FAST_MODE = True (5 kat CV) ile üretildi.** `summary.json` içindeki `fast_mode: true` bunu gösteriyor. Sınıflandırmada 10 katlı nihai sonuçlar var, regresyonda yok. Rapor için regresyon notebook'u `FAST_MODE = False` ile tekrar çalıştırılmalı. Mevcut regresyon sayıları (R² 0.705, test R² 0.750) 5 katlı tahminlerdir ve nihai rakam olarak kullanılmadan önce yenilenmeli. Kaggle'daki son çalıştırma tam olarak `kaggle_son_calistirma_5kat/` klasöründe saklanıyor.

## Kaydedilmeyen

- **Eğitilmiş modeller paketin dışında da kaydedilmedi.** Notebook'lar model dosyası yazmıyor. Gerekirse `joblib.dump` ile ekleyin.
- **Zaman bazlı sınıflandırma tablosunda** Extra Trees'in dört pencere değerleri tam listelenmiştir.

## Doğrulama notu

Sohbet çıktısından alınan dosyalar birebir aktarıldı. Kaggle'dan indirildiğinde içerik aynı olmalı. Farklılık görürseniz Kaggle çıktısını esas alın.
