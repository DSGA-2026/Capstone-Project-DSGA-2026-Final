from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


class AppTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        self.assertFalse(self.app.exception)

    def test_production_updates(self):
        app = self.app.switch_page("views/prediksi_produksi.py").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.number_input), 5)
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertIn("production_result", app.session_state)
        app.number_input(key="year").set_value(2026).run()
        self.assertNotIn("production_result", app.session_state)
        app.button[0].click().run()
        self.assertTrue(app.warning)
        app.button[1].click().run()
        self.assertEqual(app.number_input(key="year").value, 2020)
        self.assertNotIn("production_result", app.session_state)

    def test_upload_and_result(self):
        app = self.app.switch_page("views/rekomendasi_tanam.py").run()
        self.assertFalse(app.exception)
        self.assertTrue(app.button[0].disabled)
        example = ROOT / "data" / "contoh_iklim_bulanan.csv"
        app.session_state["uploaded_climate"] = (example.name, example.read_bytes())
        app.run()
        self.assertFalse(app.exception)
        next(b for b in app.button if b.label == "Analisis waktu tanam").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["planting_result"][2].periode.iloc[0], "Nov 2021–Feb 2022")
        self.assertEqual(len(app.tabs), 3)
        self.assertEqual(len(app.get("vega_lite_chart")), 3)
        app.button[0].click().run()
        self.assertNotIn("planting_result", app.session_state)

    def test_corrupt_upload(self):
        app = self.app.switch_page("views/rekomendasi_tanam.py").run()
        app.session_state["uploaded_climate"] = ("file.csv", b"bulan,bulan,suhu\n")
        app.run()
        self.assertTrue(app.error)
        self.assertTrue(next(b for b in app.button if b.label == "Analisis waktu tanam").disabled)
        self.assertFalse(app.exception)


if __name__ == "__main__":
    unittest.main()
