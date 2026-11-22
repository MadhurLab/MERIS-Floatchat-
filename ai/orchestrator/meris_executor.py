import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from ai.schemas.llm_response import (
    LLMQueryResponse,
    ParseStatus,
)


class MERISExecutor:
    def __init__(
        self,
        bridge_path: str | None = None,
        database_path: str | None = None,
    ):
        project_root = Path(__file__).resolve().parents[2]

        # Original C++ bridge location.
        default_bridge = (
            project_root / "backend" / "engine" / "tests" / "meris_json_bridge.exe"
            if os.name == "nt"
            else project_root / "backend" / "engine" / "bin" / "meris_json_bridge"
        )
        self.bridge_path = Path(
            bridge_path or os.getenv("MERIS_BRIDGE_PATH") or default_bridge
        )

        # Original MERIS DuckDB database.
        self.database_path = Path(
            database_path
            or os.getenv("MERIS_DB_PATH")
            or project_root / "data" / "argo" / "meris.duckdb"
        )

        # ASCII-only temporary directory.
        #
        # This avoids Windows command-line encoding problems caused
        # by the project's Japanese "ドキュメント" directory.
        self.runtime_directory = (
            Path(tempfile.gettempdir())
            / "meris_runtime"
        )

        self.runtime_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

    def execute(
        self,
        response: LLMQueryResponse,
    ) -> dict:

        # ---------------------------------------------------------
        # 1. Handle clarification
        # ---------------------------------------------------------

        if response.status == ParseStatus.CLARIFICATION_REQUIRED:

            return {
                "success": False,
                "stage": "clarification",
                "clarification_question":
                    response.clarification_question,
            }

        # ---------------------------------------------------------
        # 2. Require a parsed MERIS query
        # ---------------------------------------------------------

        if response.query is None:

            raise ValueError(
                "READY response must contain a query."
            )

        # ---------------------------------------------------------
        # 3. Verify bridge
        # ---------------------------------------------------------

        if not self.bridge_path.exists():

            return {
                "success": False,
                "stage": "python_executor",
                "error":
                    "MERIS C++ bridge executable was not found.",
                "bridge_path":
                    str(self.bridge_path),
            }

        # ---------------------------------------------------------
        # 4. Verify original database
        # ---------------------------------------------------------

        if not self.database_path.exists():

            return {
                "success": False,
                "stage": "python_executor",
                "error":
                    "MERIS DuckDB database was not found.",
                "database_path":
                    str(self.database_path),
            }

        # ---------------------------------------------------------
        # 5. Convert Pydantic query to JSON
        # ---------------------------------------------------------

        query_json = response.query.model_dump(
            mode="json"
        )

        # ---------------------------------------------------------
        # 6. Create ASCII-only runtime query path
        # ---------------------------------------------------------

        query_file = (
            self.runtime_directory
            / "runtime_query.json"
        )

        query_file.write_text(
            json.dumps(
                query_json,
                indent=2,
            ),
            encoding="utf-8",
        )

        # ---------------------------------------------------------
        # 7. Resolve database path for the current platform
        # ---------------------------------------------------------
        # Windows keeps the historical ASCII-only copy workaround.
        # Linux passes the configured persistent-disk path directly.
        runtime_database = self.database_path

        if os.name == "nt":
            runtime_database = self.runtime_directory / "meris.duckdb"
            try:
                shutil.copy2(self.database_path, runtime_database)
            except OSError as error:
                return {
                    "success": False,
                    "stage": "python_executor",
                    "error": "Failed to create temporary DuckDB database copy.",
                    "details": str(error),
                    "source_database": str(self.database_path),
                    "runtime_database": str(runtime_database),
                }

        # ---------------------------------------------------------
        # 8. Verify runtime files
        # ---------------------------------------------------------

        if not query_file.exists():

            return {
                "success": False,
                "stage": "python_executor",
                "error":
                    "Runtime query file was not created.",
            }

        if not runtime_database.exists():

            return {
                "success": False,
                "stage": "python_executor",
                "error":
                    "DuckDB database was not found.",
                "database_path": str(runtime_database),
            }

        # ---------------------------------------------------------
        # 9. Execute C++ MERIS bridge
        # ---------------------------------------------------------

        process = subprocess.run(
            [
                str(self.bridge_path),
                str(query_file),
                str(runtime_database),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        stdout = process.stdout.strip()
        stderr = process.stderr.strip()

        # ---------------------------------------------------------
        # 10. Parse bridge response
        # ---------------------------------------------------------

        if stdout:

            try:

                result = json.loads(
                    stdout
                )

                result["bridge_return_code"] = (
                    process.returncode
                )

                if stderr:

                    result["bridge_stderr"] = (
                        stderr
                    )

                return result

            except json.JSONDecodeError as error:

                return {
                    "success": False,
                    "stage": "bridge",
                    "error":
                        "C++ bridge returned invalid JSON.",
                    "raw_output":
                        stdout,
                    "stderr":
                        stderr,
                    "parse_error":
                        str(error),
                    "return_code":
                        process.returncode,
                }

        # ---------------------------------------------------------
        # 11. Empty bridge response
        # ---------------------------------------------------------

        return {
            "success": False,
            "stage": "bridge",
            "error":
                "C++ bridge returned no output.",
            "stderr":
                stderr,
            "return_code":
                process.returncode,
        }