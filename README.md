# Veri Madenciliği Projesi: Dünya Bankası Verisiyle Gelir Grubu Sınıflandırması ve Yaşam Beklentisi Regresyonu

Bu proje, 217 ekonomi için 2000–2023 yıllarını kapsayan bir ülke-yıl panelinde iki görev yapar:

1. **Sınıflandırma:** Bir ülkenin o yılki Dünya Bankası gelir grubunu (Düşük, Alt-orta, Üst-orta, Yüksek) tahmin etmek.
2. **Regresyon:** Doğumda yaşam beklentisini (yıl) tahmin etmek.

Bu bir eğitim ve portföy çalışmasıdır. Politika kararları için kullanılmamalıdır.

## Paket yapısı

```
kod/       Notebook'lar ve veri toplama betiği
veri/      Gelir grubu eşikleri, kaynak kaydı, eksik veri raporu
belgeler/  Kaynaklar listesi ve veri kartı
sonuclar/  Sınıflandırma ve regresyon çıktıları
00\_MANIFEST.md   Her dosyanın kaynağı ve durumu
REPORT\_PROMPT.md Rapor yazımı için yönerge
```

Veri seti (`panel\_tum.csv`) bu pakette yoktur. Kaggle'da `veri-madenciligi-proje1` dataset'inde bulunur.

## Nasıl çalıştırılır (Kaggle)

1. Kaggle'da bir dataset oluştur ve `panel\_tum.csv`, `wb\_gelir\_esikleri.csv`, `KAYNAKLAR.md` ve veri kartını yükle. Dataset \*\*Private\*\* kalmalı. `wb\_gelir\_esikleri.csv` lisans belirsizliği nedeniyle bu depoda yoktur. Dünya Bankası OGHIST tablosundan kendiniz elde edip yalnızca Kaggle'daki özel dataset'e yükleyin.
2. Notebook olarak `kod/siniflandirma.ipynb` ve `kod/regresyon.ipynb` dosyalarını içe aktar.
3. Her notebook için **Add Data** ile dataset'i ekle.
4. Accelerator: **None** (CPU).
5. İlk çalıştırmayı `FAST\_MODE = True` ile yap, hata olmadığını gör.
6. Son çalıştırmayı `FAST\_MODE = False` ile yap (10 kat CV, daha fazla arama iterasyonu).

Veriyi yeniden üretmek için `kod/veri\_toplama\_v2.py` kullanılır. İnternet açıksa WB API'den çeker. Kapalıysa `data/raw/` altına elle indirilen CSV'leri koyun ve betiği çalıştırın.

## Ana bulgular

**Sınıflandırma (gelir grubu)**

* Nihai model Extra Trees (varsayılan parametreler). 2019–2023 test: dengeli doğruluk 0.653, F1 makro 0.676, MCC 0.582, kappa 0.569.
* Ülke bazlı CV: Extra Trees 0.704 (10 kat). Üç model (Extra Trees, CatBoost, Random Forest) istatistiksel olarak eşdeğer (ham p ≥ 0.45, Holm düzeltmeli p = 1.000).
* Rastgele bölme, ağaç modellerinde skoru yaklaşık 0.13–0.20 şişiriyor. Ülke kimliği sızıntısı.
* Hiperparametre ayarı CV'de küçük iyileşme sağladı ama test'te düşürdü. Varsayılan parametreler tutuldu.
* Zaman pencerelerinde Extra Trees dört pencerede de en yüksek ortalamayı verdi (0.775).
* Performans zamanla düşüyor. Eğitim sınırından uzaklaştıkça doğruluk azalıyor. Yıllık yeniden eğitim düşüşü büyük ölçüde telafi ediyor. 2019–2021'de tek adım dengeli doğruluk ortalaması 0.810, sabit model 2020–2021'de belirgin düşüyor.
* Permütasyon önemi: elektrik erişimi (0.246), kentleşme (0.108), internet kullanımı (0.085), işsizlik (0.080), sağlık harcaması (0.042).

**Regresyon (yaşam beklentisi)**

* Nihai model Extra Trees (varsayılan parametreler). 2019–2023 test: R² 0.750, MAE 2.66 yıl, RMSE 3.82, MAPE %4.0.
* Ülke bazlı CV R²: 0.705 (Extra Trees). Dummy: -0.005.
* Rastgele bölmede ağaç modellerinde R² 0.14–0.19 daha yüksek. Ülke kimliği sızıntısı.
* Hiperparametre ayarı yine test'te düşürdü (Extra Trees 0.750 → 0.700).
* Yıllık yeniden eğitimde ortalama R² 0.848, MAE 2.0 yıl. Sabit modelde 0.747.
* Permütasyon önemi: elektrik erişimi (0.739), diğerleri 0.05–0.12.
* En büyük hatalar küçük ada devletlerinde ve kriz ülkelerinde (Central African Republic 17 yıl, Nauru, Bolivia).

## Sınırlılıklar

* **Ülke kimliği sızıntısı:** Rastgele bölme sonuçlarını şişiriyor. Ana sonuç olarak yalnızca ülke bazlı CV ve zaman bazlı test kullanılmalı.
* **Test seti birden fazla kez kullanıldı:** 2019–2023 hiperparametre karşılaştırmasında da görüldü. Son skor tamamen görülmemiş veri gibi sunulmamalı.
* **Nedensellik yok:** Tüm bulgular ilişkidir. Elektrik erişimi ya da internet kullanımının sonuçlara neden olduğu iddia edilmez.
* **Gelir grubu etiketi takvim yılına göre:** WB'nin resmî sınıflandırması mali yıla göre yapılır. Etiketler birebir aynı olmayabilir.
* **Yaşam beklentisi serisi:** WB'nin bu seri tahmin modellerinden derlenmiş olabilir. Gösterge sayfasındaki notları kontrol edin.
* **Küçük test setleri:** Yıl başına yaklaşık 200 satır. Yıl bazlı farklar sınırda olabilir.
* **Ülke adları:** Hata tablosunda "Naoero" yazımı var. Ülke adlarını rapora koymadan önce ISO3 koduyla doğrulayın.
* **Kurumlar teyit edilmedi:** KAYNAKLAR.md'de her göstergenin orijinal derleyicisi (UNESCO, ITU, ILO vb.) gösterge sayfasındaki "Source" alanından doldurulmalı.

## Lisans ve atıf

Veriler Dünya Bankası'nın açık veri koşullarına tabidir. Her gösterge için kullanım koşulunu yayımlamadan önce kontrol edin. Atıf bilgileri ve erişim tarihleri `belgeler/KAYNAKLAR.md` dosyasındadır.

## Sürüm notu

**Regresyon sonuçları 5 katlı hızlı modda (FAST\_MODE = True) üretildi.** Sınıflandırma sonuçları 10 katlı nihai modda. Regresyonun son raporda kullanılacak sayıları için `regresyon.ipynb` `FAST\_MODE = False` ile yeniden çalıştırılmalı.



Bu pakette bazı dosyalar "ara sürüm" olarak işaretlidir. Nihai sonuçlar için "Sohbet çıktısı" ve "Dosya" olarak işaretlenmiş dosyalar kullanılmalıdır. Ayrıntı için `00\_MANIFEST.md` dosyasına bakın.


## Tam rapor

Rapor: [rapor/RAPOR_TAM.md](rapor/RAPOR_TAM.md)
