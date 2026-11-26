#include <gtest/gtest.h>
#include <cmath>
#include "HarmoniaMundi/solveKeplerEquation.hpp"

constexpr double EPS = 1e-9;

//при e = 0 уравнение имеет вид E = M
TEST(KeplerEquationTests, CircularOrbit) {
    const double M = 1.5;
    const double E = solveKeplerEquation(M, 0.0);

    EXPECT_NEAR(E, M, EPS);
}

//при M = 0 решение E = 0
TEST(KeplerEquationTests, ZeroMeanAnomaly){
    const double E = solveKeplerEquation(0.0, 0.5);

    EXPECT_NEAR(E, 0.0, EPS);
}

//E = pi
TEST(KeplerEquationTests, Apoapsis){
    const double pi = std::acos(-1.0);
    const double E = solveKeplerEquation(pi, 0.7);

    EXPECT_NEAR(E, pi, EPS);
}

//подставляем результат в исходное уравнение
TEST(KeplerEquationTests, EquationResidual){
    const double M = 1.0;
    const double e = 0.4;
    const double E = solveKeplerEquation(M, e);

    EXPECT_NEAR(E - e * std::sin(E), M, EPS);
}

//проверка орбиты с большим эксцентриситетом
TEST(KeplerEquationTests, HighEccentricity){
    const double M = 2.0;
    const double e = 0.9;
    const double E = solveKeplerEquation(M, e);

    EXPECT_TRUE(std::isfinite(E));
    EXPECT_NEAR(E - e * std::sin(E), M, EPS);
}
