#include <iostream>

#include "duckdb.h"

int main() {
    duckdb_database database = nullptr;
    duckdb_connection connection = nullptr;

    duckdb_state state =
        duckdb_open(
            "data/argo/meris.duckdb",
            &database
        );

    if (state == DuckDBError) {
        std::cerr << "Failed to open DuckDB database.\n";
        return 1;
    }

    state =
        duckdb_connect(
            database,
            &connection
        );

    if (state == DuckDBError) {
        std::cerr << "Failed to connect to DuckDB database.\n";
        duckdb_close(&database);
        return 1;
    }

    std::cout
        << "DuckDB native connection: SUCCESS\n";

    duckdb_disconnect(&connection);
    duckdb_close(&database);

    return 0;
}