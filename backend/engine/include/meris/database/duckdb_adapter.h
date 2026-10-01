#pragma once

#include <string>

#include "meris/planning/query_plan.h"
#include "meris/result/result.h"

namespace meris::database {

class DuckDBAdapter {
public:
    explicit DuckDBAdapter(
        const std::string& database_path
    );

    meris::result::Result execute(
        const meris::planning::QueryPlan& plan
    );

private:
    std::string database_path_;
};

}