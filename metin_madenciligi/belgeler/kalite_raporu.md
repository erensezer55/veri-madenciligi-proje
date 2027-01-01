# Kalite Raporu

## Tarama (Kaggle çıktısından)

| Kontrol | Sonuç |
|---|---|
| Taranan satır | 3.318.391 |
| JSON hatası | 0 |
| Eksik alan | 0 |
| Boş özet | 0 |
| Filtreden geçen | 3.454 |
| Temiz kayıt | 3.453 |
| Aynı kimlik kopyası | 0 |
| Aynı özet kopyası | 1 (çıkarıldı) |
| Geçersiz tarih (tüm havuz) | 0 |
| Notebook kontrol hücresi | Geçti (aşağıdaki nota bakın) |
| Keşif ve örneklem ortak kimlik | 0 |

## Tüm havuzda lisans dağılımı (3.453)

| Lisans | Kayıt |
|---|---|
| arXiv nonexclusive-distrib 1.0 | 2.097 |
| CC BY 4.0 | 829 |
| CC BY-NC-ND 4.0 | 183 |
| CC BY-NC-SA 4.0 | 150 |
| Belirtilmemiş | 81 |
| CC BY-SA 4.0 | 64 |
| CC0 1.0 | 37 |
| CC BY 3.0 | 7 |
| CC BY-NC-SA 3.0 | 5 |

## Örnek dosyaları (yerelde kontrol edildi)

| Kontrol | Keşif | Örneklem |
|---|---|---|
| Satır | 96 | 250 |
| Benzersiz kimlik | 96 | 250 |
| Benzersiz özet değeri | 96 | 250 |
| Boş özet | 0 | 0 |
| Geçersiz tarih biçimi | 0 | 0 |
| En eski güncelleme | 2008-12-18 | 2007-05-23 |
| En yeni güncelleme | 2026-12-08 | 2026-12-22 |
| Özet uzunluğu, karakter (en az / medyan / en çok) | 337 / 1066 / 1910 | 173 / 1081 / 1915 |

## Havuz dosyası (yerelde kontrol edildi)

| Kontrol | Sonuç |
|---|---|
| Satır / benzersiz kimlik / benzersiz özet değeri | 3.453 / 3.453 / 3.453 |
| Boş özet | 0 |
| Geçersiz tarih biçimi | 0 |
| Güncelleme tarihi aralığı | 2007-05-23 – 2026-12-25 |
| Özet uzunluğu, karakter (en az / medyan / en çok) | 96 / 1122 / 2854 |
| Etiketli 346 kaydın havuzda kimlik ve özet değeri eşleşmesi | Tamamı eşleşiyor |

## Yapılmayan veya görülmeyen kontroller

- Notebook'un kontrol hücresi ilk örneklem ayrımını (100/250) sınar; sonradan üzerine yazılan son dosyalar ayrıca ortak kimlik sayımıyla (0) ve yerel kontrollerle denetlendi.
- Filtrenin duyarlılığı (kaçırılan ilgili kayıtlar) ölçülmedi.
- Etiketler insan tarafından düzeltilmedi. 48 özetlik karşılaştırmada birebir uyum %44 (kappa 0,32); ayrıntı `DATA_CARD.md` içinde.
