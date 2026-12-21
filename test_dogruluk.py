"""Dosyalara yazmadan deneyin sayısal tutarlılığını kontrol eder."""

import unittest

from dogruluk import deneyi_calistir, olc, veri_hazirla


class DeneyTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tablo, cls.gercek, cls.skor = deneyi_calistir()

    def test_ayrim(self):
        _, _, egitim, test = veri_hazirla()
        self.assertEqual((len(egitim), sum(egitim)), (15000, 150))
        self.assertEqual((len(test), sum(test)), (5000, 50))

    def test_hep_normal(self):
        ilk = self.tablo[0]
        self.assertEqual(ilk["accuracy"], 0.99)
        self.assertEqual((ilk["TN"], ilk["FP"], ilk["FN"], ilk["TP"]), (4950, 0, 50, 0))
        self.assertEqual((ilk["precision"], ilk["recall"], ilk["f1"]), (0, 0, 0))

    def test_metrikleri_sayilardan_dogrula(self):
        for s in self.tablo:
            tn, fp, fn, tp = s["TN"], s["FP"], s["FN"], s["TP"]
            self.assertEqual((tn + fp, fn + tp), (4950, 50))
            self.assertAlmostEqual(s["accuracy"], (tn + tp) / 5000, places=6)
            self.assertAlmostEqual(s["recall"], tp / 50, places=6)
            if tp + fp:
                self.assertAlmostEqual(s["precision"], tp / (tp + fp), places=6)
            self.assertAlmostEqual(s["f1"], 2 * tp / (2 * tp + fp + fn), places=6)

    def test_varsayilan_esik(self):
        sonuc = olc("Dengeli", self.gercek, self.skor >= 0.50)
        self.assertEqual(sonuc, self.tablo[2])

    def test_esik_artinca_alarmlar_artamaz(self):
        onceki = (50, 4950)
        for i in range(101):
            s = olc("Dengeli", self.gercek, self.skor >= i / 100)
            self.assertLessEqual(s["TP"], onceki[0])
            self.assertLessEqual(s["FP"], onceki[1])
            onceki = s["TP"], s["FP"]


if __name__ == "__main__":
    unittest.main()
