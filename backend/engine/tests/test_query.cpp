#include <iostream>

#include "meris/query/query.h"

int main() {

    using namespace meris::query;

    Query query;

    // Requested scientific variable.
    query.variables.push_back(Variable::TEMPERATURE);

    // Spatial constraints.
    query.filters.spatial.latitude_min = 5.0;
    query.filters.spatial.latitude_max = 25.0;

    query.filters.spatial.longitude_min = 50.0;
    query.filters.spatial.longitude_max = 80.0;

    // Pressure constraints.
    query.filters.pressure.min_pressure = 500.0;
    query.filters.pressure.max_pressure = 1000.0;

    // Platform constraint.
    query.filters.platform.platform_number = "1901517";

    // Scientific execution settings.
    query.measurement_mode = MeasurementMode::RAW;
    query.qc_policy = QCPolicy::GOOD;
    query.operation.operation = Operation::AVERAGE;

    std::cout << "MERIS Query test\n";

    std::cout << "Variable: "
              << to_string(query.variables[0])
              << '\n';

    std::cout << "Latitude: "
              << *query.filters.spatial.latitude_min
              << " to "
              << *query.filters.spatial.latitude_max
              << '\n';

    std::cout << "Longitude: "
              << *query.filters.spatial.longitude_min
              << " to "
              << *query.filters.spatial.longitude_max
              << '\n';

    std::cout << "Pressure: "
              << *query.filters.pressure.min_pressure
              << " to "
              << *query.filters.pressure.max_pressure
              << " "
              << query.filters.pressure.unit
              << '\n';

    std::cout << "Platform: "
              << *query.filters.platform.platform_number
              << '\n';

    std::cout << "Measurement mode: "
              << to_string(query.measurement_mode)
              << '\n';

    std::cout << "QC policy: "
              << to_string(query.qc_policy)
              << '\n';

    std::cout << "Operation: "
              << to_string(query.operation.operation)
              << '\n';

    return 0;
}