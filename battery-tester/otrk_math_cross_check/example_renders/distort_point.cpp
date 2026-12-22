// Generic coordinate-level driver: links against the UNMODIFIED
// reference/opentrackio sources (lens.cpp, image.cpp) and calls the real
// lens::distort() directly on one point -- not a reimplementation, not an
// image render. Used to isolate the Brown-Conrady radial+tangential
// formula itself (M3-M5, covered by openlensio_semantics/DistortionModel.lean)
// from the rasterization/interpolation/image-rendering code that the full
// otrk_math CLI also exercises and that no proof in this repository covers.
// See ../../../docs/otrk-math-example-renders-cross-check.md.
//
// Usage: distort_point k1 k2 k3 k4 k5 k6 p1 p2 x y
//   prints "x_out y_out" (the distorted point, same convention as
//   tangential_single_example/check_tangential.cpp: distort_offset=(0,0),
//   i.e. undistortX/undistortY's ΔC=0 case).
#include "lens.h"
#include <cstdio>
#include <cstdlib>

int main (int argc, char** argv)
{
   if (argc != 11) {
      std::fprintf (stderr, "usage: distort_point k1 k2 k3 k4 k5 k6 p1 p2 x y\n");
      return 1;
   }
   lens lns;
   lns.radial_distort.assign (lens::BC_radial, 0.0);
   lns.tangential_distort.assign (lens::BC_tangential, 0.0);
   for (int i = 0; i < 6; ++i) {
      lns.radial_distort [i] = (float) std::atof (argv [1 + i]);
   }
   lns.tangential_distort [0] = (float) std::atof (argv [7]);
   lns.tangential_distort [1] = (float) std::atof (argv [8]);
   lns.distort_offset = vec2 (0.0f, 0.0f);

   float x = (float) std::atof (argv [9]);
   float y = (float) std::atof (argv [10]);
   vec2 out = lns.distort (vec2 (x, y));
   std::printf ("%.10f %.10f\n", (double) out.x, (double) out.y);
   return 0;
}
