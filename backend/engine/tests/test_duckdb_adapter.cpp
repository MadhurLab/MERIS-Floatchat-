#include <iostream>

#include "meris/database/duckdb_adapter.h"

int main() {

    using namespace meris::database;
    using namespace meris::planning;

    QueryPlan plan;

    plan.sql =
        "SELECT AVG(temperature) AS average_temperature "
        "FROM argo_measurements "
        "WHERE pressure BETWEEN 500 AND 1000";

    DuckDBAdapter adapter(
        "data/argo/meris.duckdb"
    );

    meris::result::Result result =
        adapter.execute(plan);

    std::cout
        << "========================================\n";

    std::cout
        << "MERIS DUCKDB → RESULT TEST\n";

    std::cout
        << "========================================\n";

    std::cout
        << "Success: "
        << (result.success ? "YES" : "NO")
        << "\n";

    std::cout
        << "Message: "
        << result.message
        << "\n";

    std::cout
        << "\nReturned values:\n";

    for (const auto& value : result.values) {

        std::cout
            << "  "
            << value.column_name
            << " = "
            << value.value
            << "\n";
    }

    return result.success ? 0 : 1;
}