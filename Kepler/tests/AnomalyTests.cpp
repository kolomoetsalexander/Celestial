#include <gtest/gtest.h>
#include <cmath>
#include "HarmoniaMundi/trueToEccentric.hpp"
#include "HarmoniaMundi/eccentricToTrue.hpp"

constexpr double EPS = 1e-12;

//для круговой орбиты E = nu
TEST(AnomalyTests, CircularOrbit){
    const double nu = 1.0;

    EXPECT_NEAR(trueToEccentric(nu, 0.0), nu, EPS);
    EXPECT_NEAR(eccentricToTrue(nu, 0.0), nu, EPS);
}

//в перицентре обе аномалии равны нулю
TEST(AnomalyTests, Periapsis){
    EXPECT_NEAR(trueToEccentric(0.0, 0.5), 0.0, EPS);
    EXPECT_NEAR(eccentricToTrue(0.0, 0.5), 0.0, EPS);
}

//в апоцентре обе аномалии равны pi
TEST(AnomalyTests, Apoapsis){
    const double pi = std::acos(-1.0);

    EXPECT_NEAR(trueToEccentric(pi, 0.5), pi, EPS);
    EXPECT_NEAR(eccentricToTrue(pi, 0.5), pi, EPS);
}

//последовательные преобразования должны вернуть nu
TEST(AnomalyTests, RoundTrip){
    const double e = 0.6;
    const double nu = 1.5;
    const double E = trueToEccentric(nu, e);
    const double restored = eccentricToTrue(E, e);

    EXPECT_NEAR(restored, nu, EPS);
}

//проверка для отрицательного угла
TEST(AnomalyTests, NegativeAngle){
    const double e = 0.3;
    const double nu = -1.2;
    const double E = trueToEccentric(nu, e);
    const double restored = eccentricToTrue(E, e);

    EXPECT_NEAR(restored, nu, EPS);
}
