# Sütun Sözlüğü

| Sütun | Tür | Açıklama | Dosya |
|---|---|---|---|
| `id` | metin | arXiv kimliği. Metin olarak okunmalı (`dtype={"id": str}`), yoksa baştaki sıfırlar kaybolur. | hepsi |
| `title` | metin | Makale başlığı; satır sonu içerebilir. | hepsi |
| `abstract` | metin | Özet; analiz birimi. Satır sonu içerebilir. | hepsi |
| `categories` | metin | Boşlukla ayrılmış arXiv kategorileri. | hepsi |
| `update_date` | tarih (YYYY-AA-GG) | Kaydın son güncelleme tarihi; yayın tarihi değildir. | hepsi |
| `license` | metin | Makalenin lisans bağlantısı veya `(belirtilmemiş)`. | hepsi |
| `ozet_hash` | metin, 32 karakter | Özetin küçük harfe çevrilip boşlukları sadeleştirilmiş halinin MD5 değeri (bir kayıtta sınanarak doğrulandı). | hepsi |
| `etiket` | metin | `PRIM`, `HASAR`, `REZERV`, `MORTALITE`, `RISK`, `DIGER`, `CIKAR`; iki konu `;` ile ayrılır. | etiketli dosyalar |
| `etiket_notu` | metin | `DIGER` gerekçesi veya `SINIRDA` açıklaması; boş olabilir. | etiketli dosyalar |
| `etiket_kaynagi` | metin | Her satırda `claude`: yapay zekâ etiketi, insan doğrulaması yok. | etiketli dosyalar |
