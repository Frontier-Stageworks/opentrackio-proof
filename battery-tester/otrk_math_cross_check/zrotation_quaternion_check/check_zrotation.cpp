// Numerical cross-check for docs/laps/quaternion-rotation-equivalence/
// (OBJ-003, Slice A), run against the REAL, UNMODIFIED
// reference/opentrackio/algebra.h -- not a reimplementation.
//
// This is DIFFERENTIAL/NUMERIC EVIDENCE, not a proof. The exact-real Lean
// theorem zRotQuat_conjAction_eq (camera_pose/Quaternion.lean) proves, for
// ALL real theta and ALL vectors v, that the z-rotation quaternion's
// conjugation action equals the closed-form matrix
//   (cos(theta)*x - sin(theta)*y, sin(theta)*x + cos(theta)*y, z).
// That proof does not, by itself, confirm this closed form is the SAME
// convention algebra.h actually implements (angle units, sign, axis
// direction, active-vs-passive rotation). This driver checks that
// specific question numerically, at a handful of concrete angles/vectors
// -- it does not and cannot establish the universally-quantified claim;
// only the Lean proof does that. See the LAPS capsule's statement-audit.md
// ("Mandatory Compatibility Check") and semantic-contract.md.
//
// algebra.h's rotation_quaternion(angle, axis) takes angle in DEGREES.
// The Lean proof uses radians throughout (Mathlib's Real.cos/Real.sin).

#include "algebra.h"
#include <cstdio>
#include <cmath>

static const double PI = 3.14159265358979323846;

// Closed form proved in Lean (zRotQuat_conjAction_eq), evaluated in the
// same radian convention: (cos th * x - sin th * y, sin th * x + cos th * y, z)
static vec3 expected_rotz (double theta_rad, const vec3& v)
{
   double c = std::cos (theta_rad);
   double s = std::sin (theta_rad);
   return vec3 (static_cast<float> (c * v.x - s * v.y),
                static_cast<float> (s * v.x + c * v.y),
                v.z);
}

static bool close (const vec3& a, const vec3& b, float tol = 1e-5f)
{
   return std::fabs (a.x - b.x) < tol && std::fabs (a.y - b.y) < tol
      && std::fabs (a.z - b.z) < tol;
}

static void run_case (const char* label, double angle_deg, const vec3& v)
{
   double theta_rad = angle_deg * PI / 180.0;
   quaternion q = rotation_quaternion (static_cast<float> (angle_deg), vec3 (0.0, 0.0, 1.0));
   vec3 actual = rotate (q, v);
   vec3 exp = expected_rotz (theta_rad, v);
   std::printf ("%-28s angle=%7.2f deg  v=(%.3f,%.3f,%.3f)\n", label, angle_deg, v.x, v.y, v.z);
   std::printf ("  algebra.h rotate(q,v)   = (%.6f, %.6f, %.6f)\n", actual.x, actual.y, actual.z);
   std::printf ("  Lean closed form        = (%.6f, %.6f, %.6f)\n", exp.x, exp.y, exp.z);
   std::printf ("  %s\n\n", close (actual, exp) ? "MATCH" : "MISMATCH");
}

int main ()
{
   std::printf ("=== Positive, negative, and nontrivial z-rotation angles ===\n\n");
   run_case ("Positive right angle",    90.0,  vec3 (1.0, 0.0, 0.0));
   run_case ("Negative right angle",   -90.0,  vec3 (1.0, 0.0, 0.0));
   run_case ("Positive nontrivial",     37.0,  vec3 (0.3, -0.7, 1.4));
   run_case ("Negative nontrivial",    -53.0,  vec3 (0.3, -0.7, 1.4));
   run_case ("Positive near-straight", 170.0,  vec3 (-0.4, 0.9, -1.2));
   run_case ("Negative near-straight",-170.0,  vec3 (-0.4, 0.9, -1.2));

   std::printf ("=== Sign equivalence: q and -q must rotate identically ===\n"
                "(conjAction_sign_invariant, general -- checked here only at\n"
                " this one concrete angle/vector, as numeric evidence, not\n"
                " as a substitute for that Lean theorem)\n\n");
   {
      double angle_deg = 61.0;
      vec3 v (0.5, -1.1, 2.3);
      quaternion q = rotation_quaternion (static_cast<float> (angle_deg), vec3 (0.0, 0.0, 1.0));
      quaternion neg_q (-q.w, -q.x, -q.y, -q.z);
      vec3 r1 = rotate (q, v);
      vec3 r2 = rotate (neg_q, v);
      std::printf ("q       = (w=%.6f, x=%.6f, y=%.6f, z=%.6f)\n", q.w, q.x, q.y, q.z);
      std::printf ("-q      = (w=%.6f, x=%.6f, y=%.6f, z=%.6f)\n",
                   neg_q.w, neg_q.x, neg_q.y, neg_q.z);
      std::printf ("rotate(q,v)  = (%.6f, %.6f, %.6f)\n", r1.x, r1.y, r1.z);
      std::printf ("rotate(-q,v) = (%.6f, %.6f, %.6f)\n", r2.x, r2.y, r2.z);
      std::printf ("%s\n", close (r1, r2) ? "MATCH (sign-equivalence confirmed numerically)"
                                           : "MISMATCH");
   }

   return 0;
}
