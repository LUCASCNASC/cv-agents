import os
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "scripts"))

import generate_company_report


class GenerateCompanyReportTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.base_dir = self.temp_dir.name
        os.makedirs(os.path.join(self.base_dir, "scripts"))
        os.makedirs(os.path.join(self.base_dir, "templates"))
        shutil.copy(
            os.path.join(PROJECT_ROOT, "templates", "company-report-template.html"),
            os.path.join(self.base_dir, "templates", "company-report-template.html")
        )
        self.script_path = os.path.join(self.base_dir, "scripts", "generate_company_report.py")

    def test_report_marks_missing_data_and_escapes_site_content(self):
        extracted = {
            "company_name": "Acme",
            "url": "https://example.test",
            "meta_description": '<img src=x onerror="alert(1)">',
            "headings": ["<script>alert(1)</script>", "Plataforma"],
            "tech_ai_mentions": ["<svg onload=alert(1)>"]
        }

        with patch.object(generate_company_report, "__file__", self.script_path), \
                patch.object(generate_company_report, "crawl_company_site", return_value=extracted), \
                patch("generate_pdf.convert_html_to_pdf"):
            result = generate_company_report.generate_report("https://example.test")

        with open(result["html"], encoding="utf-8") as report_file:
            html_content = report_file.read()
        with open(result["md"], encoding="utf-8") as report_file:
            markdown_content = report_file.read()

        self.assertIn("&lt;img", html_content)
        self.assertNotIn("<img src=x", html_content)
        self.assertIn("&lt;script&gt;", html_content)
        self.assertNotIn("<script>alert", html_content)
        self.assertIn("Não identificado nas fontes consultadas.", html_content)
        self.assertIn("Não identificado nas fontes consultadas.", markdown_content)
        self.assertIn("não classificados como produtos", markdown_content)
        self.assertNotIn("Fundada com a proposta", markdown_content)
        self.assertNotIn("Foco em expansão de clientes", markdown_content)
        self.assertIn("**Setor:** Não informado\\.", markdown_content)

    def test_crawl_error_stops_generation(self):
        with patch.object(generate_company_report, "__file__", self.script_path), \
                patch.object(
                    generate_company_report,
                    "crawl_company_site",
                    return_value={"error": "navigation failed"}
                ):
            with self.assertRaisesRegex(RuntimeError, "navigation failed"):
                generate_company_report.generate_report("https://example.test")

        self.assertFalse(os.path.exists(os.path.join(self.base_dir, "reports")))


if __name__ == "__main__":
    unittest.main()
