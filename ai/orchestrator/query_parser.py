import re
from typing import Optional

from ai.schemas.query_schema import (
    MERISQuery,
    Variable,
    Operation,
    MeasurementMode,
    QCPolicy,
)


class QueryParser:
    """
    Converts natural-language MERIS requests into
    validated MERISQuery objects.

    V1 uses deterministic parsing so that the AI
    contract can be tested without an LLM.
    """

    def parse(self, text: str) -> MERISQuery:

        normalized = text.lower().strip()

        variable = self._extract_variable(normalized)
        operation = self._extract_operation(normalized)

        latitude_min, latitude_max = (
            self._extract_latitude_range(normalized)
        )

        longitude_min, longitude_max = (
            self._extract_longitude_range(normalized)
        )

        pressure_min, pressure_max = (
            self._extract_pressure_range(normalized)
        )

        platform_number = (
            self._extract_platform(normalized)
        )

        visualization = (
            self._extract_visualization(normalized)
        )

        measurement_mode = (
            self._extract_measurement_mode(normalized)
        )

        qc_policy = (
            self._extract_qc_policy(normalized)
        )

        return MERISQuery(
            variables=[variable],

            filters={
                "spatial": {
                    "latitude_min": latitude_min,
                    "latitude_max": latitude_max,
                    "longitude_min": longitude_min,
                    "longitude_max": longitude_max,
                },

                "pressure": {
                    "min_pressure": pressure_min,
                    "max_pressure": pressure_max,
                    "unit": "dbar",
                },

                "platform": {
                    "platform_number": platform_number,
                },
            },

            measurement_mode=measurement_mode,

            qc_policy=qc_policy,

            operation=operation,

            visualization={
                "type": visualization,
            },
        )

    # --------------------------------------------------------
    # VARIABLE
    # --------------------------------------------------------

    def _extract_variable(
        self,
        text: str
    ) -> Variable:

        if "temperature" in text or "temp" in text:
            return Variable.TEMPERATURE

        if "salinity" in text or "salinity" in text:
            return Variable.SALINITY

        if "pressure" in text:
            return Variable.PRESSURE

        raise ValueError(
            "Could not determine the scientific variable."
        )

    # --------------------------------------------------------
    # OPERATION
    # --------------------------------------------------------

    def _extract_operation(
        self,
        text: str
    ) -> Operation:

        if "average" in text or "mean" in text:
            return Operation.AVERAGE

        if "minimum" in text or "min" in text:
            return Operation.MINIMUM

        if "maximum" in text or "max" in text:
            return Operation.MAXIMUM

        if "profile" in text:
            return Operation.PROFILE

        if "compare" in text or "comparison" in text:
            return Operation.COMPARE

        return Operation.SELECT

    # --------------------------------------------------------
    # LATITUDE
    # --------------------------------------------------------

    def _extract_latitude_range(
        self,
        text: str
    ) -> tuple[Optional[float], Optional[float]]:

        match = re.search(
            r"(\d+(?:\.\d+)?)\s*(?:°?\s*)?(?:n|north)"
            r".*?"
            r"(\d+(?:\.\d+)?)\s*(?:°?\s*)?(?:n|north)",
            text
        )

        if match:
            values = sorted([
                float(match.group(1)),
                float(match.group(2)),
            ])

            return values[0], values[1]

        return None, None

    # --------------------------------------------------------
    # LONGITUDE
    # --------------------------------------------------------

    def _extract_longitude_range(
        self,
        text: str
    ) -> tuple[Optional[float], Optional[float]]:

        match = re.search(
            r"(\d+(?:\.\d+)?)\s*(?:°?\s*)?(?:e|east)"
            r".*?"
            r"(\d+(?:\.\d+)?)\s*(?:°?\s*)?(?:e|east)",
            text
        )

        if match:
            values = sorted([
                float(match.group(1)),
                float(match.group(2)),
            ])

            return values[0], values[1]

        return None, None

    # --------------------------------------------------------
    # PRESSURE
    # --------------------------------------------------------

    def _extract_pressure_range(
        self,
        text: str
    ) -> tuple[Optional[float], Optional[float]]:

        patterns = [
            r"(\d+(?:\.\d+)?)\s*(?:to|-)\s*"
            r"(\d+(?:\.\d+)?)\s*dbar",

            r"between\s+(\d+(?:\.\d+)?)\s*(?:and|to)\s*"
            r"(\d+(?:\.\d+)?)\s*dbar",
        ]

        for pattern in patterns:

            match = re.search(pattern, text)

            if match:

                values = sorted([
                    float(match.group(1)),
                    float(match.group(2)),
                ])

                return values[0], values[1]

        return None, None

    # --------------------------------------------------------
    # PLATFORM
    # --------------------------------------------------------

    def _extract_platform(
        self,
        text: str
    ) -> Optional[str]:

        match = re.search(
            r"(?:float|platform)"
            r"(?:\s*(?:id|number))?"
            r"\s*(?:is\s*)?"
            r"(\d{6,7})",
            text
        )

        if match:
            return match.group(1)

        return None

    # --------------------------------------------------------
    # VISUALIZATION
    # --------------------------------------------------------

    def _extract_visualization(
        self,
        text: str
    ) -> str:

        if "profile" in text:
            return "profile"

        if "map" in text:
            return "map"

        if "plot" in text:
            return "time_series"

        if "chart" in text:
            return "time_series"

        if "table" in text:
            return "table"

        if "compare" in text:
            return "comparison"

        return "none"

    # --------------------------------------------------------
    # MEASUREMENT MODE
    # --------------------------------------------------------

    def _extract_measurement_mode(
        self,
        text: str
    ) -> MeasurementMode:

        if "adjusted" in text:
            return MeasurementMode.ADJUSTED

        return MeasurementMode.RAW

    # --------------------------------------------------------
    # QC POLICY
    # --------------------------------------------------------

    def _extract_qc_policy(
        self,
        text: str
    ) -> QCPolicy:

        if "all data" in text:
            return QCPolicy.ALL

        if "all measurements" in text:
            return QCPolicy.ALL

        return QCPolicy.GOOD