# %99 doğruluk neden yetmez?

Testteki 5000 işlemin 4950 tanesi normal olduğu için her işleme normal diyen model %99 doğruluğa ulaştı.
Bu model 50 sahte işlemin tamamını kaçırdı ve duyarlılığı sıfır kaldı.
Standart lojistik regresyon 20 sahte işlemi yakalarken 3 yanlış alarm verdi.
Sınıflara dengeli ağırlık verince yakalanan sahte işlem sayısı 45, yanlış alarm sayısı 410 oldu.
Bu yüzden model seçerken kaçırılan işlem sayısıyla birlikte ekibin inceleyebileceği alarm sayısını da dikkate almak gerekir.

## Karışıklık matrisleri

Satırlar gerçeği, sütunlar modelin kararını gösterir.

### Hep normal

| Gerçek / Tahmin | Normal | Sahte |
| --- | ---: | ---: |
| Normal | 4950 (TN) | 0 (FP) |
| Sahte | 50 (FN) | 0 (TP) |

### Standart

| Gerçek / Tahmin | Normal | Sahte |
| --- | ---: | ---: |
| Normal | 4947 (TN) | 3 (FP) |
| Sahte | 30 (FN) | 20 (TP) |

### Dengeli

| Gerçek / Tahmin | Normal | Sahte |
| --- | ---: | ---: |
| Normal | 4540 (TN) | 410 (FP) |
| Sahte | 5 (FN) | 45 (TP) |
