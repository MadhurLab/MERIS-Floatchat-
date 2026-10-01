#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>

#include <nlohmann/json.hpp>

#include "meris/database/duckdb_adapter.h"
#include "meris/planning/query_planner.h"
#include "meris/query/query.h"
#include "meris/validation/validator.h"

using json = nlohmann::json;

namespace {

meris::query::Variable parse_variable(
    const std::string& value
) {
    if (value == "pressure") {
        return meris::query::Variable::PRESSURE;
    }

    if (value == "temperature") {
        return meris::query::Variable::TEMPERATURE;
    }

    if (value == "salinity") {
        return meris::query::Variable::SALINITY;
    }

    throw std::runtime_error(
        "Unsupported variable: " + value
    );
}

meris::query::Operation parse_operation(
    const std::string& value
) {
    if (value == "select") {
        return meris::query::Operation::SELECT;
    }

    if (value == "average") {
        return meris::query::Operation::AVERAGE;
    }

    if (value == "minimum") {
        return meris::query::Operation::MINIMUM;
    }

    if (value == "maximum") {
        return meris::query::Operation::MAXIMUM;
    }

    if (value == "profile") {
        return meris::query::Operation::PROFILE;
    }

    if (value == "compare") {
        return meris::query::Operation::COMPARE;
    }

    throw std::runtime_error(
        "Unsupported operation: " + value
    );
}

meris::query::MeasurementMode parse_measurement_mode(
    const std::string& value
) {
    if (value == "raw") {
        return meris::query::MeasurementMode::RAW;
    }

    if (value == "adjusted") {
        return meris::query::MeasurementMode::ADJUSTED;
    }

    throw std::runtime_error(
        "Unsupported measurement mode: " + value
    );
}

meris::query::QCPolicy parse_qc_policy(
    const std::string& value
) {
    if (value == "good") {
        return meris::query::QCPolicy::GOOD;
    }

    if (value == "all") {
        return meris::query::QCPolicy::ALL;
    }

    throw std::runtime_error(
        "Unsupported QC policy: " + value
    );
}

void parse_optional_double(
    const json& object,
    const char* key,
    std::optional<double>& destination
) {
    if (
        object.contains(key) &&
        !object[key].is_null()
    ) {
        destination = object[key].get<double>();
    }
}

meris::query::Query parse_query(
    const json& input
) {
    meris::query::Query query;

    if (
        !input.contains("variables") ||
        !input["variables"].is_array()
    ) {
        throw std::runtime_error(
            "Query must contain a variables array."
        );
    }

    for (const auto& variable : input["variables"]) {
        query.variables.push_back(
            parse_variable(
                variable.get<std::string>()
            )
        );
    }

    query.measurement_mode =
        parse_measurement_mode(
            input.value(
                "measurement_mode",
                "raw"
            )
        );

    query.qc_policy =
        parse_qc_policy(
            input.value(
                "qc_policy",
                "good"
            )
        );

    query.operation.operation =
        parse_operation(
            input.value(
                "operation",
                "select"
            )
        );

    const auto& filters =
        input.at("filters");

    if (filters.contains("spatial")) {

        const auto& spatial =
            filters["spatial"];

        parse_optional_double(
            spatial,
            "latitude_min",
            query.filters.spatial.latitude_min
        );

        parse_optional_double(
            spatial,
            "latitude_max",
            query.filters.spatial.latitude_max
        );

        parse_optional_double(
            spatial,
            "longitude_min",
            query.filters.spatial.longitude_min
        );

        parse_optional_double(
            spatial,
            "longitude_max",
            query.filters.spatial.longitude_max
        );
    }

    if (filters.contains("pressure")) {

        const auto& pressure =
            filters["pressure"];

        parse_optional_double(
            pressure,
            "min_pressure",
            query.filters.pressure.min_pressure
        );

        parse_optional_double(
            pressure,
            "max_pressure",
            query.filters.pressure.max_pressure
        );

        query.filters.pressure.unit =
            pressure.value(
                "unit",
                "dbar"
            );
    }

    if (filters.contains("platform")) {

        const auto& platform =
            filters["platform"];

        if (
            platform.contains("platform_number") &&
            !platform["platform_number"].is_null()
        ) {
            query.filters.platform.platform_number =
                platform["platform_number"]
                    .get<std::string>();
        }
    }

    return query;
}

json result_to_json(
    const meris::result::Result& result
) {
    json output;

    output["success"] =
        result.success;

    output["message"] =
        result.message;

    output["values"] =
        json::array();

    for (const auto& value : result.values) {

        output["values"].push_back({
            {"column", value.column_name},
            {"value", value.value}
        });
    }

    output["provenance"] = {
        {"dataset_name",
         result.provenance.dataset_name},

        {"dataset_version",
         result.provenance.dataset_version},

        {"source",
         result.provenance.source},

        {"query",
         result.provenance.query},

        {"qc_policy",
         result.provenance.qc_policy},

        {"measurement_mode",
         result.provenance.measurement_mode},

        {"source_file",
         result.provenance.source_file},

        {"execution_engine",
         result.provenance.execution_engine}
    };

    return output;
}

json validation_to_json(
    const meris::validation::ValidationResult& validation
) {
    json output;

    output["valid"] =
        validation.valid;

    output["errors"] =
        json::array();

    for (const auto& error : validation.errors) {

        output["errors"].push_back({
            {"field", error.field},
            {"message", error.message}
        });
    }

    return output;
}

}

int main(int argc, char* argv[]) {

    json response;

    try {

        if (argc != 3) {

            throw std::runtime_error(
                "Usage: meris_json_bridge "
                "<query.json> <database.duckdb>"
            );
        }

        const std::string query_path =
            argv[1];

        const std::string database_path =
            argv[2];

        std::ifstream input_file(
            query_path
        );

        if (!input_file) {

            throw std::runtime_error(
                "Failed to open query file: " +
                query_path
            );
        }

        json input =
            json::parse(input_file);

        auto query =
            parse_query(input);

        auto validation =
            meris::validation::Validator::validate(
                query
            );

        if (!validation.valid) {

            response["success"] =
                false;

            response["stage"] =
                "validation";

            response["validation"] =
                validation_to_json(
                    validation
                );

            std::cout
                << response.dump(2)
                << std::endl;

            return 2;
        }

        auto plan =
            meris::planning::QueryPlanner::plan(
                query
            );

        meris::database::DuckDBAdapter adapter(
            database_path
        );

        auto result =
            adapter.execute(plan);

        response =
            result_to_json(result);

        response["stage"] =
            "execution";

        response["query_plan"] = {
            {"sql", plan.sql},
            {"parameter_count",
             plan.parameters.size()}
        };

        std::cout
            << response.dump(2)
            << std::endl;

        return result.success ? 0 : 3;

    } catch (const std::exception& error) {

        response["success"] =
            false;

        response["stage"] =
            "bridge";

        response["error"] =
            error.what();

        std::cout
            << response.dump(2)
            << std::endl;

        return 1;
    }
}