#include <gtest/gtest.h>
#include <cmath>

#include "HarmoniaMundi/keplerianToCartesian.hpp"
#include "HarmoniaMundi/cartesianToKeplerian.hpp"

constexpr double MU = 3.986004418e14;
constexpr double A = 7.0e6;
constexpr double EPS = 1e-9;

//круговая орбита в плоскости XY
TEST(KeplerianToCartesianTests, CircularOrbit){
    const Keplerian orbit{A, 0.0, 0.0, 0.0, 0.0, 0.0};
    const Cartesian state = keplerianToCartesian(orbit, MU);
    const double velocity = std::sqrt(MU / A);

    EXPECT_NEAR(state.r.x(), A, EPS);
    EXPECT_NEAR(state.r.y(), 0.0, EPS);
    EXPECT_NEAR(state.r.z(), 0.0, EPS);
    EXPECT_NEAR(state.v.x(), 0.0, EPS);
    EXPECT_NEAR(state.v.y(), velocity, EPS);
    EXPECT_NEAR(state.v.z(), 0.0, EPS);
}

//в перицентре радиус равен a(1-e)
TEST(KeplerianToCartesianTests, Periapsis){
    const double e = 0.3;
    const Keplerian orbit{A, 0.0, 0.0, 0.0, 0.0, e};
    const Cartesian state = keplerianToCartesian(orbit, MU);
    const double expectedR = A * (1.0 - e);

    EXPECT_NEAR(state.r.norm(), expectedR, EPS);
    EXPECT_NEAR(state.r.dot(state.v), 0.0, 1e-5);
}

//в апоцентре радиус равен a(1+e)
TEST(KeplerianToCartesianTests, Apoapsis){
    const double e = 0.3;
    const double pi = std::acos(-1.0);
    const Keplerian orbit{A, 0.0, 0.0, 0.0, pi, e};
    const Cartesian state = keplerianToCartesian(orbit, MU);

    EXPECT_NEAR(state.r.norm(), A * (1.0 + e), EPS);
}

//обратимость преобразований для невырожденной орбиты
TEST(ConversionTests, RoundTrip){
    const Keplerian original{A, 0.5, 0.3, 0.7, 1.0, 0.1};
    const Cartesian state = keplerianToCartesian(original, MU);
    const Keplerian result = cartesianToKeplerian(state, MU);

    EXPECT_NEAR(result.a, original.a, 1e-7);
    EXPECT_NEAR(result.e, original.e, 1e-12);
    EXPECT_NEAR(result.i, original.i, 1e-12);
    EXPECT_NEAR(result.Omega, original.Omega, 1e-12);
    EXPECT_NEAR(result.w, original.w, 1e-12);
    EXPECT_NEAR(result.nu, original.nu, 1e-12);
}

//более сильная проверка: восстановление самого состояния
TEST(ConversionTests, CartesianRoundTrip) {
    const Keplerian original{A, 0.8, 0.4, 1.2, 2.0, 0.4};
    const Cartesian initial = keplerianToCartesian(original, MU);
    const Keplerian elements = cartesianToKeplerian(initial, MU);
    const Cartesian restored = keplerianToCartesian(elements, MU);

    EXPECT_NEAR((restored.r - initial.r).norm(), 0.0, 1e-6);
    EXPECT_NEAR((restored.v - initial.v).norm(), 0.0, 1e-8);
}
