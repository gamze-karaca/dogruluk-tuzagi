"""%99 doğruluk tuzağı. Çalıştırmak için: py dogruluk.py"""

import argparse
import csv
from pathlib import Path

from sklearn.datasets import make_classification
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import train_test_split

TOHUM = 42
CIKTI = Path(__file__).resolve().parent / "outputs"


def veri_hazirla():
    """0 normal, 1 sahte. Etiket gürültüsü %1 oranını değiştirmesin."""
    X, y = make_classification(
        n_samples=20_000, n_features=6, n_informative=4, n_redundant=0,
        n_clusters_per_class=1, weights=[0.99, 0.01], flip_y=0,
        class_sep=1.7, random_state=TOHUM,
    )
    return train_test_split(X, y, test_size=0.25, stratify=y, random_state=TOHUM)


def olc(ad, gercek, tahmin):
    """Satırlar gerçek sınıfı, sütunlar tahmini gösterir."""
    tn, fp, fn, tp = confusion_matrix(gercek, tahmin, labels=[0, 1]).ravel()
    # Hiç alarm yoksa precision tanımsızdır. Tabloda 0 ile gösteriyoruz.
    p, r, f1, _ = precision_recall_fscore_support(
        gercek, tahmin, average="binary", pos_label=1, zero_division=0
    )
    return {
        "model": ad, "accuracy": round(accuracy_score(gercek, tahmin), 6),
        "precision": round(p, 6), "recall": round(r, 6), "f1": round(f1, 6),
        "TN": int(tn), "FP": int(fp), "FN": int(fn), "TP": int(tp),
    }


def deneyi_calistir():
    X_egitim, X_test, y_egitim, y_test = veri_hazirla()
    cogunluk = DummyClassifier(strategy="most_frequent")
    standart = LogisticRegression(max_iter=1000)
    dengeli = LogisticRegression(max_iter=1000, class_weight="balanced")

    tablo = []
    for ad, model in [("Hep normal", cogunluk), ("Standart", standart), ("Dengeli", dengeli)]:
        model.fit(X_egitim, y_egitim)
        tablo.append(olc(ad, y_test, model.predict(X_test)))

    # Aynı eğitilmiş modelin 1 sınıfına verdiği skorları tekrar kullan.
    skorlar = dengeli.predict_proba(X_test)[:, 1]
    return tablo, y_test, skorlar


def csv_yaz(dosya, satirlar):
    with (CIKTI / dosya).open("w", newline="", encoding="utf-8") as f:
        yazici = csv.DictWriter(f, fieldnames=satirlar[0].keys(), lineterminator="\n")
        yazici.writeheader()
        yazici.writerows(satirlar)


def rapor_yaz(tablo):
    once, standart, sonra = tablo
    toplam = once["TN"] + once["FP"] + once["FN"] + once["TP"]
    sahte = once["FN"] + once["TP"]
    metin = f"""# %99 doğruluk neden yetmez?

Testteki {toplam} işlemin {once['TN']} tanesi normal olduğu için her işleme normal diyen model %99 doğruluğa ulaştı.
Bu model {sahte} sahte işlemin tamamını kaçırdı ve duyarlılığı sıfır kaldı.
Standart lojistik regresyon {standart['TP']} sahte işlemi yakalarken {standart['FP']} yanlış alarm verdi.
Sınıflara dengeli ağırlık verince yakalanan sahte işlem sayısı {sonra['TP']}, yanlış alarm sayısı {sonra['FP']} oldu.
Bu yüzden model seçerken kaçırılan işlem sayısıyla birlikte ekibin inceleyebileceği alarm sayısını da dikkate almak gerekir.

## Karışıklık matrisleri

Satırlar gerçeği, sütunlar modelin kararını gösterir.
"""
    for s in tablo:
        metin += f"""
### {s['model']}

| Gerçek / Tahmin | Normal | Sahte |
| --- | ---: | ---: |
| Normal | {s['TN']} (TN) | {s['FP']} (FP) |
| Sahte | {s['FN']} (FN) | {s['TP']} (TP) |
"""
    (CIKTI / "yorum.md").write_text(metin, encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description="Doğruluk tuzağı deneyi")
    parser.add_argument("--esik", type=float, help="Dengeli modeli farklı bir eşikte dene")
    args = parser.parse_args()
    if args.esik is not None and not 0 <= args.esik <= 1:
        parser.error("Eşik 0 ile 1 arasında olmalı. Örnek: --esik 0.80")

    tablo, gercek, skorlar = deneyi_calistir()
    if args.esik is None:
        CIKTI.mkdir(exist_ok=True)
        csv_yaz("metrikler.csv", tablo)
        rapor_yaz(tablo)
        tarama = []
        for i in range(101):
            esik = i / 100
            satir = olc("Dengeli", gercek, skorlar >= esik)
            tarama.append({"esik": esik, **satir})
        csv_yaz("esikler.csv", tarama)
        print("Sonuçlar outputs/ klasörüne kaydedildi.")
    else:
        # Canlı deneme teslim dosyalarını değiştirmez.
        tablo.append(olc(f"Eşik {args.esik:g}", gercek, skorlar >= args.esik))

    print("Model          Accuracy  Precision   Recall       F1     TN    FP    FN    TP")
    for s in tablo:
        print(f"{s['model']:<14} {s['accuracy']:8.2%} {s['precision']:10.2%} "
              f"{s['recall']:8.2%} {s['f1']:8.2%} {s['TN']:6} {s['FP']:5} "
              f"{s['FN']:5} {s['TP']:5}")


if __name__ == "__main__":
    main()
