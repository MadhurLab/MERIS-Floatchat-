#pragma once

#include <string>
#include <vector>

#include "meris/query/query.h"

namespace meris::validation {

/**
 * Represents one validation error.
 *
 * A query may contain multiple errors, so the validator
 * returns a collection rather than stopping at the first
 * problem.
 */
struct ValidationError {
    std::string field;
    std::string message;
};

/**
 * Result returned by the MERIS query validator.
 */
struct ValidationResult {
    bool valid;
    std::vector<ValidationError> errors;
};

/**
 * Validates a complete MERIS scientific query.
 *
 * The validator checks structural and scientific constraints
 * before the query is allowed to reach the execution layer.
 */
class Validator {
public:

    /**
     * Validate a MERIS query.
     */
    static ValidationResult validate(
        const meris::query::Query& query
    );
};

} // namespace meris::validation