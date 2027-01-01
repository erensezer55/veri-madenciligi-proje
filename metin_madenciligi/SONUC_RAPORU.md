# Sonuç Raporu: Sigorta ve Aktüerya arXiv Özetlerinde Konu Etiketleme

**Araştırma sorusu:** Sigorta ve aktüerya alanındaki makale özetleri hangi alt konulara ayrılıyor ve bu ayrım otomatik etiketlemeyle ne kadar güvenilir yapılabilir?

**Okuma uyarısı:** Etiketleri Claude (bir yapay zekâ modeli) verdi; modeli, kodu ve bu raporu da Claude hazırladı. Aşağıdaki başarım sayıları, aksi yazmadıkça, **Claude etiketleriyle uyumdur, doğruluk değildir.**

## Kısa yanıt

1. **Alt konular:** Denetimsiz konu modelleme mortalite, iflas olasılığı, optimal reasürans/temettü ve fiyatlama-sermaye kümelerini ayırıyor. Havuzda sigorta dışı görünen büyük kümeler de var (yapay zekâ/öğrenme, sağlık etkileri).
2. **Güvenilirlik:** Model, Claude etiketleriyle orta düzeyde uyuşuyor. İnsan etiketleriyle ise çok az uyuşuyor (ikili görevde kappa 0,08). Bu veriyle kurulan otomatik etiketleme **insan denetimi olmadan kullanılacak güvenilirlikte değildir.**

## 1. Tasarım

| Bölüm | Kayıt | Kullanım |
|---|---|---|
| Eğitim | 200 (125 ilgili, 75 `CIKAR`) | Çapraz doğrulama ve son modelin eğitimi |
| Ayrık test | 50 (insan etiketli; 48'i dolu) | Yalnızca son sınama |
| Keşif | 96 | Hiç kullanılmadı |
| Havuz | 3.453 | Yalnızca konu modelleme (etiketsiz) |

Eğitim, test ve keşif arasında ortak kimlik veya özet yoktur (kodda sınanıyor).

| Karar | Gerekçe |
|---|---|
| Metin = başlık + özet | Başlık kısa ve konu yüklü bir yardımcı bilgidir. |
| TF-IDF (1-2 kelime, `min_df=2`) | Az veride basit ve yorumlanabilir; terim katsayıları okunabiliyor. |
| TF-IDF her katın yalnızca eğitim kısmında öğrenildi | Test metninin sözlüğe ve IDF'e sızmasını önler. |
| Lojistik regresyon, `C=1`, `class_weight="balanced"` | Ayarlar sonuçlar görülmeden sabitlendi; 200 kayıtta ayar aramak iyimser sonuç üretirdi. Dengeli ağırlık az örnekli sınıfın yok sayılmasını önler. |
| 5 katlı çapraz doğrulama, 10 tekrar | Tek bir bölmenin şansına bağlı kalmamak için. |
| Her zaman basit bir karşılaştırma modeli | Bir sayının iyi olup olmadığı ancak buna göre anlaşılır. |

## 2. İkili görev: ilgili / `CIKAR`

### Çapraz doğrulama (200 kayıt, ortalama ve tekrarlar arası standart sapma)

| Ölçü | En sık sınıf | TF-IDF + lojistik |
|---|---|---|
| Uyum oranı | 0,625 | 0,712 (0,021) |
| Dengeli uyum | 0,500 | 0,676 (0,024) |
| F1 (ilgili) | 0,769 | 0,780 (0,015) |
| F1 (`CIKAR`) | 0,000 | 0,581 (0,035) |
| Makro F1 | 0,385 | 0,680 (0,025) |
| Kappa | 0,000 | 0,364 (0,049) |

Ortalama karışıklık: 75 `CIKAR` kaydının 40'ı yakalanıyor, 35'i "ilgili" sanılıyor; 125 ilgili kaydın yaklaşık 23'ü eleniyor. `CIKAR` ayıklamak asıl zor kısım. Yalnızca "F1 (ilgili)" verilseydi model, hiçbir şey öğrenmeyen tahminden farksız görünürdü (0,780 ile 0,769).

**"İlgili" yönünde en güçlü terimler:** claims, ruin, reinsurance, claim, premium, insurance, insurers, surplus, risk.
**`CIKAR` yönünde:** finance, patients, systems, experiments, health, clinical, treatment, credit. Listede `evy` de var: "Lévy" sözcüğü aksanlı harften bölünmüş. Bu, metin temizliğinde bilinen bir kusur.

### Ayrık 50

| Karşılaştırma | n | Uyum oranı (%95 aralık) | Dengeli | Kappa |
|---|---|---|---|---|
| Model - Claude | 50 | 0,700 (0,580-0,820) | 0,700 | 0,400 |
| Model - Claude | 48 | 0,688 (0,542-0,812) | 0,690 | 0,377 |
| **Model - insan** | 48 | 0,521 (0,375-0,667) | 0,551 | 0,077 |
| Claude - insan | 48 | 0,792 (0,667-0,896) | 0,857 | 0,575 |
| En sık sınıf - Claude | 50 | 0,500 (0,360-0,640) | 0,500 | 0,000 |
| En sık sınıf - insan | 48 | 0,729 (0,604-0,854) | 0,500 | 0,000 |

### Model insanla neden uyuşmuyor?

48 kayıtta "ilgili" sayısı: insan 35, Claude 25, model 22.

- İnsanın ilgili, modelin `CIKAR` dediği 18 kaydın **9'una Claude da `CIKAR` demiş.** Model, Claude'un daha dar "sigorta bağlamı" sınırını öğrenmiş.
- Kalan 9 kayıtta Claude ilgili demiş, model kaçırmış: bu modelin kendi hatası.
- İnsanın `CIKAR`, modelin ilgili dediği 5 kaydın tamamına Claude da `CIKAR` demiş.

**Ders:** Denetimli bir model etiketleyicisinin sınır anlayışını devralır ve üstüne kendi hatasını ekler. Darboğaz yalnızca model değil, etiket tanımının kendisidir. Uyuşmayan kayıtların listesi `ciktilar/calisma_kaydi.txt` içindedir.

## 3. Konu sınıflandırması (çok etiketli)

125 ilgili kayıt (13'ü iki etiketli). Her konu için ayrı "var/yok" modeli. Olasılığı 0,5'i geçen etiketler yazılır; hiçbiri geçmezse en olası tek etiket; `DIGER` başka kodla birleşmez.

**Makro F1** her konuya eşit ağırlık verir, **mikro F1** sık konuların ağırlığını artırır.

| Model | Makro F1 | Mikro F1 | Birebir | En az bir ortak |
|---|---|---|---|---|
| En sık etiket (`RISK`) | 0,101 | 0,411 | 0,376 | 0,432 |
| Her özete tüm etiketler | 0,294 | 0,311 | 0,000 | 1,000 |
| **TF-IDF + lojistik** | **0,508 (0,040)** | **0,613 (0,018)** | 0,552 (0,021) | 0,645 (0,018) |

| Etiket | Örnek | F1 (std) | F1 en düşük-en yüksek | Kesinlik | Duyarlılık |
|---|---|---|---|---|---|
| RISK | 54 | 0,761 (0,014) | 0,742-0,778 | 0,668 | 0,885 |
| MORTALITE | 10 | 0,671 (0,078) | 0,571-0,750 | 1,000 | 0,510 |
| DIGER | 25 | 0,595 (0,041) | 0,500-0,638 | 0,668 | 0,540 |
| PRIM | 26 | 0,419 (0,053) | 0,348-0,481 | 0,442 | 0,400 |
| REZERV | 10 | 0,343 (0,166) | 0,000-0,462 | 0,875 | 0,220 |
| HASAR | 13 | 0,259 (0,094) | 0,125-0,400 | 0,509 | 0,177 |

- `RISK` en rahat öğrenilen konu, ama model onu fazla dağıtıyor (duyarlılık kesinlikten yüksek).
- `MORTALITE` az örnekli olduğu halde iyi; sözcük dağarcığı ayırt edici. Model "mortalite" dediğinde Claude da demiş, ama yarısını kaçırıyor.
- `REZERV` ve `HASAR` sonuçları güvenilmez: çok az örnek, büyük oynaklık.

### Ayrık test

Yalnız konu modeli, Claude'un ilgili dediği 25 kayıtta: mikro F1 0,717, testte bulunan etiketlerde makro F1 0,710, birebir 18/25. Testte hiç `REZERV` yok. Bu sayıların çapraz doğrulamadan yüksek olması 25 kayıtlık örneklemde beklenebilecek bir oynamadır; asıl tahmin çapraz doğrulamadır.

Uçtan uca (önce ikili, sonra konu; `CIKAR` da bir etiket):

| Karşılaştırma | n | Birebir | Kappa | En az bir ortak |
|---|---|---|---|---|
| Model - Claude | 50 | 32 (%64) | 0,462 | 32 |
| Model - Claude | 48 | 30 (%63) | 0,453 | 30 |
| **Model - insan** | 48 | 15 (%31) | 0,150 | 19 |
| Claude - insan | 48 | 21 (%44) | 0,316 | 26 |

## 4. Konu modelleme (3.453 kayıt, NMF)

Denetimsiz yöntemdir, etiket kullanmaz ve betimleme amaçlıdır; bu yüzden havuzun tamamında (test metinleri dahil) öğrenildi. Buradan başarım iddiası çıkarılmaz.

### Konu sayısı

| k | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|
| NPMI (tutarlılık) | 0,160 | 0,237 | 0,231 | 0,241 | 0,253 | 0,248 | 0,244 | 0,248 | 0,258 |
| Kararlılık | 0,622 | 0,847 | 0,862 | 0,827 | 0,611 | 0,741 | 0,610 | 0,673 | 0,749 |

Önceden koyulan kural (en yüksek NPMI) k=12'yi seçiyor. Ancak bu, tarama aralığının üst sınırıdır ve k=5 sonrasında farklar küçüktür; "doğru konu sayısı 12" denemez. k=5-7 daha kararlıdır. Şema karşılaştırması için k=7 (altı konu + `CIKAR`) kullanıldı.

### k=7 konuları (adlar yorumdur)

| Yorumlanan ad | Kayıt | Öne çıkan terimler | 250 örneklemde baskın Claude etiketleri |
|---|---|---|---|
| Yapay zekâ ve öğrenme | 799 (%23,1) | learning, ai, machine, detection | CIKAR 26, DIGER 15 |
| Risk, piyasa, fiyatlama | 724 (%21,0) | risk, market, pricing, capital, solvency | PRIM 20, RISK 19 |
| Dağılımlar ve uç değerler | 610 (%17,7) | distribution, tail, dependence, claims | CIKAR 19, HASAR 11 |
| Sağlık ve nedensel etki | 388 (%11,2) | health, treatment, patients, causal | CIKAR 21, DIGER 7 |
| İflas olasılığı | 358 (%10,4) | ruin, probability, process | RISK 21, CIKAR 11 |
| Optimal reasürans/temettü | 320 (%9,3) | optimal, reinsurance, dividend | RISK 15 |
| Mortalite | 254 (%7,4) | mortality, forecasting, age-specific | MORTALITE 12, CIKAR 9 |

### Etiket şemasıyla karşılaştırma

| Ölçü | k=7 | k=12 |
|---|---|---|
| NMI, tek etiketli 235 kayıt (`CIKAR` dahil) | 0,270 | 0,297 |
| NMI, tek etiketli 135 ilgili kayıt | 0,421 | 0,447 |
| ARI, tek etiketli 135 ilgili kayıt | 0,233 | 0,187 |
| Saflık (karşılaştırma: en sık sınıf 0,426) | 0,532 | 0,566 |

- **Örtüşen:** `MORTALITE` kendi kümesini buluyor (k=7'de 13 kaydın 12'si).
- **Bölünen:** `RISK`, iflas olasılığı, optimal reasürans ve sermaye/piyasa olarak ayrı yazınlara dağılıyor. Şemada alt başlık açmak düşünülebilir.
- **Kaybolan:** `REZERV` k=7'de kendi kümesini oluşturmuyor; k=12'de hasar ve rezerv terimleri tek kümede birleşiyor.
- **Problem ile yöntem farkı:** Kılavuz *problem alanına* göre etiketliyor, NMF ise sözcüklere bakıyor; bu yüzden "dağılımlar" ve "öğrenme" gibi *yöntem* kümeleri oluşuyor.

## 5. Sınırlılıklar

1. **Altın standart yok.** Etiketler yapay zekâdan; insan-Claude uyumu zayıf-orta (kappa 0,32; ikili 0,58). İnsan etiketleri de tek kişiden ve çözülmemiş anlaşmazlıklar içeriyor.
2. **Çıkar ilişkisi.** Etiketleyen de, modeli kuran da, raporu yazan da Claude. Bağımsız bir denetim yapılmadı.
3. **Küçük örneklem.** 200 eğitim, 125 konu kaydı; `REZERV` ve `MORTALITE` 10'ar, `HASAR` 13 örnek. Test 50 kayıt, güven aralıkları geniş. Tablolardaki standart sapmalar yalnızca kat bölme rastgeleliğini gösterir, örneklem belirsizliğini değil.
4. **Test temsiliyeti.** Testte `CIKAR` payı %50, eğitimde %37,5; testte `REZERV` hiç yok.
5. **Tek yöntem ailesi.** Yalnızca TF-IDF + lojistik regresyon ve NMF denendi; önceden eğitilmiş dil modeli temsilleri, LDA ve eşik ayarı denenmedi.
6. **Basit metin temizliği.** LaTeX artıkları ve aksanlı sözcükler ("Lévy") düzgün işlenmiyor; İngilizce dışı özetler ayrılmadı.
7. **Konu modelleme yoruma dayalı.** Küme adları elle verildi; sonuç k'ya ve ön işlemeye bağlı.
8. **Veri kapsamı.** Yalnızca arXiv; anahtar kelime filtresinin kaçırdığı kayıtlar ölçülmedi.

## 6. Sonraki adımlar (öneri)

1. Kılavuzda "sigorta bağlamı" sınırını netleştirmek (özellikle sağlık sigortası, genel istatistik yöntemi, uzun ömürlülük). En büyük kazanç muhtemelen buradadır.
2. İkinci bir insan etiketleyiciyle 50-100 özet etiketleyip anlaşmazlıkları çözmek.
3. `REZERV`, `HASAR`, `MORTALITE` için daha fazla örnek etiketlemek.

Bu 50 kayıtlık test artık görüldü. Kılavuz veya model bunlara bakılarak değiştirilirse yeni bir ayrık test gerekir.

## 7. Yeniden çalıştırma

```powershell
python kod/calistir.py
```

Sürümler: Python 3.14.2, scikit-learn 1.9.1, pandas 3.1.0, numpy 2.4.1, scipy 1.17.0. Tohum 42. `veri/` yalnızca okunur; betik, dosyaların değişmediğini sınar.

| Dosya | İçerik |
|---|---|
| `ortak.py` | Ortak ayarlar, veri bölme |
| `01_ayirma.py` | Bölme, sızıntı sınaması, insan-Claude uyumu |
| `02_ikili.py` | İkili model |
| `03_konu.py` | Konu modeli ve uçtan uca sınama |
| `04_konu_modelleme.py` | NMF |
| `05_hata_inceleme.py` | İnsan-model uyumsuzluğu sayımı |
| `ciktilar/` | Tablolar (CSV) ve `calisma_kaydi.txt` |
