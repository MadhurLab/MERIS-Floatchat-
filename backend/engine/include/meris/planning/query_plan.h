#pragma once

#include <string>
#include <variant>
#include <vector>

namespace meris::planning {

enum class ParameterType {
    DOUBLE,
    STRING
};

struct QueryParameter {
    ParameterType type;
    std::variant<double, std::string> value;
};

struct QueryPlan {
    std::string sql;
    std::vector<QueryParameter> parameters;
};

}