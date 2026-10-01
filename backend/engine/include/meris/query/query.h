#pragma once

#include <vector>

#include "meris/query/enums.h"
#include "meris/query/filter.h"
#include "meris/query/operation.h"

namespace meris::query {

/**
 * Complete structured scientific query understood by MERIS.
 *
 * A Query combines:
 *
 *   1. Variables
 *   2. Scientific filters
 *   3. Measurement mode
 *   4. Quality-control policy
 *   5. Scientific operation
 *
 * The AI layer will eventually produce a representation
 * that can be converted into this structure.
 *
 * The validator will verify it before execution.
 */
struct Query {

    /**
     * Variables requested by the user.
     *
     * Examples:
     *
     *   { TEMPERATURE }
     *   { TEMPERATURE, SALINITY }
     */
    std::vector<Variable> variables;

    /**
     * Spatial, temporal, pressure and platform constraints.
     */
    Filter filters;

    /**
     * Raw or ARGO-adjusted measurements.
     */
    MeasurementMode measurement_mode = MeasurementMode::RAW;

    /**
     * Quality-control policy.
     */
    QCPolicy qc_policy = QCPolicy::GOOD;

    /**
     * Scientific operation to execute.
     */
    OperationSpec operation;
};

} // namespace meris::query