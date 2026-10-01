#include <iostream>

#include "meris/query/filter.h"

int main() {

    using namespace meris::query;

    Filter filter;

    filter.spatial.latitude_min = 5.0;
    filter.spatial.latitude_max = 25.0;

    filter.spatial.longitude_min = 50.0;
    filter.spatial.longitude_max = 80.0;

    filter.pressure.min_pressure = 500.0;
    filter.pressure.max_pressure = 1000.0;

    filter.platform.platform_number = "1901517";

    std::cout << "MERIS filter test\n";

    std::cout << "Latitude: "
              << *filter.spatial.latitude_min
              << " to "
              << *filter.spatial.latitude_max
              << '\n';

    std::cout << "Longitude: "
              << *filter.spatial.longitude_min
              << " to "
              << *filter.spatial.longitude_max
              << '\n';

    std::cout << "Pressure: "
              << *filter.pressure.min_pressure
              << " to "
              << *filter.pressure.max_pressure
              << ' '
              << filter.pressure.unit
              << '\n';

    std::cout << "Platform: "
              << *filter.platform.platform_number
              << '\n';

    return 0;
}