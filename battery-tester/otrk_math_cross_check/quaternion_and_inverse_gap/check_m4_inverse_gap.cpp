// Numerical illustration of finding 4: M4^-1 is only an APPROXIMATION of the
// inverse of M4 (manuscript tex:433-434), with no closed form. Runs the
// REAL, UNMODIFIED reference/opentrackio/lens.cpp's lens::distort(). Uses
// the standard first-order approximate-inverse radial/tangential
// coefficients (k = -l, g = -h -- the textbook zeroth/first-order inversion
// of the Brown-Conrady series, the same approximation a shader would use if
// it only received one direction's coefficients and skipped iterative
// refinement) and measures the round-trip gap M4^-1(M4(x)) - x as a
// function of distance from the optical axis.
#include "lens.h"
#include <cstdio>
#include <cmath>

int main ()
{
   // Forward (U->D) coefficients, derived from realistic OpenCV-style
   // values (k1=0.02, k2=-0.004, p1=0.003, p2=-0.0015) at F=25mm via the
   // corrected conversion (l=k/F^(2n), h=p/F) from tangential-units-cross-
   // check.md -- NOT arbitrary magnitudes, so the polynomial stays in a
   // physically realistic regime up to the tested radii (a 48mm-wide sensor
   // half-width).
   double F = 25.0;
   double k1_cv = 0.02, k2_cv = -0.004;
   double p1_cv = 0.003, p2_cv = -0.0015;
   double l1 = k1_cv / (F * F), l3 = k2_cv / (F * F * F * F), l5 = 0.0;
   double h1 = p1_cv / F, h2 = p2_cv / F;

   // First-order approximate inverse (k = -l, g = -h): this is the standard
   // small-distortion series inversion, not an arbitrary guess -- expanding
   // (1+l1 r^2)^-1 = 1 - l1 r^2 + O(r^4) motivates k1 = -l1 to leading
   // order, and the tangential term inverts the same way to leading order.
   double k1 = -l1, k3 = -l3, k5 = -l5;
   double g1 = -h1, g2 = -h2;

   lens fwd;
   fwd.radial_distort.assign (lens::BC_radial, 0.0);
   fwd.radial_distort [0] = l1; fwd.radial_distort [2] = l3; fwd.radial_distort [4] = l5;
   fwd.tangential_distort.assign (lens::BC_tangential, 0.0);
   fwd.tangential_distort [0] = h1; fwd.tangential_distort [1] = h2;
   fwd.distort_offset = vec2 (0.0, 0.0);

   lens inv;
   inv.radial_distort.assign (lens::BC_radial, 0.0);
   inv.radial_distort [0] = k1; inv.radial_distort [2] = k3; inv.radial_distort [4] = k5;
   inv.tangential_distort.assign (lens::BC_tangential, 0.0);
   inv.tangential_distort [0] = g1; inv.tangential_distort [1] = g2;
   inv.distort_offset = vec2 (0.0, 0.0);

   std::printf ("%6s  %10s  %14s  %14s\n", "r(mm)", "x_U", "gap=|inv(fwd(x))-x|", "gap/r^2");
   double test_radii [] = {1.0, 2.0, 4.0, 8.0, 12.0, 16.0, 20.0, 24.0};
   for (double r : test_radii) {
      vec2 xU (r, 0.3 * r);   // off-axis direction, not on an axis
      xU = xU.normalized () * r;
      vec2 xD = fwd.distort (xU);
      vec2 back = inv.distort (xD);
      vec2 gap = back - xU;
      double gap_len = gap.length ();
      std::printf ("%6.2f  (%5.2f,%5.2f)  %14.8f  %14.8f\n",
                   r, xU.x, xU.y, gap_len, gap_len / (r * r));
   }

   std::printf ("\nIf the gap/r^2 column were constant, the residual would be a pure\n"
                "O(r^4) truncation error of the first-order series inverse -- i.e.\n"
                "exactly the kind of 'approximation, not exact inverse' the manuscript\n"
                "(tex:433-434) and SQ-OL-07 (open) both describe, now with a measured\n"
                "growth rate rather than just a qualitative statement.\n");
   return 0;
}
