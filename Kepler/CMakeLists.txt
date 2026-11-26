cmake_minimum_required(VERSION 3.15)

project(Kepler)

#чтобы тесты библиотеки Eigen не пересекались с тестами HarmoniaMundi

add_library(Eigen3::Eigen INTERFACE IMPORTED GLOBAL)

set_target_properties(Eigen3::Eigen PROPERTIES
    INTERFACE_INCLUDE_DIRECTORIES
    "${CMAKE_CURRENT_SOURCE_DIR}/../third_party/eigen"
)

add_subdirectory(HarmoniaMundi)

option(BUILD_EXAMPLES "Build C++ examples" OFF)

if(BUILD_EXAMPLES)
    add_executable(kepler main.cpp)

    target_compile_features(kepler PRIVATE cxx_std_17)

    target_link_libraries(kepler PRIVATE KeplerConversions)
endif()

option(BUILD_PYTHON_BINDINGS "Build Python bindings" OFF)

if(BUILD_PYTHON_BINDINGS)
    add_subdirectory(python)
endif()
option(BUILD_TESTS "Build unit tests" ON)

if(BUILD_TESTS)
    enable_testing()
    add_subdirectory(tests)
endif()