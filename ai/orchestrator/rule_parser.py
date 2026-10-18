import re
from ai.schemas.llm_response import LLMQueryResponse, ParseStatus
from ai.schemas.query_schema import (
    MERISQuery,
    Operation,
    SpatialFilter,
    QueryFilters,
    Variable,
    VisualizationRequest,
    VisualizationType,
)


class RuleBasedQueryParser:
    """Offline parser for a limited set of MERIS text queries."""

    VARIABLE_PATTERNS = {
        Variable.TEMPERATURE: r"\b(temperature|temp|thermal)\b",
        Variable.SALINITY: r"\b(salinity|salinities|sal)\b",
        Variable.PRESSURE: r"\b(pressure|pres)\b",
    }

    OPERATION_PATTERNS = [
        (Operation.AVERAGE, r"\b(average|avg|mean)\b"),
        (Operation.MINIMUM, r"\b(minimum|min|lowest)\b"),
        (Operation.MAXIMUM, r"\b(maximum|max|highest)\b"),
        (Operation.PROFILE, r"\b(profile|vertical profile)\b"),
        (Operation.COMPARE, r"\b(compare|comparison)\b"),
    ]

    @staticmethod
    def _extract_spatial_filter(message: str) -> SpatialFilter:
        """Extract explicit latitude/longitude ranges or known regions."""

        def extract_range(axis_pattern: str):
            pattern = (
                rf"\b{axis_pattern}\b\s*"
                rf"(?:between\s*)?"
                rf"(-?\d+(?:\.\d+)?)\s*"
                rf"(?:to|and|through|[-\u2013\u2014])\s*"
                rf"(-?\d+(?:\.\d+)?)\b"
            )
            match = re.search(pattern, message)

            if not match:
                return None, None

            first, second = map(float, match.groups())
            return min(first, second), max(first, second)

        lat_min, lat_max = extract_range(r"(?:latitude|lat)")
        lon_min, lon_max = extract_range(r"(?:longitude|lon|long)")

        if any(value is not None for value in (
            lat_min, lat_max, lon_min, lon_max
        )):
            return SpatialFilter(
                latitude_min=lat_min,
                latitude_max=lat_max,
                longitude_min=lon_min,
                longitude_max=lon_max,
            )

        if "arabian sea" in message:
            return SpatialFilter(
                latitude_min=5,
                latitude_max=25,
                longitude_min=50,
                longitude_max=80,
            )

        return SpatialFilter()

    def parse(self, user_message: str) -> LLMQueryResponse:
        message = user_message.strip().lower()

        if not message:
            return self._clarify("Please enter a scientific query.")

        variables = [
            variable
            for variable, pattern in self.VARIABLE_PATTERNS.items()
            if re.search(pattern, message)
        ]

        if not variables:
            return self._clarify(
                "Which variable do you want to explore: temperature, "
                "salinity, or pressure?"
            )

        operation = Operation.SELECT
        for candidate, pattern in self.OPERATION_PATTERNS:
            if re.search(pattern, message):
                operation = candidate
                break

        if operation in {
            Operation.AVERAGE,
            Operation.MINIMUM,
            Operation.MAXIMUM,
            Operation.PROFILE,
        } and len(variables) != 1:
            return self._clarify(
                "That operation currently requires one variable. "
                "Please ask about temperature, salinity, or pressure separately."
            )

        if "indian ocean" in message and "arabian sea" not in message:
            has_explicit_coordinates = (
                re.search(r"\b(latitude|lat)\b", message)
                and re.search(r"\b(longitude|lon|long)\b", message)
            )
            if not has_explicit_coordinates:
                return self._clarify(
                    "Please specify a more precise region. "
                    "You can provide latitude and longitude ranges."
                )

        spatial = self._extract_spatial_filter(message)

        visualization = VisualizationType.NONE
        if operation == Operation.PROFILE:
            visualization = VisualizationType.PROFILE
        elif operation == Operation.COMPARE:
            visualization = VisualizationType.COMPARISON
        elif any(word in message for word in ("table", "list", "show")):
            visualization = VisualizationType.TABLE

        query = MERISQuery(
            variables=variables,
            operation=operation,
            filters=QueryFilters(spatial=spatial),
            visualization=VisualizationRequest(type=visualization),
        )

        return LLMQueryResponse(
            status=ParseStatus.READY,
            query=query,
        )

    @staticmethod
    def _clarify(question: str) -> LLMQueryResponse:
        return LLMQueryResponse(
            status=ParseStatus.CLARIFICATION_REQUIRED,
            clarification_question=question,
        )

