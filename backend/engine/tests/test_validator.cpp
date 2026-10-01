#include <iostream>

#include "meris/validation/validator.h"

void print_result(
    const meris::validation::ValidationResult& result
) {
    if (result.valid) {
        std::cout << "VALID\n";
        return;
    }

    std::cout << "INVALID\n";

    for (const auto& error : result.errors) {
        std::cout
            << "  ["
            << error.field
            << "] "
            << error.message
            << '\n';
    }
}

int main() {

    using namespace meris::query;
    using namespace meris::validation;

    /*
     * ---------------------------------------------------------
     * TEST 1 — VALID QUERY
     * ---------------------------------------------------------
     */

    Query valid_query;

    valid_query.variables.push_back(
        Variable::TEMPERATURE
    );

    valid_query.filters.spatial.latitude_min = 5.0;
    valid_query.filters.spatial.latitude_max = 25.0;

    valid_query.filters.spatial.longitude_min = 50.0;
    valid_query.filters.spatial.longitude_max = 80.0;

    valid_query.filters.pressure.min_pressure = 500.0;
    valid_query.filters.pressure.max_pressure = 1000.0;

    valid_query.filters.platform.platform_number = "1901517";

    valid_query.operation.operation =
        Operation::AVERAGE;

    std::cout << "========================================\n";
    std::cout << "TEST 1 — VALID QUERY\n";
    std::cout << "========================================\n";

    auto valid_result =
        Validator::validate(valid_query);

    print_result(valid_result);

    /*
     * ---------------------------------------------------------
     * TEST 2 — INVALID LATITUDE
     * ---------------------------------------------------------
     */

    Query invalid_latitude;

    invalid_latitude.variables.push_back(
        Variable::TEMPERATURE
    );

    invalid_latitude.filters.spatial.latitude_max =
        120.0;

    std::cout << "\n========================================\n";
    std::cout << "TEST 2 — INVALID LATITUDE\n";
    std::cout << "========================================\n";

    auto latitude_result =
        Validator::validate(invalid_latitude);

    print_result(latitude_result);

    /*
     * ---------------------------------------------------------
     * TEST 3 — INVALID PRESSURE RANGE
     * ---------------------------------------------------------
     */

    Query invalid_pressure;

    invalid_pressure.variables.push_back(
        Variable::SALINITY
    );

    invalid_pressure.filters.pressure.min_pressure =
        1000.0;

    invalid_pressure.filters.pressure.max_pressure =
        500.0;

    std::cout << "\n========================================\n";
    std::cout << "TEST 3 — INVALID PRESSURE RANGE\n";
    std::cout << "========================================\n";

    auto pressure_result =
        Validator::validate(invalid_pressure);

    print_result(pressure_result);

    /*
     * ---------------------------------------------------------
     * TEST 4 — MISSING VARIABLE
     * ---------------------------------------------------------
     */

    Query missing_variable;

    missing_variable.operation.operation =
        Operation::AVERAGE;

    std::cout << "\n========================================\n";
    std::cout << "TEST 4 — MISSING VARIABLE\n";
    std::cout << "========================================\n";

    auto variable_result =
        Validator::validate(missing_variable);

    print_result(variable_result);

    return 0;
}