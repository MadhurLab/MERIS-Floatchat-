#include <iostream>

#include "meris/database/duckdb_adapter.h"
#include "meris/planning/query_planner.h"
#include "meris/query/query.h"

int main() {

    using namespace meris::query;

    Query query;

    query.variables = {
        Variable::TEMPERATURE
    };

    query.measurement_mode =
        MeasurementMode::RAW;

    query.qc_policy =
        QCPolicy::GOOD;

    query.operation.operation =
        Operation::AVERAGE;

    query.filters.pressure.min_pressure =
        500.0;

    query.filters.pressure.max_pressure =
        1000.0;

    auto plan =
        meris::planning::QueryPlanner::plan(query);

    std::cout
        << "MERIS QUERY EXECUTION TEST\n"
        << "==========================\n\n";

    std::cout
        << "Generated SQL:\n"
        << plan.sql
        << "\n\n";

    std::cout
        << "Parameters:\n";

    for (
        const auto& parameter :
        plan.parameters
    ) {

        if (
            parameter.type ==
            meris::planning::ParameterType::DOUBLE
        ) {

            std::cout
                << std::get<double>(
                    parameter.value
                )
                << "\n";

        } else {

            std::cout
                << std::get<std::string>(
                    parameter.value
                )
                << "\n";
        }
    }

    std::cout << "\n";

    meris::database::DuckDBAdapter adapter(
        "data/argo/meris.duckdb"
    );

    auto result =
        adapter.execute(plan);

    std::cout
        << "Execution:\n"
        << (result.success
            ? "SUCCESS"
            : "FAILED")
        << "\n\n";

    std::cout
        << "Message:\n"
        << result.message
        << "\n\n";

    std::cout
        << "Results:\n";

    for (
        const auto& value :
        result.values
    ) {

        std::cout
            << value.column_name
            << " = "
            << value.value
            << "\n";
    }

    std::cout
        << "\nProvenance:\n"
        << "Dataset: "
        << result.provenance.dataset_name
        << "\n"
        << "Version: "
        << result.provenance.dataset_version
        << "\n"
        << "Engine: "
        << result.provenance.execution_engine
        << "\n";

    return result.success ? 0 : 1;
}