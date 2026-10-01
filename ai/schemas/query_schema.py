from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, model_validator


# ============================================================
# ENUMS
# ============================================================

class Variable(str, Enum):
    PRESSURE = "pressure"
    TEMPERATURE = "temperature"
    SALINITY = "salinity"


class MeasurementMode(str, Enum):
    RAW = "raw"
    ADJUSTED = "adjusted"


class QCPolicy(str, Enum):
    GOOD = "good"
    ALL = "all"


class Operation(str, Enum):
    SELECT = "select"
    AVERAGE = "average"
    MINIMUM = "minimum"
    MAXIMUM = "maximum"
    PROFILE = "profile"
    COMPARE = "compare"


# ============================================================
# FILTERS
# ============================================================

class SpatialFilter(BaseModel):
    latitude_min: Optional[float] = Field(
        default=None,
        ge=-90.0,
        le=90.0
    )

    latitude_max: Optional[float] = Field(
        default=None,
        ge=-90.0,
        le=90.0
    )

    longitude_min: Optional[float] = Field(
        default=None,
        ge=-180.0,
        le=180.0
    )

    longitude_max: Optional[float] = Field(
        default=None,
        ge=-180.0,
        le=180.0
    )

    @model_validator(mode="after")
    def validate_ranges(self):
        if (
            self.latitude_min is not None
            and self.latitude_max is not None
            and self.latitude_min > self.latitude_max
        ):
            raise ValueError(
                "latitude_min cannot be greater than latitude_max"
            )

        if (
            self.longitude_min is not None
            and self.longitude_max is not None
            and self.longitude_min > self.longitude_max
        ):
            raise ValueError(
                "longitude_min cannot be greater than longitude_max"
            )

        return self


class TemporalFilter(BaseModel):
    start: Optional[str] = None
    end: Optional[str] = None


class PressureFilter(BaseModel):
    min_pressure: Optional[float] = Field(
        default=None,
        ge=0.0
    )

    max_pressure: Optional[float] = Field(
        default=None,
        ge=0.0
    )

    unit: str = "dbar"

    @model_validator(mode="after")
    def validate_range(self):
        if (
            self.min_pressure is not None
            and self.max_pressure is not None
            and self.min_pressure > self.max_pressure
        ):
            raise ValueError(
                "min_pressure cannot be greater than max_pressure"
            )

        if self.unit.lower() != "dbar":
            raise ValueError(
                "MERIS currently supports pressure in dbar"
            )

        return self


class PlatformFilter(BaseModel):
    platform_number: Optional[str] = None


class QueryFilters(BaseModel):
    spatial: SpatialFilter = Field(
        default_factory=SpatialFilter
    )

    temporal: TemporalFilter = Field(
        default_factory=TemporalFilter
    )

    pressure: PressureFilter = Field(
        default_factory=PressureFilter
    )

    platform: PlatformFilter = Field(
        default_factory=PlatformFilter
    )


# ============================================================
# VISUALIZATION
# ============================================================

class VisualizationType(str, Enum):
    NONE = "none"
    MAP = "map"
    PROFILE = "profile"
    TIME_SERIES = "time_series"
    COMPARISON = "comparison"
    TABLE = "table"


class VisualizationRequest(BaseModel):
    type: VisualizationType = VisualizationType.NONE


# ============================================================
# MERIS QUERY
# ============================================================

class MERISQuery(BaseModel):
    variables: list[Variable]

    filters: QueryFilters = Field(
        default_factory=QueryFilters
    )

    measurement_mode: MeasurementMode = (
        MeasurementMode.RAW
    )

    qc_policy: QCPolicy = (
        QCPolicy.GOOD
    )

    operation: Operation = (
        Operation.SELECT
    )

    visualization: VisualizationRequest = Field(
        default_factory=VisualizationRequest
    )

    @model_validator(mode="after")
    def validate_query(self):

        if not self.variables:
            raise ValueError(
                "At least one scientific variable is required"
            )

        if (
            self.operation
            in {
                Operation.AVERAGE,
                Operation.MINIMUM,
                Operation.MAXIMUM
            }
            and len(self.variables) != 1
        ):
            raise ValueError(
                "Aggregation operations currently require exactly one variable"
            )

        if (
            self.operation == Operation.PROFILE
            and len(self.variables) != 1
        ):
            raise ValueError(
                "Profile operation currently requires exactly one variable"
            )

        return self