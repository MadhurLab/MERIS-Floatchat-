#pragma once

#include <string>

namespace meris::query {

/**
 * Scientific variables supported by MERIS.
 *
 * These names correspond to variables represented
 * in the ARGO analytical data model.
 */
enum class Variable {
    PRESSURE,
    TEMPERATURE,
    SALINITY
};

/**
 * Determines which measurement representation
 * should be queried.
 *
 * RAW      -> original reported measurement
 * ADJUSTED -> ARGO adjusted measurement
 */
enum class MeasurementMode {
    RAW,
    ADJUSTED
};

/**
 * Quality-control policy applied to observations.
 *
 * GOOD -> use observations passing the MERIS good-data policy
 * ALL  -> do not apply a QC restriction
 */
enum class QCPolicy {
    GOOD,
    ALL
};

/**
 * Scientific operation requested by a query.
 */
enum class Operation {
    SELECT,
    AVERAGE,
    MINIMUM,
    MAXIMUM,
    PROFILE,
    COMPARE
};

/**
 * Convert Variable to a stable string representation.
 */
inline std::string to_string(Variable variable) {
    switch (variable) {
        case Variable::PRESSURE:
            return "pressure";

        case Variable::TEMPERATURE:
            return "temperature";

        case Variable::SALINITY:
            return "salinity";
    }

    return "unknown";
}

/**
 * Convert MeasurementMode to a stable string representation.
 */
inline std::string to_string(MeasurementMode mode) {
    switch (mode) {
        case MeasurementMode::RAW:
            return "raw";

        case MeasurementMode::ADJUSTED:
            return "adjusted";
    }

    return "unknown";
}

/**
 * Convert QCPolicy to a stable string representation.
 */
inline std::string to_string(QCPolicy policy) {
    switch (policy) {
        case QCPolicy::GOOD:
            return "good";

        case QCPolicy::ALL:
            return "all";
    }

    return "unknown";
}

/**
 * Convert Operation to a stable string representation.
 */
inline std::string to_string(Operation operation) {
    switch (operation) {
        case Operation::SELECT:
            return "select";

        case Operation::AVERAGE:
            return "average";

        case Operation::MINIMUM:
            return "minimum";

        case Operation::MAXIMUM:
            return "maximum";

        case Operation::PROFILE:
            return "profile";

        case Operation::COMPARE:
            return "compare";
    }

    return "unknown";
}

} // namespace meris::query