import unittest

from fuzzy import hitung, rekomendasi, validasi_input


class TestFuzzy(unittest.TestCase):
    def test_hitung_manual_s4(self):
        # Jarak 800 km: μ Rendah = (1500-800)/1000 = 0.7, μ Sedang = (800-500)/1000 = 0.3
        # Beban 9: μ Berat = 1
        # R3 (Rendah, Berat -> Normal): α = 0.7, z = 400 + 0.7*600 = 820
        # R6 (Sedang, Berat -> Segera): α = 0.3, z = 800 - 0.3*800 = 560
        h = hitung(800, 9)
        self.assertAlmostEqual(h.tsukamoto, (0.7 * 820 + 0.3 * 560) / 1.0, places=2)
        self.assertAlmostEqual(h.sugeno, (0.7 * 900 + 0.3 * 200) / 1.0, places=2)

    def test_jumlah_aturan(self):
        self.assertEqual(len(hitung(1500, 5).aturan), 9)

    def test_rekomendasi(self):
        self.assertEqual(rekomendasi(100), "Ganti Oli Sekarang")
        self.assertEqual(rekomendasi(700), "Jadwalkan Ganti Oli")
        self.assertEqual(rekomendasi(1500), "Oli Masih Aman")

    def test_validasi(self):
        self.assertEqual(len(validasi_input("abc", "15")[2]), 2)
        self.assertEqual(validasi_input("1200", "4")[2], [])


if __name__ == "__main__":
    unittest.main()
