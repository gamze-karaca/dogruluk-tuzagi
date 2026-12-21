# Deney notları

## Sınıflar ne kadar ayrışıyor?

İlk denemede `class_sep=1.0` kullandım. Standart model 50 sahte işlemin yalnızca 8’ini yakaladı. Dengeli model ise 34 sahte işlem bulurken 1.026 normal işlem için yanlış alarm verdi. Bu sonuç, sınıfların ne kadar örtüştüğünün sonuçları etkilediğini gösterdi.

Aynı tohumla 1,3, 1,5 ve 1,7 değerlerini de denedim. Sınıf ağırlığının etkisini daha anlaşılır bir örnekle göstermek için son deneyde 1,7 kullandım. Bu seçim sentetik problemi kolaylaştırıyor. Sayılar gerçek bir sistemin performans tahmini olarak kullanılamaz.

## Alarm yoksa kesinlik nasıl hesaplanır?

Hep normal diyen modelde doğru ve yanlış alarm sayıları sıfır oldu. Kesinlik formülünde payda sıfır olduğu için matematiksel sonuç tanımsız kaldı. Tabloda `zero_division=0` kullandım ve bu gösterim kararını raporda belirttim.

## Ağırlık ve eşik aynı şeyi mi yapıyor?

Standart modelin yakaladığı 20 sahte işlem, dengeli eğitimle 45’e çıktı. Ancak yanlış alarm sayısı 3’ten 410’a yükseldi. Aynı dengeli modelin skorlarını bu kez 0,80 eşiğiyle değerlendirdim. Yanlış alarmlar 180’e indi ama 10 sahte işlem daha kaçtı. Ağırlık eğitim sırasında, eşik ise skorları karara çevirirken etkili oldu.

## Tekrar kontrolü

Bir canlı denemenin teslim sonuçlarını değiştirmemesi için `--esik` verilince yalnızca terminale yazdırdım. Matris hücrelerinden dört metriği tekrar hesaplayıp kütüphanenin sonuçlarıyla karşılaştırdım. Aynı skorlar üzerinde eşiği yükselttiğimde ne doğru ne de yanlış alarm sayısının artabildiğini 101 adımda kontrol ettim.
