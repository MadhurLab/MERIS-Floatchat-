#include <iostream>

#include "meris/result/result.h"

int main() {

    using namespace meris::result;

    Result result;

    result.success = true;

    result.message =
        "Scientific query executed successfully.";

    result.values.push_back({
        "average_temperature",
        "10.297899"
    });

    std::cout
        << "========================================\n";

    std::cout
        << "MERIS RESULT MODEL TEST\n";

    std::cout
        << "========================================\n";

    std::cout
        << "Success: "
        << (result.success ? "YES" : "NO")
        << "\n";

    std::cout
        << "Message: "
        << result.message
        << "\n";

    std::cout
        << "\nValues:\n";

    for (const auto& value : result.values) {

        std::cout
            << "  "
            << value.column_name
            << " = "
            << value.value
            << "\n";
    }

    return 0;
}