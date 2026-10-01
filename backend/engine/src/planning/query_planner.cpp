#include "meris/planning/query_planner.h"

#include <stdexcept>
#include <string>

namespace meris::planning {

QueryPlan QueryPlanner::plan(
    const meris::query::Query& query
) {
    QueryPlan plan;

    if (query.variables.empty()) {
        throw std::runtime_error(
            "Query must contain at least one variable."
        );
    }

    const auto variable = query.variables.front();

    std::string column;

    switch (variable) {
        case meris::query::Variable::PRESSURE:
            column = "pressure";
            break;

        case meris::query::Variable::TEMPERATURE:
            column = "temperature";
            break;

        case meris::query::Variable::SALINITY:
            column = "salinity";
            break;
    }

    if (query.operation.operation ==
        meris::query::Operation::AVERAGE) {

        plan.sql =
            "SELECT "
            "AVG(" + column + ") AS average_" + column + ", "
            "COUNT(" + column + ") AS observation_count "
            "FROM argo_measurements "
            "WHERE " + column + " IS NOT NULL";

    } else {

        plan.sql =
            "SELECT " + column +
            " FROM argo_measurements "
            "WHERE " + column + " IS NOT NULL";
    }

    const auto& pressure = query.filters.pressure;

    if (pressure.min_pressure.has_value()) {
        plan.sql += " AND pressure >= ?";
        plan.parameters.push_back({
            ParameterType::DOUBLE,
            pressure.min_pressure.value()
        });
    }

    if (pressure.max_pressure.has_value()) {
        plan.sql += " AND pressure <= ?";
        plan.parameters.push_back({
            ParameterType::DOUBLE,
            pressure.max_pressure.value()
        });
    }

    const auto& spatial = query.filters.spatial;

    if (spatial.latitude_min.has_value()) {
        plan.sql += " AND latitude >= ?";
        plan.parameters.push_back({
            ParameterType::DOUBLE,
            spatial.latitude_min.value()
        });
    }

    if (spatial.latitude_max.has_value()) {
        plan.sql += " AND latitude <= ?";
        plan.parameters.push_back({
            ParameterType::DOUBLE,
            spatial.latitude_max.value()
        });
    }

    if (spatial.longitude_min.has_value()) {
        plan.sql += " AND longitude >= ?";
        plan.parameters.push_back({
            ParameterType::DOUBLE,
            spatial.longitude_min.value()
        });
    }

    if (spatial.longitude_max.has_value()) {
        plan.sql += " AND longitude <= ?";
        plan.parameters.push_back({
            ParameterType::DOUBLE,
            spatial.longitude_max.value()
        });
    }

    if (query.filters.platform.platform_number.has_value()) {
        plan.sql += " AND platform_number = ?";
        plan.parameters.push_back({
            ParameterType::STRING,
            query.filters.platform.platform_number.value()
        });
    }

    return plan;
}

}