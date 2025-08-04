import unittest
import logging
from pathlib import Path
from databricks.labs.bladebridge.transpiler import Transpiler

# Set up logging
logger = logging.getLogger("databricks.labs.bladebridge.transpiler")
logger.setLevel(logging.DEBUG)
handler = logging.StreamHandler()
handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

class TestTranspiler(unittest.TestCase):
    def test_talend_transpile(self):
        input_file = Path("databricks/labs/bladebridge/tests/talend_job.item")
        output_dir = Path("databricks/labs/bladebridge/tests/output")
        output_dir.mkdir(exist_ok=True)

        with open(input_file, "r") as f:
            source_code = f.read()

        transpiler = Transpiler("TALEND", "PYSPARK")
        edits, diagnostics = transpiler.transpile(str(input_file.name), source_code)

        # print the content of the output directory
        for path in sorted(output_dir.rglob("*")):
            print(path)

        self.assertEqual(len(diagnostics), 0, f"Diagnostics: {diagnostics}")
        self.assertEqual(len(edits), 1)

        self.assertGreater(len(edits[0].new_text), 0)

        self.assertIn("import os", edits[0].new_text)
        self.assertIn("from pyspark.sql import *", edits[0].new_text)
        self.assertIn("from pyspark.sql.functions import *", edits[0].new_text)
        self.assertIn("from pyspark import SparkContext", edits[0].new_text)
        self.assertIn("tFileInputDelimited_1", edits[0].new_text)
        self.assertIn("tMap_1", edits[0].new_text)
        self.assertIn("tSortRow_1", edits[0].new_text)
        self.assertIn("tFileOutputDelimited_1", edits[0].new_text)
