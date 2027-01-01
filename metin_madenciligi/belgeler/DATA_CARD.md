# Veri Kartı: arXiv Sigorta ve Aktüerya Özetleri

## Amaç

Araştırma sorusu: Sigorta ve aktüerya alanındaki makale özetleri hangi alt konulara ayrılıyor ve bu ayrım otomatik etiketlemeyle ne kadar güvenilir yapılabilir?

Analiz birimi bir makalenin özetidir; başlık yardımcı bilgidir. Bu veri seti veri hazırlama aşamasının çıktısıdır; temel modeller ayrı bir notebook'tadır.

## Temel model sonuçları

TF-IDF + lojistik regresyon. İnsan etiketli 50 özet eğitimden ayrıldı, keşif örneklemi kullanılmadı. Sayılar, aksi yazmadıkça, **Claude etiketleriyle uyumdur, doğruluk değildir.**

| Ölçü | Model | Basit karşılaştırma |
|---|---|---|
| İlgili / `CIKAR`, uyum oranı (200 kayıt, 5 katlı x 10 çapraz doğrulama) | 0,71 | 0,63 (en sık sınıf) |
| Konu sınıflandırması, makro F1 (125 ilgili kayıt) | 0,51 | 0,29 (her özete tüm etiketler) |
| Konu sınıflandırması, mikro F1 | 0,61 | 0,41 (en sık etiket) |
| İlgili / `CIKAR`, ayrık 48 özette **insanla** kappa | 0,08 | 0,58 (Claude ile insan arası) |

Model insan denetimi olmadan otomatik etiketleme için yeterli değildir. `HASAR` ve `REZERV` sonuçları çok az örnek nedeniyle güvenilmez.

## İçerik

| Dosya | Satır | Açıklama |
|---|---|---|
| `arxiv_sigorta_temiz.csv` | 3.453 | Filtreden geçen tüm kayıtlar, etiketsiz. |
| `kesif_claude_etiketli.csv` | 96 | Kılavuz ve filtre ayarında kullanılan özetler |
| `claude_etiketli_orneklem.csv` | 250 | Keşiften ayrı örneklem |

## Özgün katkı

- arXiv üzerinde sigorta/aktüerya odaklı ifade filtresi
- Türkçe tanımlı etiket şeması ve karar kuralları
- Model tarafından etiketlenmiş, sınır durumları işaretlenmiş örneklem

## Etiketleme: önemli sınırlılık

**Etiketlerin tamamı Claude (bir yapay zekâ modeli) tarafından verildi. Etiketler insan tarafından düzeltilmedi; yalnızca 50 özetlik bir karşılaştırma yapıldı.** Bu nedenle örneklem doğruluk ölçütü (altın standart) değildir. Bir modeli bu etiketlerle karşılaştırmak, doğruluğu değil Claude ile uyumu ölçer. Karşılaştırma aşağıdadır.

## İnsan karşılaştırması (50 özet)

250'lik örneklemden rastgele (tohum 2027) 50 özet seçildi. Proje sahibi bunları Claude etiketlerini görmeden etiketledi; 48'i dolu, 2'si boş.

| Ölçü (48 özet) | Uyum | Cohen kappa |
|---|---|---|
| Etiket kümesi birebir aynı | 21/48 (%44) | 0,32 |
| İlgili / `CIKAR` ayrımı | %79 | 0,58 |
| En az bir ortak etiket | 26/48 (%54) | hesaplanmadı |

- İnsanın `CIKAR` dediği 13 özetin tamamına Claude da `CIKAR` dedi. Claude ayrıca insanın ilgili saydığı 10 özeti `CIKAR` yaptı.
- İnsan iki etiketi 14 özette, Claude 2 özette kullandı.
- Anlaşmazlıklar çözülmedi, etiketler değiştirilmedi. İki taraf da altın standart değildir.

Ham etiketler: `insan_etiketleri_50.csv`.

## Etiket dağılımı

İki etiketli özetler her iki konuda sayılmıştır.

| Etiket | Keşif (96) | Örneklem (250) |
|---|---|---|
| CIKAR (sigorta bağlamı yok) | 41 | 100 |
| RISK | 22 | 64 |
| DIGER | 10 | 31 |
| PRIM | 16 | 30 |
| HASAR | 10 | 17 |
| MORTALITE | 2 | 13 |
| REZERV | 5 | 10 |
| **İlgili özet (CIKAR olmayan)** | 55 | 150 |

Örneklemde 33 satır `SINIRDA` notu taşır. Bu satırlar Claude tarafından ikinci kez gözden geçirildi; 3 etiket değişti. Aynı kural gereği işaretsiz 1 satır daha değiştirildi (toplam 4 satır `CIKAR` oldu). İkinci geçiş aynı modelindir, insan doğrulaması veya bağımsız tutarlılık ölçümü değildir. Keşif etiketlerindeki sınır satırları yeniden gözden geçirilmedi.

## Toplama yöntemi

- Kaynak: Kaggle `Cornell-University/arxiv`, `arxiv-metadata-oai-snapshot.json`
- Taranan satır: 3.318.391; JSON hatası 0, eksik alan 0, boş özet 0
- Filtre (başlık + özet, büyük/küçük harf duyarsız): insurance, insurer, reinsur, actuar, solvency, annuit, life table, loss reserv, chain ladder, claims count/cost/frequency/severity/reserving, ruin probability, longevity risk, Lee-Carter, age-specific mortality, mortality forecast/improvement
- HIPAA yasasının adındaki "insurance" eşleşme sayılmaz
- Kategori koşulu yoktur
- Filtreden geçen 3.454; aynı kimlik kopyası 0, aynı özet kopyası 1; temiz kayıt 3.453; geçersiz tarih 0

### Filtre geçmişi

| Sürüm | Koşul | Temiz kayıt | Sorun |
|---|---|---|---|
| v1 | kategori veya anahtar kelime | 113.206 | Yaklaşık %93'ü hiçbir anahtar kelime içermiyordu |
| v2 | yalnızca özgül ifadeler | 3.484 | HIPAA kaynaklı gürültü |
| v3 | v2, HIPAA hariç | 3.453 | Güncel sürüm |

## Örnekleme

`SEED = 42`. Keşif: 100 özet çekildi, 4'ü v3 filtresinde elendi, 96 kaldı. Örneklem: bu 100 kimlik dışarıda bırakılarak 250 özet rastgele seçildi. Ortak kayıt 0.

## Bilinen sınırlılıklar

- Gürültü yüksek: örneklemin %40'ı sigorta konusu değil.
- Sigortadan hiç söz etmeyen risk veya mortalite çalışmaları filtre dışında kalır. Ne kadar kayıt kaçtığı (duyarlılık) ölçülmedi.
- Yalnızca arXiv: dergilerde yayımlanıp arXiv'e konmayan aktüerya çalışmaları yoktur. İngilizce dışı özet çok azdır veya yoktur (ayrıca kontrol edilmedi).
- Sınıflar dengesiz; REZERV ve MORTALITE az örneklidir.
- Filtre ve kılavuz keşif örneklemine bakılarak ayarlandı; keşif örneklemi değerlendirmede kullanılmamalıdır.

## Lisans

arXiv'in lisans ve API kullanım koşulları sayfalarına göre (1 Ocak 2027'de bakıldı) metadata CC0 1.0 kapsamındadır ve özet (abstract) tanımlayıcı metadata sayılır. Başlık ve özet dönüştürülüp paylaşılabilir; metadata için atıf zorunluluğu görülmedi. arXiv'in projeyi onayladığı veya desteklediği izlenimi verilmemelidir.

Makalelerin kendi lisansları (`license` sütunu) makale metni içindir; makale PDF'leri bu pakette yoktur.

**Açık kalan noktalar:** Sayfalar, yayıncı gibi üçüncü taraflara ait olabilecek özet metinleri için bir şey söylemiyor. Kaggle veri seti sayfasının lisans alanı bu kontrolde okunamadı.

- https://info.arxiv.org/help/license/index.html
- https://info.arxiv.org/help/api/tou.html

## Kişisel veri

Yazar ve gönderen alanları alınmamıştır.

## Model aşaması için uyarı

TF-IDF, kodlama ve ölçekleme gibi veriden öğrenilen dönüşümler yalnızca eğitim bölümünde öğrenilmelidir.
