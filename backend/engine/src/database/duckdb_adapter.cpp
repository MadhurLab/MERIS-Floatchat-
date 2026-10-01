#include "meris/database/duckdb_adapter.h"

#include "duckdb.h"

namespace meris::database {

DuckDBAdapter::DuckDBAdapter(
    const std::string& database_path
)
    : database_path_(database_path) {
}

meris::result::Result DuckDBAdapter::execute(
    const meris::planning::QueryPlan& plan
) {
    meris::result::Result meris_result;

    meris_result.provenance.dataset_name =
        "ARGO Development Dataset";

    meris_result.provenance.dataset_version =
        "development-v1";

    meris_result.provenance.source =
        "ARGO";

    meris_result.provenance.query =
        plan.sql;

    meris_result.provenance.qc_policy =
        "GOOD";

    meris_result.provenance.measurement_mode =
        "RAW";

    meris_result.provenance.source_file =
        "ARGO NetCDF profiles";

    meris_result.provenance.execution_engine =
        "DuckDB";

    duckdb_database database = nullptr;
    duckdb_connection connection = nullptr;

    duckdb_state state =
        duckdb_open(
            database_path_.c_str(),
            &database
        );

    if (state == DuckDBError) {
        meris_result.message =
            "Failed to open DuckDB database.";

        return meris_result;
    }

    state =
        duckdb_connect(
            database,
            &connection
        );

    if (state == DuckDBError) {

        duckdb_close(&database);

        meris_result.message =
            "Failed to connect to DuckDB database.";

        return meris_result;
    }

    duckdb_prepared_statement prepared = nullptr;

    state =
        duckdb_prepare(
            connection,
            plan.sql.c_str(),
            &prepared
        );

    if (state == DuckDBError) {

        const char* error =
            duckdb_prepare_error(prepared);

        meris_result.message =
            error != nullptr
                ? error
                : "Failed to prepare DuckDB query.";

        duckdb_destroy_prepare(&prepared);
        duckdb_disconnect(&connection);
        duckdb_close(&database);

        return meris_result;
    }

    for (
        idx_t i = 0;
        i < plan.parameters.size();
        ++i
    ) {

        const auto& parameter =
            plan.parameters[i];

        const idx_t parameter_index =
            i + 1;

        if (
            parameter.type ==
            meris::planning::ParameterType::DOUBLE
        ) {

            double value =
                std::get<double>(
                    parameter.value
                );

            state =
                duckdb_bind_double(
                    prepared,
                    parameter_index,
                    value
                );

        } else if (
            parameter.type ==
            meris::planning::ParameterType::STRING
        ) {

            const auto& value =
                std::get<std::string>(
                    parameter.value
                );

            state =
                duckdb_bind_varchar(
                    prepared,
                    parameter_index,
                    value.c_str()
                );
        }

        if (state == DuckDBError) {

            meris_result.message =
                "Failed to bind DuckDB parameter.";

            duckdb_destroy_prepare(&prepared);
            duckdb_disconnect(&connection);
            duckdb_close(&database);

            return meris_result;
        }
    }

    duckdb_result result;

    state =
        duckdb_execute_prepared(
            prepared,
            &result
        );

    if (state == DuckDBError) {

        const char* error =
            duckdb_result_error(&result);

        meris_result.message =
            error != nullptr
                ? error
                : "DuckDB query execution failed.";

        duckdb_destroy_result(&result);
        duckdb_destroy_prepare(&prepared);
        duckdb_disconnect(&connection);
        duckdb_close(&database);

        return meris_result;
    }

    idx_t column_count =
        duckdb_column_count(&result);

    idx_t row_count =
        duckdb_row_count(&result);

    for (
        idx_t column = 0;
        column < column_count;
        ++column
    ) {

        const char* column_name =
            duckdb_column_name(
                &result,
                column
            );

        if (column_name == nullptr) {
            continue;
        }

        for (
            idx_t row = 0;
            row < row_count;
            ++row
        ) {

            char* value =
                duckdb_value_varchar(
                    &result,
                    column,
                    row
                );

            if (value != nullptr) {

                meris_result.values.push_back({
                    column_name,
                    value
                });

                duckdb_free(value);
            }
        }
    }

    duckdb_destroy_result(&result);
    duckdb_destroy_prepare(&prepared);
    duckdb_disconnect(&connection);
    duckdb_close(&database);

    meris_result.success = true;

    meris_result.message =
        "Query executed successfully.";

    return meris_result;
}

}