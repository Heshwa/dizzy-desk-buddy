#include "motion.h"
#include <algorithm>
#include <cmath>

void dizzy_pose(int action, double elapsed, double bpm, float *degrees) {
    std::fill(degrees,degrees+8,0.f);
    constexpr double tau = 6.283185307179586;
    double t = std::max(elapsed,0.0);
    double phase = t * tau * std::clamp(bpm, 60.0, 130.0) / 120.0;
    double s = std::sin(phase), c = std::cos(phase);
    double fade = std::min(t/.40,1.0);
    switch (action) {
        case DIZZY_WAVE: {
            // Raise from rest, wave three times beside the face, then lower.
            // 0.4 s acceleration ramps hold peak lift speed to 72 degrees/s.
            double ramp = std::clamp(std::min(t, 8.4-t), 0.0, 2.4);
            double edge = std::min(ramp, 2.4-ramp);
            double distance = edge < .4 ? 90*edge*edge : 72*(edge-.2);
            double lift = ramp < 1.2 ? distance : 144-distance;
            double beat = std::clamp(t-2.4, 0.0, 3.6);
            degrees[3] = lift + 10*(1-std::cos(tau*beat/1.2));
            return;
        }
        case DIZZY_SWAY:
            degrees[0] = 20*s; degrees[1] = 6*c;
            degrees[2] = 18+13*s; degrees[3] = 18-13*s;
            degrees[6] = degrees[7] = 11*s; break;
        case DIZZY_HEEL:
            degrees[1] = 10*c; degrees[2] = 41+26*s; degrees[3] = 41-26*s;
            // Transfer weight before tapping. Both feet follow the roll.
            degrees[6] = 8*s+5*std::max(0.0,s);
            degrees[7] = 8*s+5*std::min(0.0,s); break;
        case DIZZY_BOUNCE:
            degrees[0] = 15*s; degrees[1] = 12*std::sin(2*phase);
            degrees[2] = degrees[3] = 28+19*c;
            degrees[6] = 10*s; degrees[7] = 10*s; break;
        case DIZZY_SHUFFLE:
            // Offset hip and ankle phases for the extended Reach body.
            degrees[4] = 12.5*std::cos(phase+1.35); degrees[5] = -degrees[4];
            degrees[6] = (s>=0 ? 15 : 9)*s;
            degrees[7] = (s>=0 ? 9 : 15)*s; break;
    }
    for (int i=0;i<8;++i) degrees[i] *= fade;
}

// M2 gait on 42 x 38 mm treads. A 20 ms scheduler limits changes to 1.8 degrees.
static void walk_profile(double t, float *angles, double correction, bool tune_ankles) {
    std::fill(angles,angles+8,0.f);
    if (!(t>0 && t<DIZZY_M2_SECONDS)) return;
    const double phase=6.283185307179586*t*130./120.;
    const double s=std::sin(phase);
    const double f=std::min({1.,t/.40,(DIZZY_M2_SECONDS-t)/.36});
    const double common=1.5+std::cos(2*phase);
    const double h=11.5*std::cos(phase+.45);
    angles[2]=f*12*(1+s);
    angles[3]=f*12*(1-s);
    angles[4]=f*(common+h);
    angles[5]=f*(common-h);
    // Taper the finish correction into the last strides, then land at neutral.
    const double trim=std::max(0.,std::min({1., (t-16.6)/.65, (19.48-(t+.4))/.36}));
    for(int j:{4,5})angles[j]=std::clamp(angles[j]*(1+correction*trim),-14.,14.);
    angles[6]=f*(s*(s>0?11.:15.)-1);
    angles[7]=f*(s*(s>0?15.:11.)+1);
    if(tune_ankles) {
        // Shape the last landing while the stride envelope fades to zero.
        const double landing=std::clamp((t-18.90)/.2,0.,1.);
        for(int j:{6,7})angles[j]*=1-.01*trim+.04*landing;
    }
}

// Commissioning presets, selected before starting. Never switch mid-step.
void dizzy_m2_walk(double t,float *a) { walk_profile(t,a,.13,true); }
void dizzy_m2_walk_light(double t,float *a) { walk_profile(t,a,.24,false); }
