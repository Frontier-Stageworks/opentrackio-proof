// Scratch driver: links against the UNMODIFIED reference/opentrackio sources
// (lens.cpp, image.cpp) to check the tangential-distortion dimensional claim
// numerically, using the real lens::distort() implementation, not a reimplementation.
#include "lens.h"
#include <cstdio>

int main ()
{
   // f = 10 mm, OpenCV-side tangential coefficient p1 = 0.05 (dimensionless,
   // p2 = 0, all radial = 0 so ϱ = 1 and only the tangential term is isolated).
   double f = 10.0;
   double p1 = 0.05;

   // Undistorted point in mm (OpenTrackIO-native "x_U, y_U").
   double xU = 2.0, yU = 1.0;
   // Same point in OpenCV normalized coordinates: x' = x_U/f, y' = y_U/f.
   double xp = xU / f, yp = yU / f;

   // --- Ground truth: OpenCV's own formula, entirely in normalized space,
   //     then scaled to mm (x_D = f * x'').
   double xpp = xp + 2.0 * p1 * xp * yp;   // p2 = 0 term dropped
   double xD_groundtruth = f * xpp;

   // --- Candidate 1: manuscript/paper's stated conversion h1 = p1 / f^2.
   double h1_naive = p1 / (f * f);
   // --- Candidate 2: dimensionally-derived conversion h1 = p1 / f.
   double h1_corrected = p1 / f;

   auto run_lens_distort = [&] (double h1) -> double {
      lens lns;
      lns.radial_distort.assign (lens::BC_radial, 0.0);
      lns.tangential_distort.assign (lens::BC_tangential, 0.0);
      lns.tangential_distort [0] = h1;   // h1 slot
      lns.tangential_distort [1] = 0.0;  // h2 = 0 (matches p2 = 0)
      lns.distort_offset = vec2 (0.0, 0.0);
      vec2 out = lns.distort (vec2 (xU, yU));
      return out.x;
   };

   double xD_naive     = run_lens_distort (h1_naive);
   double xD_corrected = run_lens_distort (h1_corrected);

   std::printf ("f = %.6f mm,  p1 (OpenCV) = %.6f\n", f, p1);
   std::printf ("xU = %.6f mm, yU = %.6f mm\n\n", xU, yU);

   std::printf ("Ground truth (OpenCV formula, scaled to mm): x_D = %.6f mm\n\n",
                xD_groundtruth);

   std::printf ("Candidate h1 = p1/f^2 = %.8f mm^-2  ->  lens::distort x_D = %.6f mm"
                "  (error = %.6f mm)\n",
                h1_naive, xD_naive, xD_naive - xD_groundtruth);
   std::printf ("Candidate h1 = p1/f   = %.8f mm^-1  ->  lens::distort x_D = %.6f mm"
                "  (error = %.6f mm)\n",
                h1_corrected, xD_corrected, xD_corrected - xD_groundtruth);

   return 0;
}
