from io import BytesIO
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

from produksi import load_model, predict_production, provinces
from waktu_tanam import (analisis_csv, analisis_data, baca_csv, daftar_provinsi, kategori_hujan,
                         kelas_kelembapan, kelas_suhu, validasi_input)

ROOT = Path(__file__).resolve().parents[1]


EXAMPLE = ROOT / "data" / "contoh_iklim_bulanan.csv"


class ProjectTests(unittest.TestCase):
    def test_production_matches_pipeline(self):
        artifact = load_model()
        self.assertEqual(len(provinces(artifact)), 8)
        row, result, _ = predict_production(artifact, "Lampung", 2020, 423000, 2660, 81, 26.8)
        expected = max(0, float(artifact["pipeline"].predict(row)[0]))
        self.assertTrue(np.isfinite(result))
        self.assertEqual(result, expected)

    def test_production_rejects_unknown_province(self):
        with self.assertRaises(ValueError):
            predict_production(load_model(), "Tidak diketahui", 2020, 423000, 2660, 81, 26.8)

    def test_planting_example(self):
        monthly, candidates, best = analisis_csv(EXAMPLE, durasi=4)
        self.assertEqual(len(monthly), 12)
        self.assertEqual(len(candidates), 9)
        self.assertEqual(best.periode.tolist(), ["Nov 2021–Feb 2022"])
        self.assertEqual(candidates.lolos.sum(), 4)

    def test_lintas_tahun(self):
        data = pd.read_csv(EXAMPLE).iloc[4:8]
        monthly, candidates, best = analisis_data(data, durasi=4)
        self.assertEqual(len(monthly), 4)
        self.assertEqual(len(candidates), 1)
        self.assertEqual(best.periode.tolist(), ["Nov 2021–Feb 2022"])
        self.assertEqual(best.tahun_awal.tolist(), [2021])
        self.assertEqual(best.tahun_akhir.tolist(), [2022])
        self.assertEqual(best.BB.tolist(), [4])

    def test_multiple_years_and_unsorted_rows(self):
        d = pd.DataFrame({
            "tahun": [2021] * 12 + [2022] * 12, "bulan": list(range(1, 13)) * 2,
            "curah_hujan": 250, "suhu": 27, "kelembapan": 80,
        }).sample(frac=1, random_state=0)
        monthly, candidates, best = analisis_data(d, durasi=4)
        self.assertEqual(len(candidates), 21)
        self.assertIn("Nov 2021–Feb 2022", best.periode.tolist())
        self.assertEqual(monthly.iloc[0].tahun, 2021)
        self.assertEqual(monthly.iloc[0].bulan, 1)
        self.assertEqual(best.periode.nunique(), 21)

    def test_filter_multiple_provinces(self):
        d = pd.read_csv(EXAMPLE)
        data = pd.concat([d, d.assign(provinsi="Aceh", curah_hujan=10)])
        self.assertEqual(daftar_provinsi(data), ["Aceh", "Lampung"])
        with self.assertRaisesRegex(ValueError, "Pilih satu provinsi"):
            analisis_data(data)
        _, _, best = analisis_data(data, provinsi="Lampung")
        self.assertEqual(best.periode.tolist(), ["Nov 2021–Feb 2022"])
        _, _, best = analisis_data(data, provinsi="Aceh")
        self.assertTrue(best.empty)

    def test_reject_gap_and_duplicate(self):
        d = pd.read_csv(EXAMPLE)
        with self.assertRaisesRegex(ValueError, "terlewat"):
            validasi_input(d.drop(index=1))
        with self.assertRaisesRegex(ValueError, "duplikat"):
            validasi_input(pd.concat([d, d.iloc[[0]]]))

    def test_shorter_than_duration(self):
        with self.assertRaisesRegex(ValueError, "minimal 5 bulan"):
            analisis_data(pd.read_csv(EXAMPLE).head(4), durasi=5)

    def test_planting_all_dry(self):
        d = pd.DataFrame({"bulan": range(1, 13), "curah_hujan": 40, "suhu": 27, "kelembapan": 80})
        _, _, best = analisis_csv(BytesIO(d.to_csv(index=False).encode()))
        self.assertTrue(best.empty)

    def test_planting_rejects_incomplete_months(self):
        with self.assertRaises(ValueError):
            analisis_csv(BytesIO(b"bulan,curah_hujan,suhu,kelembapan\n1,250,27,80\n"))

    def test_planting_all_tied(self):
        d = pd.DataFrame({"bulan": range(1, 13), "curah_hujan": 250, "suhu": 27, "kelembapan": 80})
        _, _, best = analisis_csv(BytesIO(d.to_csv(index=False).encode()))
        self.assertEqual(len(best), 9)


    def test_model_metadata_and_history(self):
        a = load_model()
        self.assertEqual((a["model_name"], a["scenario"], a["sampling"], a["split"], a["window"]),
                         ("Extra Trees", "S4", "SMOTER", "Random", "Expanding"))
        data = pd.read_csv(ROOT / "data" / "produksi_sumatera.csv")
        self.assertEqual(sorted(data.Provinsi.unique()), provinces(a))
        self.assertEqual(len(data), 224)
        self.assertFalse(data.duplicated(["Provinsi", "Tahun"]).any())

    def test_invalid_annual_input(self):
        a = load_model()
        for col, value in [(1, 2001.5), (2, 0), (3, -1), (4, 101), (5, np.nan), (5, -999)]:
            args = ["Aceh", 2020, 310000, 1900, 80, 25]
            args[col] = value
            with self.subTest(field=col), self.assertRaises(ValueError):
                predict_production(a, *args)

    def test_thresholds(self):
        self.assertEqual(kategori_hujan(pd.Series([99.99, 100, 200, 200.01])).tolist(),
                         ["BK", "BL", "BL", "BB"])
        self.assertEqual(kelas_suhu(pd.Series([17, 18, 22, 24, 29, 32, 35, 36])).tolist(),
                         ["N", "S3", "S2", "S1", "S1", "S2", "S3", "N"])
        self.assertEqual(kelas_kelembapan(pd.Series([29, 30, 33, 90, 91])).tolist(),
                         ["S3", "S2", "S1", "S1", "S3"])

    def test_excel_format(self):
        buf = pd.read_csv(EXAMPLE).to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig")
        m, _, best = analisis_csv(BytesIO(buf))
        self.assertAlmostEqual(m.suhu.iloc[0], 26.48)
        self.assertEqual(best.periode.tolist(), ["Nov 2021–Feb 2022"])

    def test_bad_csv(self):
        for content in [b"", b"bulan,suhu,suhu", b"tahun,bulan,suhu\n1,2,3,4"]:
            with self.assertRaises(ValueError):
                baca_csv(BytesIO(content))

    def test_invalid_climate(self):
        d = pd.read_csv(EXAMPLE)
        for col, value in [("bulan", 13), ("tahun", 0), ("suhu", -999),
                           ("kelembapan", 101), ("curah_hujan", -1), ("suhu", np.inf)]:
            with self.subTest(field=col), self.assertRaises(ValueError):
                validasi_input(d.assign(**{col: value}))


if __name__ == "__main__":
    unittest.main()
