#include <iostream>

#include "meris/query/operation.h"

int main() {

    using namespace meris::query;

    OperationSpec operation;

    operation.operation = Operation::AVERAGE;

    std::cout << "MERIS operation test\n";

    std::cout << "Operation: "
              << to_string(operation.operation)
              << '\n';

    return 0;
}