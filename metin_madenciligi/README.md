# Sigorta ve Aktüerya arXiv Özetlerinde Konu Etiketleme

Selçuk Üniversitesi Aktüerya Bilimleri, Veri Madenciliği dersi projesi.

**Soru:** Bu alandaki makale özetleri hangi alt konulara ayrılıyor ve bu ayrım otomatik etiketlemeyle ne kadar güvenilir yapılabilir?

> Etiketleri Claude (yapay zekâ) verdi; model kodu ve rapor da Claude ile hazırlandı. Aşağıdaki sayılar, aksi yazmadıkça, Claude etiketleriyle uyumdur, doğruluk değildir.

## Veri

arXiv metadata'sından ifade filtresiyle 3.453 kayıt; 250 özetlik etiketli örneklem, bunların 50'si bir insan tarafından da etiketlendi. arXiv bu çalışmayı onaylamış veya desteklemiş değildir.

## Ana bulgular

| Ölçü | Model | Basit karşılaştırma |
|---|---|---|
| İlgili / ilgisiz, uyum oranı (200 kayıt, çapraz doğrulama) | 0,71 | 0,63 (en sık sınıf) |
| Konu sınıflandırması, makro F1 (125 kayıt) | 0,51 | 0,29 (her özete tüm etiketler) |
| İlgili / ilgisiz, **insanla** kappa (48 kayıt) | 0,08 | 0,58 (Claude ile insan arası) |

Model, insan denetimi olmadan otomatik etiketleme için yeterli değildir. Ayrıntı ve sınırlılıklar: [SONUC_RAPORU.md](SONUC_RAPORU.md), [belgeler/DATA_CARD.md](belgeler/DATA_CARD.md).

## Klasörler

| Klasör | İçerik |
|---|---|
| `kod/` | Veri hazırlama ve model betikleri, çıktılı notebook'lar |
| `veri/` | Havuz ve etiketli örneklemler (CSV) |
| `belgeler/` | Veri kartı, etiket kılavuzu, sütun sözlüğü, kalite ve kaynak bilgisi |
| `sonuclar/` | Sonuç tabloları ve çalışma kaydı |

## Çalıştırma

```bash
pip install pandas numpy scipy scikit-learn
python kod/calistir.py
```
