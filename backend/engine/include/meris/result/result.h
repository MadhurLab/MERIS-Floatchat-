#pragma once

#include <string>
#include <vector>

#include "meris/provenance/provenance.h"

namespace meris::result {

struct ResultValue {
    std::string column_name;
    std::string value;
};

struct Result {
    bool success = false;

    std::string message;

    std::vector<ResultValue> values;

    meris::provenance::Provenance provenance;
};

}