#pragma once

#include <string>

#include "meris/planning/query_plan.h"

namespace meris::database {

struct ExecutionResult {
    bool success;
    std::string message;
};

class DuckDBAdapter {
public:
    explicit DuckDBAdapter(
        const std::string& database_path
    );

    ExecutionResult execute(
        const meris::planning::QueryPlan& plan
    );

private:
    std::string database_path_;
};

}