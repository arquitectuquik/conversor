import tempfile
import unittest
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from procesar_pdf import build_consolidado, build_consolidated_excel, clean_datos_excel, fix_hoja_comunicacion, safe_to_excel


class SafeToExcelTests(unittest.TestCase):
    def test_safe_to_excel_writes_multiple_visible_sheets(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "multi_sheets.xlsx"

            with pd.ExcelWriter(path, engine="openpyxl") as writer:
                safe_to_excel(pd.DataFrame({"a": [1]}), writer, "Retrospectivo", index=False)
                safe_to_excel(pd.DataFrame({"b": [2]}), writer, "Comunicación", index=False)
                safe_to_excel(pd.DataFrame({"c": [3]}), writer, "Prospectivo", index=False)

            wb = load_workbook(path)
            self.assertEqual([ws.title for ws in wb.worksheets], ["Retrospectivo", "Comunicación", "Prospectivo"])
            self.assertEqual(sum(ws.sheet_state == "visible" for ws in wb.worksheets), 3)

    def test_build_consolidated_excel_requires_tables(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            pdf = Path(tmp_dir) / "input.pdf"
            pdf.write_bytes(b"%PDF-1.4\n")
            with self.assertRaisesRegex(RuntimeError, "No se encontraron tablas"):
                build_consolidated_excel(pdf, 0)

    def test_clean_datos_excel_handles_string_numeric_columns(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            datos = Path(tmp_dir) / "datos.xlsx"

            with pd.ExcelWriter(datos, engine="openpyxl") as writer:
                safe_to_excel(
                    pd.DataFrame(
                        [["1", "valor", "x", "1"], ["2", "valor", "y", "2"]],
                        columns=[0, 1, 2, 3],
                    ),
                    writer,
                    "Retrospectivo",
                    index=False,
                    header=False,
                )
                safe_to_excel(
                    pd.DataFrame(
                        [["1", "valor", "x", "1"], ["2", "valor", "y", "2"]],
                        columns=[0, 1, 2, 3],
                    ),
                    writer,
                    "Prospectivo",
                    index=False,
                    header=False,
                )

            clean = clean_datos_excel(datos)
            wb = load_workbook(clean)
            try:
                self.assertEqual([ws.title for ws in wb.worksheets], ["Retrospectivo", "Prospectivo"])
                self.assertEqual(sum(ws.sheet_state == "visible" for ws in wb.worksheets), 2)
            finally:
                wb.close()

    def test_build_consolidado_marks_communication_type_from_source(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            datos = Path(tmp_dir) / "datos.xlsx"
            raw_comunicacion = pd.DataFrame(
                [
                    [
                        "Ana Pérez",
                        "1. Gestión en el plano de la comunicación - Retrospectivo",
                        "Fuera de la organización",
                        "1",
                        "24/05/2026",
                        "Retrospectivo",
                        "Actividad retrospectiva",
                        "Público objetivo",
                        "Correo",
                        "Detalle del mensaje",
                        "PROMYD-PRO-01",
                        "0:30",
                    ],
                    [
                        "Juan Pérez",
                        "1. Gestión en el plano de la comunicación - Retrospectivo",
                        "Fuera de la organización",
                        "1. Gestión en el plano de la comunicación - Prospectivo",
                        "1",
                        "25/05/2026",
                        "Retrospectivo",
                        "Actividad prospectiva",
                        "Público objetivo",
                        "Correo",
                        "Detalle del mensaje",
                        "PROMYD-PRO-01",
                        "1:00",
                    ],
                    [
                        "Juan Pérez",
                        "1. Gestión en el plano de la comunicación - Retrospectivo",
                        "Fuera de la organización",
                        "2",
                        "26/05/2026",
                        "Retrospectivo",
                        "Actividad prospectiva 2",
                        "Público objetivo",
                        "Correo",
                        "Detalle del mensaje",
                        "PROMYD-PRO-01",
                        "1:30",
                    ],
                ]
            )

            with pd.ExcelWriter(datos, engine="openpyxl") as writer:
                safe_to_excel(raw_comunicacion, writer, "Comunicación", index=False, header=False)

            clean = clean_datos_excel(datos)
            fix_hoja_comunicacion(clean)
            book = pd.ExcelFile(build_consolidado(clean))
            try:
                consolidado = pd.read_excel(book)
            finally:
                book.close()

            self.assertEqual(consolidado["Tipo"].tolist(), ["Retrospectivo", "Prospectivo", "Prospectivo"])


if __name__ == "__main__":
    unittest.main()
