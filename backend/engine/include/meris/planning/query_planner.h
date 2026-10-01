#pragma once

#include "meris/planning/query_plan.h"
#include "meris/query/query.h"

namespace meris::planning {

class QueryPlanner {
public:
    static QueryPlan plan(
        const meris::query::Query& query
    );
};

}