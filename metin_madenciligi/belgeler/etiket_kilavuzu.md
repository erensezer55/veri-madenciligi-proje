# Etiket Kılavuzu: Sigorta ve Aktüerya Özetleri

Tarih: 2026-12-30. Durum: taslak. Ayrıntılı ölçütler yeniden yazıldı; önceki sohbetteki metinle birebir aynı olmayabilir. "Diğer" kuralı ve mortalite sınırı onaylandı.

Aşağıdaki örnekler uydurmadır, veri setinden alınmamıştır.

## Karar sırası

Her özet için başlık ve özeti oku, sonra sırayla karar ver.

1. **Sigorta veya aktüerya bağlamı var mı?** Yoksa `CIKAR` yaz. Özet veri kümesinden çıkarılır.
2. **Hangi problem çözülüyor?** Yönteme değil problem alanına bak. "Sinir ağıyla hasar sıklığı tahmini" hasar riskidir.
3. **Kaç konu giriyor?** Bir veya iki ise yaz. İkiden fazlaysa `DIGER` yaz ve gerekçeyi not et.
4. **Hiçbirine net girmiyorsa** `DIGER` yaz ve gerekçeyi not et.

Bir konu, özetin amacında veya sonucunda yer alıyorsa sayılır. Yalnızca adı geçiyorsa sayılmaz. Sigorta yalnızca örnek veya uygulama verisi olarak anılıyorsa `CIKAR`.

Sigorta iktisadı çalışmaları (sigorta talebi, işsizlik ve sağlık sigortasının etkileri) `DIGER` sayılır. (Keşif etiketlemesinde eklenen kural.)

## Yazım biçimi

| Kod | Konu |
|---|---|
| `PRIM` | Prim ve fiyatlandırma |
| `HASAR` | Hasar ve ölüm riski |
| `REZERV` | Rezerv ve yükümlülük |
| `MORTALITE` | Yaşam tabloları ve mortalite |
| `RISK` | Risk yönetimi ve sermaye |
| `DIGER` | Diğer / belirsiz |
| `CIKAR` | Sigorta/aktüerya bağlamı yok |

- `etiket` sütunu: tek konu `PRIM`, iki konu `PRIM;RISK`. İki konuda sıra önem taşımaz.
- `DIGER` ve `CIKAR` başka kodla birleştirilmez.
- Gerekçeler ayrı bir `etiket_notu` sütununa yazılır.

## Konu ölçütleri

### PRIM: Prim ve fiyatlandırma
- **Dahil:** prim hesaplama ilkeleri, tarife sınıflandırması, sigorta ürünü veya annüite fiyatlaması, bonus-malus sistemleri.
- **Dışlama:** sigortayla ilgisi olmayan varlık veya türev fiyatlaması; finanstaki "risk premium".
- **Örnek:** "Kasko tarifesi için genelleştirilmiş doğrusal modellerle prim belirliyoruz."
- **Karşı örnek:** "Hisse getirilerinde risk priminin zamanla değişimini inceliyoruz." → `CIKAR`

### HASAR: Hasar ve ölüm riski
- **Dahil:** hasar sıklığı ve şiddeti, toplam hasar dağılımı, sigorta portföyünde hasar riski olarak ölüm.
- **Dışlama:** genel nüfusun ölüm oranı tahmini (`MORTALITE`); sigorta bağlamı olmayan uç değer çalışmaları.
- **Örnek:** "Hayat sigortası portföyünde poliçe sahiplerinin ölümlerinden doğan toplam hasarı modelliyoruz."
- **Karşı örnek:** "Ülke nüfusu için ölüm oranlarını Lee-Carter modeliyle öngörüyoruz." → `MORTALITE`

### REZERV: Rezerv ve yükümlülük
- **Dahil:** muallak hasar karşılığı, IBNR, zincir merdiven yöntemi, sigorta ve emeklilik yükümlülüklerinin değerlemesi.
- **Dışlama:** sermaye yeterliliği amaçlı gereksinim hesabı (`RISK`); su veya petrol rezervi gibi başka anlamlar (`CIKAR`).
- **Örnek:** "Gelişim üçgenlerinden muallak hasar karşılığını tahmin ediyoruz."
- **Karşı örnek:** "Solvency II kapsamında gereken sermayeyi hesaplıyoruz." → `RISK`

### MORTALITE: Yaşam tabloları ve mortalite
- **Dahil:** ölüm oranı veya yaşam tablosunun kendisini tahmin etme, yaşam beklentisi, uzun ömürlülük eğilimleri. Nüfusun yaşa göre ölüm oranlarını modelleyen veya öngören çalışmalar (ör. Lee-Carter, yaşam tablosu) sigorta bağlamı yazmasa da dahildir. Bu, "karar sırası" 1. adımın istisnasıdır.
- **Dışlama:** klinik sağkalım analizi, hasta ölüm riski tahmini, hastalık veya salgın ölümleri (aktüeryal bağlam yoksa `CIKAR`).
- **Örnek:** "Emeklilik planlarında kullanılmak üzere yaşam tablosu oluşturuyoruz."
- **Karşı örnek:** "Bir ilacın hasta sağkalımına etkisini inceliyoruz." → `CIKAR`

### RISK: Risk yönetimi ve sermaye
- **Dahil:** sigortacı veya reasürör için risk ölçüleri, sermaye yeterliliği, stres testi, iflas olasılığı, reasürans ile risk aktarımı.
- **Dışlama:** yalnızca banka veya yatırım portföyü riski (`CIKAR`).
- **Örnek:** "Sigortacının iflas olasılığını en aza indiren reasürans düzeyini buluyoruz."
- **Karşı örnek:** "Banka kredi portföyü için Value-at-Risk tahmini yapıyoruz." → `CIKAR`

### DIGER: Diğer / belirsiz
- **Dahil:** sigorta bağlamı olan ama beş konuya net girmeyen (ör. sigorta talebi, sahtecilik tespiti, poliçe iptali) veya ikiden fazla konuya giren özetler.
- **Dışlama:** sigorta bağlamı olmayan özetler (`CIKAR`).

## Sınır durumları

| Durum | Karar |
|---|---|
| Ölüm oranının veya yaşam tablosunun kendisi tahmin ediliyor | `MORTALITE` |
| Ölüm, sigorta portföyünün hasar riski olarak ele alınıyor | `HASAR` |
| Uzun ömürlülük modeli kurulup annüite fiyatlanıyor | `PRIM;MORTALITE` |
| Reasürans primi belirleniyor, amaç fiyat | `PRIM` |
| Reasürans düzeyi seçiliyor, amaç riski azaltmak | `RISK` |

## Tutarlılık kontrolü (öneri)

Etiketlemeden en az bir hafta sonra rastgele 50 özeti, ilk etiketlere bakmadan yeniden etiketle. Konu bazında Cohen kappa hesapla. Düşük çıkan konunun ölçütünü netleştir ve o konudaki etiketleri gözden geçir. İkinci bir etiketleyici bulunursa karşılaştırma daha güçlü olur.

Etiketlerken model çıktısı veya otomatik etiket önerisi kullanma; doğrulama örneklemi bağımsız kalmalı.
