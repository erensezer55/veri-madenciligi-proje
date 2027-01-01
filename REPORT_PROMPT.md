# Rapor yazım yönergesi

> Aşağıdaki regresyon sayıları eski 5 katlı çalıştırmaya aittir. Güncel değerler `sonuclar/regresyon/regresyon_ciktisi.txt` dosyasındadır.

Bu dosya, proje raporunu yazmak için kullanılacak yönergedir. Raporu bir yazar (sen ya da bir dil modeli) bu yönergeye göre yazar. Tüm sayılar bu paketteki `sonuclar/` klasöründeki dosyalardan alınmalıdır.

## Kurallar

1. **Sayı uydurma yok.** Her sayı, pakette bulunan bir CSV ya da JSON dosyasından gelmeli. Dosya adını parantez içinde belirt, örneğin `(sonuclar/regresyon/final_metrik.json)`.
2. **Hangi sayının nereden geldiğini ayır.** Nihai model sonuçları, ülke bazlı CV, rastgele bölme ve zaman bazlı doğrulama farklı şeylerdir. Karıştırma.
3. **Ara sürüm dosyalarını nihai sonuç olarak kullanma.** `summary_ara_catboost.json` ve `final_metrik_catboost_ara.json` yalnızca karşılaştırma için.
4. **Nedensellik dili kullanma.** "Etkiler", "neden olur", "yol açar" yerine "ile ilişkilidir", "birlikte görülür" kullan.
5. **Sızıntıyı açıkla.** Rastgele bölme ile ülke bazlı CV farkını mutlaka göster ve nedenini anlat.
6. **Eşdeğer modelleri "en iyi" diye sunma.** Üst grubu ve istatistiksel eşdeğerliği belirt.
7. **Test setinin çoklu kullanımını belirt.** 2019–2023 hem hiperparametre karşılaştırmasında hem de son değerlendirmede kullanıldı.

## Rapor yapısı

1. **Özet (en fazla 150 kelime):** Problem, veri, ana sonuç (iki görev için birer cümle), ana sınırlılık.
2. **Problem ve motivasyon:** Neden gelir grubu ve yaşam beklentisi? Hangi soruya cevap arıyoruz?
3. **Veri:** Kaynaklar (KAYNAKLAR.md), kapsam (217 ekonomi, 2000–2023, 5.208 satır), değişkenler, eksik veri, etiket tanımı, sızıntı önlemleri (VERI_KARTI'ndan).
4. **Yöntem:**
   - Ülke bazlı CV (GroupKFold, StratifiedGroupKFold).
   - Zaman bazlı doğrulama (dört pencere).
   - Tek adımlı yeniden eğitim.
   - Friedman ve Holm düzeltmeli karşılaştırma.
   - Permütasyon önemi.
5. **Sonuçlar:**
   - 5.1 Sınıflandırma: nihai model, sızıntı etkisi, zaman bazlı düşüş, kayma tanısı, tek adımlı karşılaştırma.
   - 5.2 Regresyon: nihai model, sızıntı etkisi, yıllık yeniden eğitim, hata analizi.
   - Her alt bölüm için bir tablo, en fazla üç tablo.
6. **Tartışma:** Sızıntının önemi, zamanla eskime, pandemi dönemi (ayrıştırılamaz olduğunu belirterek), ilişki ve nedensellik farkı.
7. **Sınırlılıklar:** Test setinin çoklu kullanımı, etiket takvim yılına göre, yaşam beklentisi serisinin kaynağı, küçük yıllık test setleri, ülke adı doğrulaması.
8. **Kaynakça:** KAYNAKLAR.md'den. WB göstergeleri, OGHIST tablosu, ilgili kurumlar.
9. **Ek:** Hiperparametre tablosu, permütasyon önemi tabloları, ülke bazlı hata listesi.

## Ton ve biçim

- Türkçe, akademik ama sade.
- Her tablo ve grafiğin altında bir cümle yorum.
- Madde işaretlerini azalt, paragraf olarak yaz.
- Ölçüt adlarını ilk kullanımda açıkla: R², MAE, dengeli doğruluk, MCC, kappa.

## Raporda kullanılacak ana sayılar

**Sınıflandırma:**
- Nihai model (Extra Trees), 2019–2023 test: dengeli doğruluk 0.653, F1 makro 0.676, MCC 0.582, kappa 0.569. (`final_metrik.json`)
- Ülke bazlı CV, 10 kat: Extra Trees 0.704. (`cv_sonuclari_10kat.csv`)
- Zaman bazlı ortalama: Extra Trees 0.775. (`zaman_bazli_dogrulama.csv`)
- Tek adımlı 2019–2021 dengeli doğruluk ortalaması 0.810. (`tek_adim_vs_cok_adim.csv`)

**Regresyon:**
- Nihai model (Extra Trees), 2019–2023 test: R² 0.750, MAE 2.66 yıl, MAPE %4.0. (`final_metrik.json`)
- Ülke bazlı CV R²: 0.705. Rastgele bölme: 0.899. (`ulke_vs_rastgele_reg.csv`)
- Yıllık yeniden eğitim ortalaması R² 0.848, MAE 2.0 yıl. Sabit model R² 0.747. (`tek_adim_reg.csv`)

## Raporda belirtilmesi gereken açık sorular

- 2020–2021 düşüşünün pandemiden mi, yoksa eğitim döneminden uzaklaşmadan mı kaynaklandığı ayrıştırılamadı.
- Central African Republic'in çok büyük hatasının veri kaynaklı olup olmadığı kontrol edilmedi.
- Kurum adları (UNESCO, ITU, ILO vb.) KAYNAKLAR.md'de teyit edilmedi.
