#include <iostream>

#include "meris/query/enums.h"

int main() {

    using namespace meris::query;

    std::cout << "Variable: "
              << to_string(Variable::TEMPERATURE)
              << '\n';

    std::cout << "Measurement mode: "
              << to_string(MeasurementMode::ADJUSTED)
              << '\n';

    std::cout << "QC policy: "
              << to_string(QCPolicy::GOOD)
              << '\n';

    std::cout << "Operation: "
              << to_string(Operation::AVERAGE)
              << '\n';

    return 0;
}