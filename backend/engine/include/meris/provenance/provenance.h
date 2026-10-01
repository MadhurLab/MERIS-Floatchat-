#pragma once

#include <string>

namespace meris::provenance {

struct Provenance {
    std::string dataset_name;
    std::string dataset_version;

    std::string source;

    std::string query;

    std::string qc_policy;
    std::string measurement_mode;

    std::string source_file;

    std::string execution_engine;
};

}