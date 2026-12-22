// Numerical sanity check on algebra.h's rotation_quaternion/rotate, run
// against the REAL, UNMODIFIED reference/opentrackio/algebra.h -- not a
// reimplementation. Confirms the code implements a correct SO(3) rotation
// (right-hand rule, norm-preserving, composition-consistent) independent of
// whether the manuscript's prose description of Re(q)/Im(q) has sin/cos
// swapped.
#include "algebra.h"
#include <cstdio>
#include <cmath>

static void print_vec3 (const char* label, const vec3& v)
{
   std::printf ("%s = (%.6f, %.6f, %.6f)\n", label, v.x, v.y, v.z);
}

int main ()
{
   std::printf ("--- Test 1: right-hand-rule check ---\n");
   std::printf ("Rotate +x axis by +90 deg around +z axis.\n");
   std::printf ("Right-hand rule predicts the result is +y.\n");
   quaternion qz90 = rotation_quaternion (90.0, vec3 (0.0, 0.0, 1.0));
   std::printf ("q = (w=%.6f, x=%.6f, y=%.6f, z=%.6f)  "
                "[standard convention predicts w=cos45=%.6f, |im|=sin45=%.6f]\n",
                qz90.w, qz90.x, qz90.y, qz90.z,
                std::cos (M_PI / 4.0), std::sin (M_PI / 4.0));
   vec3 result = rotate (qz90, vec3 (1.0, 0.0, 0.0));
   print_vec3 ("rotate(qz90, +x)", result);
   std::printf ("Expected (0,1,0): %s\n\n",
                (std::fabs (result.x) < 1e-5 && std::fabs (result.y - 1.0) < 1e-5
                 && std::fabs (result.z) < 1e-5) ? "MATCH" : "MISMATCH");

   std::printf ("--- Test 2: norm preservation (is it a genuine rotation?) ---\n");
   vec3 v (0.3, -0.7, 1.4);
   quaternion q = rotation_quaternion (37.0, vec3 (0.2, 0.5, 0.6).normalized ());
   vec3 rv = rotate (q, v);
   std::printf ("|v| = %.6f, |rotate(q,v)| = %.6f  -> %s\n\n",
                v.length (), rv.length (),
                std::fabs (v.length () - rv.length ()) < 1e-5 ? "MATCH" : "MISMATCH");

   std::printf ("--- Test 3: composition order, rotate(q1*q2,v) == rotate(q1,rotate(q2,v))? ---\n");
   quaternion q1 = rotation_quaternion (25.0, vec3 (0.0, 1.0, 0.0));
   quaternion q2 = rotation_quaternion (-40.0, vec3 (1.0, 0.0, 0.0));
   vec3 lhs = rotate (q1 * q2, v);
   vec3 rhs = rotate (q1, rotate (q2, v));
   print_vec3 ("rotate(q1*q2, v)      ", lhs);
   print_vec3 ("rotate(q1, rotate(q2,v))", rhs);
   vec3 diff = lhs - rhs;
   std::printf ("|difference| = %.8f -> %s\n\n", diff.length (),
                diff.length () < 1e-5 ? "MATCH" : "MISMATCH");

   std::printf ("--- Test 4: what if we used the MANUSCRIPT's stated (swapped) convention? ---\n");
   std::printf ("Using 90 deg would coincidentally still work (cos45=sin45), so use 60 deg.\n");
   {
      double angle_deg = 60.0;
      double half_rad = 0.5 * angle_deg * (M_PI / 180.0);
      // Manuscript tex:230-232 states Re(q)=sin(a/2), Im(q)=cos(a/2)*axis --
      // the opposite of the code's (and standard) convention.
      quaternion q_manuscript (std::sin (half_rad),
                               vec3 (0.0, 0.0, 1.0) * std::cos (half_rad));
      vec3 r = rotate (q_manuscript, vec3 (1.0, 0.0, 0.0));
      print_vec3 ("rotate(q_manuscript-convention(60deg), +x)", r);
      std::printf ("|result| = %.6f (unit -- so it IS some rotation, just the wrong angle)\n",
                   r.length ());

      double true60c = std::cos (angle_deg * M_PI / 180.0);
      double true60s = std::sin (angle_deg * M_PI / 180.0);
      std::printf ("A true 60deg rotation of +x about +z would give (%.6f, %.6f, 0)\n",
                   true60c, true60s);
      double true120c = std::cos (2.0 * angle_deg * M_PI / 180.0 - angle_deg * M_PI / 180.0);
      // predicted: swapping sin/cos in (Re,Im) turns a requested angle theta
      // into an actually-performed rotation of (180-theta) degrees.
      double pred_angle_deg = 180.0 - angle_deg;
      double predc = std::cos (pred_angle_deg * M_PI / 180.0);
      double preds = std::sin (pred_angle_deg * M_PI / 180.0);
      std::printf ("Predicted: swapping sin/cos silently performs a (180-%.0f)=%.0fdeg "
                   "rotation instead: (%.6f, %.6f, 0)\n",
                   angle_deg, pred_angle_deg, predc, preds);
      bool matches_true60 = std::fabs (r.x - true60c) < 1e-5 && std::fabs (r.y - true60s) < 1e-5;
      bool matches_pred120 = std::fabs (r.x - predc) < 1e-5 && std::fabs (r.y - preds) < 1e-5;
      std::printf ("Matches true 60deg rotation? %s.  Matches predicted 120deg rotation? %s.\n",
                   matches_true60 ? "yes" : "no", matches_pred120 ? "yes" : "no");
   }

   return 0;
}
