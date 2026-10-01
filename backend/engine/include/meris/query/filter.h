#pragma once

#include <optional>
#include <string>

namespace meris::query {

/**
 * Geographic bounding-box filter.
 *
 * Latitude:
 *   -90 to +90 degrees
 *
 * Longitude:
 *   -180 to +180 degrees
 *
 * All bounds are inclusive.
 */
struct SpatialFilter {
    std::optional<double> latitude_min;
    std::optional<double> latitude_max;

    std::optional<double> longitude_min;
    std::optional<double> longitude_max;
};

/**
 * Temporal filter.
 *
 * MERIS uses UTC internally for scientific query execution.
 *
 * Expected timestamp format:
 *   2016-01-01T00:00:00Z
 */
struct TemporalFilter {
    std::optional<std::string> start;
    std::optional<std::string> end;
};

/**
 * Pressure filter.
 *
 * ARGO PRES is measured in decibars (dbar).
 *
 * Pressure and depth are intentionally kept separate.
 */
struct PressureFilter {
    std::optional<double> min_pressure;
    std::optional<double> max_pressure;

    std::string unit = "dbar";
};

/**
 * Platform filter.
 *
 * Allows a query to target a specific ARGO platform.
 */
struct PlatformFilter {
    std::optional<std::string> platform_number;
};

/**
 * Complete set of observation filters.
 */
struct Filter {
    SpatialFilter spatial;
    TemporalFilter temporal;
    PressureFilter pressure;
    PlatformFilter platform;
};

} // namespace meris::query