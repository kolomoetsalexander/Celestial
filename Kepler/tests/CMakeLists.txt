include(FetchContent)

FetchContent_Declare(
    googletest
    GIT_REPOSITORY https://github.com/google/googletest.git
    GIT_TAG v1.17.0
)

FetchContent_MakeAvailable(googletest)

add_executable(KeplerTests
    ConversionTests.cpp
    AnomalyTests.cpp
    KeplerEquationTests.cpp
)

target_link_libraries(KeplerTests PRIVATE
    KeplerConversions
    GTest::gtest_main
)

target_include_directories(KeplerTests PRIVATE
    ${PROJECT_SOURCE_DIR}
)

include(GoogleTest)
gtest_discover_tests(KeplerTests)
