#include <iostream>

#include "meris/provenance/provenance.h"

int main() {

    using namespace meris::provenance;

    Provenance provenance;

    provenance.dataset_name =
        "ARGO Development Dataset";

    provenance.dataset_version =
        "development-v1";

    provenance.source =
        "ARGO";

    provenance.query =
        "SELECT AVG(temperature) "
        "FROM argo_measurements "
        "WHERE pressure BETWEEN 500 AND 1000";

    provenance.qc_policy =
        "GOOD";

    provenance.measurement_mode =
        "RAW";

    provenance.source_file =
        "ARGO NetCDF profiles";

    provenance.execution_engine =
        "DuckDB";

    std::cout
        << "========================================\n";

    std::cout
        << "MERIS PROVENANCE TEST\n";

    std::cout
        << "========================================\n";

    std::cout
        << "Dataset: "
        << provenance.dataset_name
        << "\n";

    std::cout
        << "Version: "
        << provenance.dataset_version
        << "\n";

    std::cout
        << "Source: "
        << provenance.source
        << "\n";

    std::cout
        << "Query: "
        << provenance.query
        << "\n";

    std::cout
        << "QC Policy: "
        << provenance.qc_policy
        << "\n";

    std::cout
        << "Measurement Mode: "
        << provenance.measurement_mode
        << "\n";

    std::cout
        << "Source File: "
        << provenance.source_file
        << "\n";

    std::cout
        << "Execution Engine: "
        << provenance.execution_engine
        << "\n";

    return 0;
}