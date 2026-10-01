#include "meris/validation/validator.h"

namespace meris::validation {

ValidationResult Validator::validate(
    const meris::query::Query& query
) {
    ValidationResult result{
        true,
        {}
    };

    /*
     * ---------------------------------------------------------
     * Variable validation
     * ---------------------------------------------------------
     */

    if (query.variables.empty()) {
        result.valid = false;

        result.errors.push_back({
            "variables",
            "At least one scientific variable must be specified."
        });
    }

    /*
     * ---------------------------------------------------------
     * Spatial validation
     * ---------------------------------------------------------
     */

    const auto& spatial = query.filters.spatial;

    if (spatial.latitude_min.has_value()) {

        if (*spatial.latitude_min < -90.0 ||
            *spatial.latitude_min > 90.0) {

            result.valid = false;

            result.errors.push_back({
                "spatial.latitude_min",
                "Latitude must be between -90 and 90 degrees."
            });
        }
    }

    if (spatial.latitude_max.has_value()) {

        if (*spatial.latitude_max < -90.0 ||
            *spatial.latitude_max > 90.0) {

            result.valid = false;

            result.errors.push_back({
                "spatial.latitude_max",
                "Latitude must be between -90 and 90 degrees."
            });
        }
    }

    if (spatial.latitude_min.has_value() &&
        spatial.latitude_max.has_value()) {

        if (*spatial.latitude_min >
            *spatial.latitude_max) {

            result.valid = false;

            result.errors.push_back({
                "spatial",
                "Minimum latitude cannot be greater than maximum latitude."
            });
        }
    }

    /*
     * ---------------------------------------------------------
     * Longitude validation
     * ---------------------------------------------------------
     */

    if (spatial.longitude_min.has_value()) {

        if (*spatial.longitude_min < -180.0 ||
            *spatial.longitude_min > 180.0) {

            result.valid = false;

            result.errors.push_back({
                "spatial.longitude_min",
                "Longitude must be between -180 and 180 degrees."
            });
        }
    }

    if (spatial.longitude_max.has_value()) {

        if (*spatial.longitude_max < -180.0 ||
            *spatial.longitude_max > 180.0) {

            result.valid = false;

            result.errors.push_back({
                "spatial.longitude_max",
                "Longitude must be between -180 and 180 degrees."
            });
        }
    }

    if (spatial.longitude_min.has_value() &&
        spatial.longitude_max.has_value()) {

        if (*spatial.longitude_min >
            *spatial.longitude_max) {

            result.valid = false;

            result.errors.push_back({
                "spatial",
                "Minimum longitude cannot be greater than maximum longitude."
            });
        }
    }

    /*
     * ---------------------------------------------------------
     * Pressure validation
     * ---------------------------------------------------------
     */

    const auto& pressure = query.filters.pressure;

    if (pressure.min_pressure.has_value()) {

        if (*pressure.min_pressure < 0.0) {

            result.valid = false;

            result.errors.push_back({
                "pressure.min_pressure",
                "Pressure cannot be negative."
            });
        }
    }

    if (pressure.max_pressure.has_value()) {

        if (*pressure.max_pressure < 0.0) {

            result.valid = false;

            result.errors.push_back({
                "pressure.max_pressure",
                "Pressure cannot be negative."
            });
        }
    }

    if (pressure.min_pressure.has_value() &&
        pressure.max_pressure.has_value()) {

        if (*pressure.min_pressure >
            *pressure.max_pressure) {

            result.valid = false;

            result.errors.push_back({
                "pressure",
                "Minimum pressure cannot be greater than maximum pressure."
            });
        }
    }

    /*
     * ---------------------------------------------------------
     * Operation validation
     * ---------------------------------------------------------
     *
     * The enum itself guarantees that the operation is one
     * of the supported C++ values, so the initial validator
     * only needs to enforce variable presence.
     */

    /*
     * ---------------------------------------------------------
     * Return validation result
     * ---------------------------------------------------------
     */

    return result;
}

} // namespace meris::validation