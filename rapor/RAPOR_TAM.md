# Ülke-Yıl Panelinde Gelir Grubu Sınıflandırması ve Doğumda Yaşam Beklentisi Regresyonu

**Ders:** Veri Madenciliği
**Öğrenci:** Ahmet Eren Sezer
**Bölüm:** Selçuk Üniversitesi, Aktüerya Bilimi 4. Sınıf
**Veri kapsamı:** 217 ekonomi, 2000–2023, ülke-yıl paneli (5.208 gözlem)

---

## 01 Özet

Bu çalışmada 217 ekonominin 2000–2023 yıllarını kapsayan bir ülke-yıl panelinde iki öğrenme görevi ele alındı. Birincisi sınıflandırma görevidir: bir ülkenin Dünya Bankası gelir grubu (düşük, alt-orta, üst-orta, yüksek) tahmin edilmiştir. İkincisi regresyon görevidir: doğumda yaşam beklentisi yıl cinsinden tahmin edilmiştir.

Girdiler bir yıl önceki (t-1) değerlerden oluşmaktadır: sağlık harcaması, internet kullanımı, kentleşme, elektrik erişimi ve işsizlik. Kişi başı GSMH ve GNI, gelir grubu tanımıyla doğrudan ilişkili olduğu için sızıntı yarattığından girdi olarak kullanılmamıştır. Yetişkin okuryazarlığı oranı, yaklaşık %16,5 eksik veri nedeniyle çıkarılmıştır.

Modellerin değerlendirmesinde rastgele bölme yerine iki ayrı doğrulama kullanılmıştır: ülke bazlı çapraz doğrulama (eğitimde görülmemiş ülkeler) ve zaman bazlı test (2019–2023). Bu ayrım önemlidir, çünkü rastgele bölmede sınıflandırma dengeli doğruluğu 0,893 çıkmakta, zamana göre test edildiğinde 0,653'e düşmektedir.

Sınıflandırmada ve regresyonda en iyi performansı Extra Trees göstermiştir. Sınıflandırmada zaman bazlı test dengeli doğruluğu 0,653, makro F1 0,676, MCC 0,582; regresyonda test R² 0,750, MAE 2,66 yıl, MAPE %4,0 olmuştur. Yıllık yeniden eğitim, modeli sabit tutmaya göre her iki görevde de belirgin biçimde daha iyi sonuç vermiştir.

---

## 02 Problem ve Veri

### 2.1 Problem tanımı

Gelir grubu ve yaşam beklentisi, bir ülkenin sosyoekonomik durumunun iki yaygın göstergesidir. Ancak bu değişkenler birbiriyle ilişkilidir ve farklı yapısal özelliklerle hareket eder. Bu çalışmanın amacı, bir yıl önceki sosyal ve ekonomik göstergelerden bu iki değişkeni tahmin etmenin ne ölçüde mümkün olduğunu araştırmaktır.

Tahminin nedensellik iddiası taşımadığı vurgulanmalıdır. Model, göstergeler ile sonuçlar arasındaki istatistiksel ilişkiyi ölçer.

### 2.2 Panelin yapısı

Veri seti, her satırın bir ülke ve bir yılı temsil ettiği bir ülke-yıl panelidir (`panel_tum.csv`, 5.208 satır, 217 ülke × 24 yıl). Gelir grubu eşikleri Dünya Bankası OGHIST dosyasından türetilmiş ve yıl bazında `wb_gelir_esikleri.csv` olarak ayrıca saklanmıştır.

### 2.3 Değişkenler

| Rol | Değişken | Açıklama |
|---|---|---|
| Hedef (sınıflandırma) | Gelir grubu | Dünya Bankası yıllık sınıflandırması: düşük, alt-orta, üst-orta, yüksek |
| Hedef (regresyon) | Doğumda yaşam beklentisi | Yıl cinsinden (UN WPP) |
| Girdi (t-1) | Sağlık harcaması | GSYH'nin yüzdesi olarak |
| Girdi (t-1) | İnternet kullanımı | Nüfusun yüzdesi |
| Girdi (t-1) | Kentleşme | Kentsel nüfus oranı |
| Girdi (t-1) | Elektrik erişimi | Nüfusun yüzdesi |
| Girdi (t-1) | İşsizlik | Toplam işgücünün yüzdesi |

Girdilerin t-1 yılından alınması, tahmin edilen yılın verisinin modele sızmasını önlemek içindir.

### 2.4 Çıkarılan değişkenler

- **Kişi başı GSMH ve GNI:** Gelir grubu, GNI'ye göre tanımlandığı için bu değişkenler hedefi neredeyse doğrudan kodlar. Girdi olarak kullanılmaları sınıflandırmayı anlamsız kılardı.
- **Yetişkin okuryazarlığı:** Eksik veri oranı yaklaşık %16,5'tir. Çıkarılmasının analiz üzerindeki etkisi sınırlıdır.

### 2.5 Kaynaklar ve lisanslar

| Veri | Kaynak | Lisans |
|---|---|---|
| Yaşam beklentisi | UN World Population Prospects | CC BY-4.0 |
| GNI | Ülke resmi istatistikleri, OECD, Dünya Bankası | CC BY-4.0 |
| Diğer 6 gösterge | Dünya Bankası göstergeleri | CC BY-4.0 (sayfadan aktarıldı) |
| Gelir grubu eşikleri | Dünya Bankası OGHIST | Lisans dosyada ve katalogda bulunamadı |

OGHIST lisansı teyit edilene kadar veri seti Kaggle'da Private tutulmaktadır. Bu durum raporda açıkça belirtilmiştir. Kaynak ayrıntıları `KAYNAKLAR.md` dosyasındadır.

---

## 03 Yöntem

### 3.1 Veri hazırlama

Panel `veri_toplama_v2.py` ile üretilmiştir. Betik, Dünya Bankası API'sinden veya elle indirilen CSV dosyalarından veriyi alıp ülke-yıl formatına dönüştürür. Gelir grubu eşikleri ayrıca `esik_olustur.py` ile OGHIST dosyasından üretilmiştir.

### 3.2 Doğrulama stratejisi

Rastgele bölme, zamansal bağımlılığı ve ülke etkisini gözden kaçırdığı için kullanılmamıştır. Bunun yerine üç ayrı değerlendirme yapılmıştır:

1. **Ülke bazlı çapraz doğrulama:** Eğitimde görülmeyen ülkeler üzerinde performans ölçülür. Modelin yeni ülkelere genelleşme kapasitesini gösterir.
2. **Zaman bazlı test (2019–2023):** Modeller 2018 ve öncesi verilerle eğitilir, son beş yılda test edilir.
3. **Yıllık yeniden eğitim:** Her test yılında, o yıla kadar olan verilerle model yeniden eğitilir. Sabit modelle karşılaştırılır.

### 3.3 Modeller ve ayarlama

Dört ağaç tabanlı yöntem karşılaştırılmıştır: Extra Trees, CatBoost ve Random Forest. Ayrıca hiperparametre ayarlaması denenmiştir. Ayarlama kararı, performansı yalnızca doğrulama aşamasında değil test aşamasında da izleyerek verilmiştir. Sonuçta varsayılan parametreler tutulmuştur, çünkü ayarlamanın test performansını düşürdüğü gözlemlenmiştir.

### 3.4 Değerlendirme ölçütleri

- **Sınıflandırma:** Dengeli doğruluk, makro F1, Matthews korelasyon katsayısı (MCC), konfüzyon matrisi. Dengeli doğruluk, sınıflar dengesiz olduğunda doğruluktan daha güvenilirdir.
- **Regresyon:** R², ortalama mutlak hata (MAE, yıl cinsinden), ortalama mutlak yüzde hata (MAPE).

### 3.5 Yorumlanabilirlik

Permütasyon önemi ile hangi girdilerin tahmine en çok katkı yaptığı ölçülmüştür. Hata analizi, modelin en çok yanıldığı ülke ve yılları ortaya koymak için yapılmıştır.

---

## 04 Sınıflandırma: Gelir Grubu

### 4.1 Model karşılaştırması

En iyi üç model (Extra Trees, CatBoost, Random Forest) ülke bazlı çapraz doğrulamada birbirine çok yakın sonuç vermiştir. Bu nedenle farklar istatistiksel olarak anlamlı kabul edilmemiş ve daha basit, sağlam bir model olan Extra Trees seçilmiştir.

### 4.2 Sonuçlar

| Değerlendirme | Dengeli doğruluk | Makro F1 | MCC |
|---|---|---|---|
| Ülke bazlı CV (10 kat) | 0,704 | — | — |
| Zaman bazlı test (2019–2023) | 0,653 | 0,676 | 0,582 |
| Rastgele bölme (karşılaştırma) | 0,893 | — | — |

Rastgele bölmedeki 0,893 değeri, zamansal sızıntı ve ülke tekrarından kaynaklanan şişirilmiş bir sonuçtur. Gerçek performansı zaman bazlı test verir. Referans olarak, rastgele tahmin dengeli doğrulukta 0,25 verir (dört sınıf). Model bu referansın belirgin üzerindedir.

### 4.3 Yıllık yeniden eğitim

Modelin her yıl yeniden eğitilmesi, sabit modelden daha iyi sonuç vermiştir. 2019–2023 ortalama dengeli doğruluğu yeniden eğitimde 0,813, sabit modelde 0,651'dir. Bu fark, ekonomik koşullardaki değişimin model güncellemesiyle yakalanabildiğini gösterir.

### 4.4 Yorum

Model, gelir grubunu makul ölçüde tahmin edebilmektedir. Hata genellikle komşu gelir grupları arasında olmaktadır. Bu beklenen bir durumdur, çünkü gelir grupları eşik değerlerine dayalı sürekli bir ölçümün kesikli hâlidir.

---

## 05 Regresyon: Doğumda Yaşam Beklentisi

### 5.1 Model karşılaştırması

Regresyonda da Extra Trees en iyi performansı göstermiştir. Ülke bazlı çapraz doğrulama R² değeri 0,719'dur.

### 5.2 Sonuçlar

| Değerlendirme | R² | MAE (yıl) | MAPE |
|---|---|---|---|
| Ülke bazlı CV | 0,719 | — | — |
| Zaman bazlı test (2019–2023) | 0,750 | 2,66 | %4,0 |
| Rastgele bölme (karşılaştırma) | 0,901 | — | — |

### 5.3 Yıllık yeniden eğitim

Yeniden eğitimde ortalama R² 0,848 ve MAE 2,0 yıldır. Sabit modelde ortalama R² 0,747'dir. Yıllık güncellemenin etkisi regresyonda da belirgindir.

### 5.4 Hata analizi

En büyük hata Central African Republic'te görülmüştür (yaklaşık 17 yıl). Bu ülkenin kaynak verisinde şüpheli tek yıllık düşüşler bulunmaktadır. Bu düşüşler gerçek bir sağlık krizini mi yansıtıyor yoksa kaynak veya birleştirme hatası mı, kesin olarak belirlenememiştir. Bu nedenle bulgu, veri kalitesi uyarısı olarak raporlanmıştır.

### 5.5 Duyarlılık analizi

Kırılgan olduğu belirlenen altı ülke çıkarıldığında test R² 0,750'den 0,768'e yükselmektedir. Ancak bu ülkelerin seçimi sonuçlara bakılarak yapılmıştır. Dolayısıyla bu bir seçim yanlılığı riskidir ve sonuç ihtiyatla yorumlanmalıdır.

---

## 06 Tartışma ve Sınırlılıklar

Bu bölüm çalışmanın zayıf noktalarını açıkça belirtir.

1. **Test dönemi iki kez kullanılmıştır.** 2019–2023 dönemi hem hiperparametre ayarlamasında hem model seçiminde kullanılmıştır. Bu, test performansını hafifçe iyimser gösterebilir. Bağımsız bir son test dönemi ayrılmamıştır.

2. **Regresyonda log dönüşümü denenmemiştir.** Hedef değişkenin dağılımına bağlı olarak dönüşüm performansı artırabilirdi.

3. **Çoklu karşılaştırma düzeltmesi yapılmamıştır.** Model karşılaştırmalarında Holm düzeltmesi uygulanmamıştır. Üst üç modelin farkının gerçek olmayabileceği bu nedenle tam olarak dışlanamaz.

4. **Veri kalitesi.** Central African Republic'teki anomali ve yaklaşık %16,5 eksik olan okuryazarlık verisi, sonuçları etkileyebilir. Bazı göstergelerin ülkeler arası tanımsal farkları da olabilir.

5. **Lisans.** OGHIST lisansı teyit edilmediği için veri seti Private tutulmaktadır.

6. **Nedensellik.** Çalışma ilişkisel bir analizdir. Girdilerin sonuçlara neden olduğu iddia edilmez.

7. **Ülke sayısı ve kapsam.** 217 ekonomi kapsanmıştır, ancak bazı ülkelerde bazı yıllar için veri eksiktir.

---

## 07 Kaynakça

- United Nations, Department of Economic and Social Affairs, Population Division. *World Population Prospects*. CC BY-4.0.
- World Bank. *World Development Indicators*. CC BY-4.0.
- World Bank. *Country and Lending Groups (OGHIST)*. Lisans teyit edilecek.
- OECD. Ülke istatistikleri (GNI). CC BY-4.0.

Ayrıntılı kaynak listesi `KAYNAKLAR.md` dosyasındadır.

---

## 08 Ek Tablolar

*Bu bölümde model ayrıntıları, hiperparametre denemeleri ve yıl bazında sonuçlar yer alır. Notebook çıktılarıyla birebir eşleşmesi için bu tabloları son kez kontrol et.*

**Ek A:** Sınıflandırma modelleri, ülke bazlı CV dengeli doğruluk (ET, CatBoost, RF).
**Ek B:** Regresyon modelleri, ülke bazlı CV R².
**Ek C:** Yıl bazında yeniden eğitim ve sabit model karşılaştırması (2019–2023).
**Ek D:** Permütasyon önemi sıralaması.

---

*Bu rapor, proje özetindeki sonuçlara dayanarak yeniden oluşturulmuştur. Yayın öncesi notebook çıktılarıyla karşılaştırılmalıdır.*
