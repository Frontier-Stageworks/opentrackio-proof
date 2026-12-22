// Reads cases.txt and, for each case, calls the REAL, UNMODIFIED
// reference/opentrackio/lens.cpp's lens::distort() -- not a reimplementation
// of its formula -- once for the published (p/F^2) tangential conversion
// and once for the corrected (p/F) conversion. Radial coefficients use the
// published conversion (l1=k1/F^2 etc.) in both variants since SQ-CV-06 is
// specifically about the tangential term; the radial conversion is not in
// question.
#include "lens.h"
#include <cstdio>
#include <fstream>
#include <sstream>
#include <string>

static double run_distort (double F,
                           double l1, double l3, double l5,
                           double h1, double h2,
                           double xU, double yU, double& xD, double& yD)
{
   lens lns;
   lns.radial_distort.assign (lens::BC_radial, 0.0);
   lns.radial_distort [0] = l1;
   lns.radial_distort [2] = l3;
   lns.radial_distort [4] = l5;
   // slots 1,3,5 (denominator) left at 0 -- OpenCV's 5-coefficient model
   // has no rational denominator.
   lns.tangential_distort.assign (lens::BC_tangential, 0.0);
   lns.tangential_distort [0] = h1;
   lns.tangential_distort [1] = h2;
   lns.distort_offset = vec2 (0.0, 0.0);
   vec2 out = lns.distort (vec2 (xU, yU));
   xD = out.x;
   yD = out.y;
   return 0.0;
}

int main ()
{
   std::ifstream in ("cases.txt");
   std::ofstream out ("lens_cpp_results.csv");
   out << "id,variant,xD,yD\n";
   std::string line;
   while (std::getline (in, line)) {
      if (line.empty ())   continue;
      std::istringstream iss (line);
      int id;
      double F, p1, p2, k1, k2, k3, xp, yp;
      iss >> id >> F >> p1 >> p2 >> k1 >> k2 >> k3 >> xp >> yp;

      double xU = F * xp;
      double yU = F * yp;

      double l1 = k1 / (F * F);
      double l3 = k2 / (F * F * F * F);
      double l5 = k3 / (F * F * F * F * F * F);

      double h1_naive = p1 / (F * F);
      double h2_naive = p2 / (F * F);
      double h1_corr  = p1 / F;
      double h2_corr  = p2 / F;

      double xD, yD;
      run_distort (F, l1, l3, l5, h1_naive, h2_naive, xU, yU, xD, yD);
      out << id << ",naive," << xD << ',' << yD << '\n';
      run_distort (F, l1, l3, l5, h1_corr, h2_corr, xU, yU, xD, yD);
      out << id << ",corrected," << xD << ',' << yD << '\n';
   }
   std::printf ("wrote lens_cpp_results.csv\n");
   return 0;
}
