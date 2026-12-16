# KAYNAKLAR

Bu dosya, "Gelir grubu ve yaşam beklentisi" veri setinde kullanılan her kaynağı listeler. Erişim tarihleri, betiğin (`veri_toplama_v2.py`) ürettiği `kaynak_log.json` dosyasından alınmıştır.

## 1. Dünya Bankası göstergeleri (World Development Indicators)

| Rol | Gösterge kodu | Gösterge adı | Kurum | URL | Erişim tarihi |
|---|---|---|---|---|---|
| Y (hedef) | SP.DYN.LE00.IN | Life expectancy at birth, total (years) | World Bank | https://data.worldbank.org/indicator/SP.DYN.LE00.IN | 2026-11-30 |
| Etiket kaynağı (X değil) | NY.GNP.PCAP.CD | GNI per capita, Atlas method (current US$) | World Bank | https://data.worldbank.org/indicator/NY.GNP.PCAP.CD | 2026-11-30 |
| X | SH.XPD.CHEX.GD.ZS | Current health expenditure (% of GDP) | World Bank | https://data.worldbank.org/indicator/SH.XPD.CHEX.GD.ZS | 2026-11-30 |
| X | SE.ADT.LITR.ZS | Literacy rate, adult total (% of people ages 15 and above) | World Bank (orijinal derleyici: gösterge sayfasındaki "Source" alanına bakın) | https://data.worldbank.org/indicator/SE.ADT.LITR.ZS | 2026-11-30 |
| X | IT.NET.USER.ZS | Individuals using the Internet (% of population) | World Bank (orijinal derleyici: gösterge sayfasındaki "Source" alanına bakın) | https://data.worldbank.org/indicator/IT.NET.USER.ZS | 2026-11-30 |
| X | SP.URB.TOTL.IN.ZS | Urban population (% of total population) | World Bank (orijinal derleyici: gösterge sayfasındaki "Source" alanına bakın) | https://data.worldbank.org/indicator/SP.URB.TOTL.IN.ZS | 2026-11-30 |
| X | EG.ELC.ACCS.ZS | Access to electricity (% of population) | World Bank (orijinal derleyici: gösterge sayfasındaki "Source" alanına bakın) | https://data.worldbank.org/indicator/EG.ELC.ACCS.ZS | 2026-11-30 |
| X | SL.UEM.TOTL.ZS | Unemployment, total (% of total labor force) (modeled ILO estimate) | World Bank (ILO modelli tahmini; orijinal derleyici: gösterge sayfasındaki "Source" alanına bakın) | https://data.worldbank.org/indicator/SL.UEM.TOTL.ZS | 2026-11-30 |

Dışlanan göstergeler (X'lere girmez, sızıntı riski):

- NY.GDP.PCAP.CD (GDP per capita, current US$): gelir grubuyla doğrudan ilişkili.
- SP.DYN.IMRT.IN (Infant mortality rate): yaşam beklentisiyle çok yüksek korelasyonlu.

Not: Kurum sütununda yalnızca WB'nin kendi adı yazılıdır. Orijinal derleyici kuruluşlar (UNESCO, ITU, ILO, BM vb.) her gösterge sayfasındaki "Source" alanında yazar. Yayınlamadan önce bu alanları teyit edip tabloya ekleyin.

## 2. Gelir grubu eşikleri

| Kaynak | Dosya | Kurum | URL | Erişim tarihi |
|---|---|---|---|---|
| WB tarihsel gelir sınıflandırması (Atlas, GNI kişi başı, cari $) | OGHIST_2026_10_08.xlsx (sayfa: "Thresholds") | World Bank, Operational and Analytical Classifications | https://datahelpdesk.worldbank.org/knowledgebase/articles/378834-how-does-the-world-bank-classify-countries | [elle doldurulacak: indirme tarihi] |

Türetilmiş dosya: `wb_gelir_esikleri.csv` (2000–2023, 24 yıl, her yıl için `low_max`, `lower_mid_max`, `upper_mid_max`). Dosya yukarıdaki OGHIST sayfasından alınıp yalnızca sütun düzenlemesi yapılmıştır. Eşik değerleri uydurulmamıştır. 2019 satırı, dosyanın "Parameters" sayfasındaki FY21 değerleriyle (1.035 / 4.045 / 12.535) eşleşmektedir.

## 3. Lisans ve atıf

Dünya Bankası verileri, WB'nin açık veri koşulları altında yayımlanır. Bu koşullar genellikle Creative Commons Attribution 4.0 (CC BY 4.0) lisansına eşdeğerdir. Ancak lisans koşulları gösterge bazında değişebilir ve ILO / UNESCO / ITU gibi üçüncü taraf kaynaklı göstergelerde ek koşullar olabilir. **Yayımlamadan önce her gösterge sayfasındaki "Terms of Use" bölümünü kontrol edin.**

Önerilen atıf (README ve veri kartında kullanılabilir):

> World Bank. (2026). World Development Indicators. Erişim: 30 Kasım 2026. https://data.worldbank.org
>
> World Bank. (2026). Historical income classifications (OGHIST), dosya tarihi 8 Ekim 2026. https://datahelpdesk.worldbank.org

## 4. Kod ve yazılım

- Betik: `veri_toplama_v2.py`, Python 3, pandas kullanılır.
- Veri, betik çalıştırıldığında WB API v2 üzerinden yeniden çekilebilir. İnternet kapalıysa elle indirilen CSV dosyaları kullanılır.
