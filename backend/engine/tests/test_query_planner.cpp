#include <iostream>

#include "meris/planning/query_planner.h"

int main() {

    using namespace meris::query;
    using namespace meris::planning;

    Query query;

    query.variables.push_back(
        Variable::TEMPERATURE
    );

    query.filters.spatial.latitude_min = 5.0;
    query.filters.spatial.latitude_max = 25.0;

    query.filters.spatial.longitude_min = 50.0;
    query.filters.spatial.longitude_max = 80.0;

    query.filters.pressure.min_pressure = 500.0;
    query.filters.pressure.max_pressure = 1000.0;

    query.filters.platform.platform_number =
        "1901517";

    query.operation.operation =
        Operation::AVERAGE;

    QueryPlan plan =
        QueryPlanner::plan(query);

    std::cout
        << "========================================\n";

    std::cout
        << "MERIS QUERY PLANNER TEST\n";

    std::cout
        << "========================================\n";

    std::cout
        << "\nGenerated SQL:\n";

    std::cout
        << plan.sql
        << "\n";

    std::cout
        << "\nParameters:\n";

    for (const auto& parameter : plan.parameters) {

        std::cout
            << "  "
            << parameter
            << "\n";
    }

    return 0;
}