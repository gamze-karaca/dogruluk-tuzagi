# Doğruluk tuzağı

**%99 doğruluk alan model, 50 sahte işlemin tamamını kaçırdı.** 5.000 test işleminin 4.950’si normal olduğu için model her işleme “normal” diyerek bu skora ulaşabiliyor. Peki daha fazla sahte işlem yakalamanın karşılığında kaç yanlış alarmı incelemek gerekir?

![Dengeli modelle yakalanan 45 sahte işlem, kaçan 5 işlem ve 410 yanlış alarm](docs/yedek.png)

## Sonuçlar

Üç model aynı 5.000 test işlemini gördü. Pozitif sınıf sahte işlem (1). İki lojistik regresyonun varsayılan karar eşiği 0,50.

| Model | Accuracy | Precision | Recall | F1 | Yakalanan | Kaçan | Yanlış alarm |
|:--|--:|--:|--:|--:|--:|--:|--:|
| Hep normal | %99,00 | %0,00¹ | %0,00 | %0,00 | 0 | 50 | 0 |
| Standart lojistik regresyon | **%99,34** | **%86,96** | %40,00 | **%54,79** | 20 | 30 | 3 |
| Dengeli lojistik regresyon | %91,70 | %9,89 | **%90,00** | %17,82 | 45 | 5 | 410 |

¹ Alarm üretmeyen modelde kesinlik tanımsızdır. Kod `zero_division=0` ile bunu tabloda sıfır gösterir.

**İnceleme yükü** açısından standart model 23 alarm üretir ve 20’sinde haklıdır. Dengeli model 455 alarm üretir ve 45’inde haklıdır. Standart modele göre 25 ek sahte işlem yakalamak, 407 ek yanlış alarm anlamına gelir. Hangisinin tercih edileceği, bir sahte işlemi kaçırmanın bedeline ve kaç alarmın incelenebileceğine bağlıdır.

- [Önce ve sonra metrikleri](outputs/metrikler.csv)
- [Üç karışıklık matrisi ve beş cümlelik yorum](outputs/yorum.md)
- [101 eşik için sonuçlar](outputs/esikler.csv)
- [Ne denedim, neyi düzelttim?](NOTLAR.md)

## Çalıştırma

[Projeyi ZIP olarak indir](https://github.com/gamze-karaca/dogruluk-tuzagi/archive/refs/heads/main.zip) ve klasöre çıkar. Kurulumsuz gösterim için **deney.html** dosyasını tarayıcıda aç. Bu sayfa kayıtlı deneyin sonuçlarını içerir ve çevrimdışı çalışır. GitHub’ın HTML dosyası önizlemesi kaynak kodu gösterir.

Sonuçları yeniden üretmek için Python 3.12–3.14 ile proje klasöründe bir terminal aç. Deney Windows ve Python 3.14.2 ile çalıştırıldı. Bağımlılıklar için ilk kurulumda internet gerekir.

**Windows / PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe dogruluk.py
.\.venv\Scripts\python.exe dogruluk.py --esik 0.80
.\.venv\Scripts\python.exe -m unittest -v
```

**Linux / macOS**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python dogruluk.py
.venv/bin/python dogruluk.py --esik 0.80
.venv/bin/python -m unittest -v
```

Parametresiz çalıştırma `outputs/` içindeki üç dosyayı yeniler. `--esik` ile 0 ile 1 arasında bir sayı girildiğinde terminale bir deneme satırı eklenir. Dosyalar korunur. Ondalık için nokta kullan.

## Veri ve yöntem

[make_classification](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.make_classification.html) ile 20.000 sentetik işlem üretildi. Dışarıdan veri indirilmez. Altı sayısal özelliğin dördü sınıflandırmaya bilgi sağlar. Normal işlem oranı %99, sahte işlem oranı %1. Tek küme, `class_sep=1.7`, `flip_y=0` ve `random_state=42` kullanıldı.

[Tabakalı bölme](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.train_test_split.html) her iki kümede sınıf oranını korur. Eğitimde 14.850 normal ve 150 sahte işlem, testte 4.950 normal ve 50 sahte işlem vardır.

![Deneyin akış şeması](docs/akis.png)

[Çoğunluk modeli](https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyClassifier.html) en sık görülen sınıfı seçer. [Lojistik regresyon](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) iki kez eğitilir. İkinci eğitimde `class_weight="balanced"` her sınıfı sıklığıyla ters orantılı ağırlıklandırır. Bir sahte örnek, normal bir örneğin 99 katı ağırlık taşır. Eğitimdeki satır sayısı değişmez.

### Metrikleri nasıl okurum?

[Karışıklık matrisinde](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.confusion_matrix.html) satırlar gerçek sınıf, sütunlar tahmindir. TP yakalanan sahte işlem, FN kaçırılan sahte işlem, FP yanlış alarm, TN doğru tanınan normal işlemdir.

| Ölçüt | Soru | Dengeli modelde hesap |
|:--|:--|:--|
| Doğruluk (accuracy) | Tüm kararların kaçı doğru? | (4.540 + 45) / 5.000 |
| Kesinlik (precision) | Alarmların kaçı doğru? | 45 / 455 |
| Duyarlılık (recall) | Sahte işlemlerin kaçı yakalandı? | 45 / 50 |
| F1 | Kesinlik ve duyarlılığın harmonik ortalaması ne? | 2 × 45 / (2 × 45 + 410 + 5) |

[Metriklerin scikit-learn tanımları](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_fscore_support.html) dahil tüm teknik bağlantılara 21.12.2026 tarihinde erişildi.

### Canlı deney

`deney.html` içinde önce “Hep normal”, sonra “Dengeli lojistik regresyon” seç. Eşiği 0,50’den 0,80’e çıkarmadan önce kaç alarm beklediğini tahmin et. Aynı skorlar üzerinde eşiği yükseltmek bazı alarmları eler. Bu örnekte 455 alarmın 215’i kalır. Yakalanan sahte işlem sayısı 45’ten 35’e düşer.

Sayfada Python çıktılarındaki TP ve FP çiftleri gömülüdür. Parametreleri değiştirip Python’u yeniden çalıştırmak HTML içeriğini değiştirmez. Yeni deney için terminal ve CSV dosyalarını esas al.

## Sınırlılıklar

1. Sentetik özellikler gerçek ödeme davranışını veya zamanla değişen sahtekârlık örüntülerini temsil etmez. Sınıfların ayrılma düzeyi örnek gösterimi için seçildi.
2. Tek bir eğitim/test bölmesi kullanıldı. Testteki 50 pozitif örnekten biri bile duyarlılığı 2 yüzde puan değiştirir.
3. Yanlış alarm ve kaçırma maliyetleri ölçülmedi. En yüksek F1 her kullanım amacı için en iyi karar olmayabilir.
4. Eşikler öğretim amacıyla test kümesinde gösterildi. Uygulamada eşik ayrı doğrulama verisiyle seçilmeli ve bağımsız bir testte ölçülmelidir. Ağırlıklı modelin skorları gerçek sahtekârlık olasılığı olarak yorumlanmamalıdır.

BGP 215(3) · Bulut Bilişim ve Yapay Zekâ · 2026-2027 Güz · Konu 11
