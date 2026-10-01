#pragma once

#include "meris/query/enums.h"

namespace meris::query {

/**
 * Describes the scientific operation that MERIS
 * should perform after applying the query filters.
 *
 * Examples:
 *
 *   SELECT
 *   "Show the observations."
 *
 *   AVERAGE
 *   "What is the average temperature?"
 *
 *   MINIMUM
 *   "What was the minimum salinity?"
 *
 *   MAXIMUM
 *   "What was the maximum temperature?"
 *
 *   PROFILE
 *   "Show the temperature profile for float 1901517."
 *
 *   COMPARE
 *   "Compare temperature between two regions."
 */
struct OperationSpec {
    Operation operation = Operation::SELECT;
};

} // namespace meris::query