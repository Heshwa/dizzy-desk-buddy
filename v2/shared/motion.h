#pragma once
#ifdef __cplusplus
extern "C" {
#endif
enum { DIZZY_REST, DIZZY_WAVE, DIZZY_SWAY, DIZZY_HEEL, DIZZY_BOUNCE, DIZZY_SHUFFLE };
/* yaw, pitch, left arm, right arm, left hip, right hip, left ankle, right ankle */
#define DIZZY_M2_SECONDS (21*120.0/130.0)
void dizzy_m2_walk(double elapsed, float *degrees);
void dizzy_m2_walk_light(double elapsed, float *degrees);
void dizzy_pose(int action, double elapsed, double bpm, float *degrees);
#ifdef __cplusplus
}
#endif
