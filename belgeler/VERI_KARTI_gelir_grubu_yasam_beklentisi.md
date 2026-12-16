# Veri Kartı: Ülke-Yıl Paneli (Gelir Grubu ve Yaşam Beklentisi)

## 1. Genel bilgi

- **Dosya:** `panel_tum.csv` (işlenmiş, tüm satırlar), ayrıca `eksik_veri_raporu.csv` ve `kaynak_log.json`
- **Analiz birimi:** Ülke-yıl (iso3 × year)
- **Kapsam:** 217 ekonomi, 2000–2023, toplam 5.208 satır (217 × 24)
- **Üretim betiği:** `veri_toplama_v2.py`
- **Veri erişim tarihi:** 30 Kasım 2026
- **Kaynaklar:** `KAYNAKLAR.md` dosyasına bakın

## 2. Amaç

Bu veri seti iki görev için hazırlanmıştır:

1. **Sınıflandırma:** Ülkenin o yılki Dünya Bankası gelir grubu (Düşük, Alt-orta, Üst-orta, Yüksek).
2. **Regresyon:** Doğumda yaşam beklentisi (yıl), t yılı.

Bu veri seti bir eğitim ve portföy çalışması için hazırlanmıştır. Politika kararı için kullanılmamalıdır.

## 3. Değişkenler

| Sütun | Tür | Açıklama | Doluluk |
|---|---|---|---|
| iso3 | metin | ISO3 ülke kodu | %100 |
| ulke | metin | Ülke adı (WB adı) | %100 |
| year | tam sayı | Takvim yılı, 2000–2023 | %100 |
| y | sayısal | Doğumda yaşam beklentisi (yıl), t yılı. **Hedef (regresyon).** | %100 |
| gelir_grubu | kategorik | WB gelir grubu, t yılı. **Hedef (sınıflandırma).** | %91.1 |
| gni_pc | sayısal | GNI kişi başı, Atlas, cari $, t yılı. **Yalnızca etiket üretimi için, X değildir.** | %91.1 |
| saglik_harcamasi_gsyh_t1 | sayısal | Sağlık harcaması (% GSYH), t-1 | %83.5 |
| yetiskin_okuryazarlik_t1 | sayısal | Yetişkin okuryazarlık oranı (%), t-1 | %16.5 |
| internet_kullanici_t1 | sayısal | İnternet kullanan nüfus oranı (%), t-1 | %86.9 |
| kentlesme_t1 | sayısal | Kentsel nüfus oranı (%), t-1 | %95.8 |
| elektrik_erisimi_t1 | sayısal | Elektriğe erişim oranı (%), t-1 | %94.5 |
| issizlik_t1 | sayısal | İşsizlik oranı (%), t-1 | %82.6 |

X değişkenleri bir yıl gecikmelidir: t satırındaki değer t-1 yılının gözlemidir. 2000 yılı satırlarında X değerleri boştur, çünkü 1999 verisi çekilmemiştir.

## 4. Gelir grubu etiketinin tanımı

Etiket, WB'nin Atlas yöntemiyle hesapladığı GNI kişi başı değerinin, aynı takvim yılı için yayımlanan eşiklerle karşılaştırılmasıyla üretilmiştir.

- Düşük: `gni_pc <= low_max`
- Alt-orta: `low_max < gni_pc <= lower_mid_max`
- Üst-orta: `lower_mid_max < gni_pc <= upper_mid_max`
- Yüksek: `gni_pc > upper_mid_max`

Eşikler: WB OGHIST tarihsel tablosu (dosya tarihi 8 Ekim 2026). Tablo, eşikleri takvim yılına göre verir. WB'nin resmî sınıflandırması mali yıla (fiscal year) göre atama yapar, bu nedenle bu veri setindeki etiket WB'nin resmî ülke-yıl etiketiyle birebir aynı olmayabilir. Bu fark, mali yıl kaymasından kaynaklanır ve veri setinin sınırlılıkları arasında belirtilmiştir.

## 5. Eksik veri

- Eksik gözlemler boş bırakılmıştır. Hiçbir değer uydurulmamış ya da doldurulmamıştır.
- **gelir_grubu ve gni_pc:** 464 satır (%8.9) eksiktir. Bu satırlar, o ülke-yıl için GNI verisi bulunmadığı için oluşmuştur. Sınıflandırma çalıştırmasında bu satırlar düşürülür.
- **yetiskin_okuryazarlik_t1:** Yalnızca %16.5 dolu. Bu gösterge ana modelden çıkarılmıştır. Gerekçe: çok sayıda satır düşer, sonuçlar çok küçük bir alt kümeye dayanır. Bu karar `eksik_veri_raporu.csv` ile belgelenmiştir.
- **Diğer X'ler:** %82 ile %96 arasında dolu.

## 6. Sızıntı (leakage) önlemleri

- Etiket kaynağı olan `gni_pc`, X listesinde **yer almaz**.
- `NY.GDP.PCAP.CD` (GDP kişi başı) ve `SP.DYN.IMRT.IN` (bebek ölüm hızı) X'lerden çıkarılmıştır. Birincisi gelir grubuyla doğrudan türetilebilir, ikincisi yaşam beklentisiyle çok yüksek korelasyonludur.
- X'ler t-1 yılına aittir. Hedef t yılına ait olduğu için, t yılının X değerleri modele girmez.

Dikkat: X'lerin bazıları (internet kullanımı, elektrik erişimi) gelir grubuyla güçlü ilişkilidir. Bu bir sızıntı değildir, ancak sınıflandırma sonuçlarını yorumlarken bu ilişki dikkate alınmalıdır.

## 7. Bilinen sınırlılıklar

1. **Y'nin doluluğu %100.** WB'nin yaşam beklentisi serisi, yayımlanmış bir tahmin serisinden derlenmiş olabilir. Bu nedenle bu değerler ülkelerin ham ölçümleri olmayabilir. Ayrıntı için gösterge sayfasının "Source" ve "Notes" bölümüne bakın.
2. **Etiket, WB resmî etiketinden farklı olabilir** (bkz. bölüm 4).
3. **Kapsama ve kalite ülkeye göre değişir.** Özellikle düşük gelirli ülkelerde kayıt kalitesi düşük olabilir.
4. **Nedensellik değil ilişki.** Bu veri seti yalnızca değişkenler arasındaki ilişkileri gösterir. Örneğin sağlık harcaması ile yaşam beklentisi arasındaki ilişki, nedensel bir etki olduğunu kanıtlamaz.
5. **Ülke adları WB'nin güncel adlarıdır.** Tarihsel isim değişiklikleri (ör. eski ülke yapıları) ayrıca ele alınmamıştır.

## 8. Yeniden üretim

1. `veri_toplama_v2.py` dosyasını çalıştırın. İnternet açıksa API'den çeker, kapalıysa `data/raw/` altındaki elle indirilmiş CSV dosyalarını kullanır.
2. Eşik dosyası `data/raw/wb_gelir_esikleri.csv` olarak bulunmalıdır.
3. Betik `data/processed/panel_tum.csv` dosyasını üretir.

## 9. Lisans ve atıf

Lisans ve atıf koşulları `KAYNAKLAR.md` dosyasında belirtilmiştir. Yayımlamadan önce her gösterge sayfasındaki kullanım koşulunu kontrol edin.
