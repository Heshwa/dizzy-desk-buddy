#include "face.h"
#include <algorithm>
#include <cmath>

namespace {
constexpr const char *names[] = {
    "Soft smile", "Big grin", "Curious tilt", "Playful wink", "Starry eyes", "Head in clouds",
    "Found you", "Warm hug", "Pixel smile", "High score", "Thinking squares", "Pixel wink",
    "Power up", "Sleep mode", "Surprise!", "Pixel heart", "Moonbeam", "Sunburst",
    "Little detective", "Side-eye", "Twinkle", "Dream time", "Wide awake", "Heart orbit",
    "Idle", "Recording", "Thinking", "Speaking", "Alarm", "Fault"
};
constexpr uint32_t eyeColors[] = {0x7DEED4, 0xB6F17C, 0xB8A8FF};
struct Painter {
    DizzyShape *out;
    int capacity;
    int size = 0;
    void put(int kind, int x, int y, int a, int b, int round, uint32_t color) {
        if (size < capacity) out[size++] = {(int16_t)kind,(int16_t)x,(int16_t)y,
            (int16_t)a,(int16_t)b,(int16_t)round,color};
    }
    void ellipse(int x,int y,int w,int h,uint32_t c) { put(DIZZY_ELLIPSE,x,y,w,h,0,c); }
    void rect(int x,int y,int w,int h,int r,uint32_t c) { put(DIZZY_RECT,x,y,w,h,r,c); }
    void line(int x,int y,int x1,int y1,int w,uint32_t c) { put(DIZZY_LINE,x,y,x1,y1,w,c); }
    void star(int x,int y,int r,uint32_t c) {
        line(x-r,y,x+r,y,9,c); line(x,y-r,x,y+r,9,c);
        line(x-r/2,y-r/2,x+r/2,y+r/2,6,c);
        line(x-r/2,y+r/2,x+r/2,y-r/2,6,c);
    }
    void heart(int x,int y,uint32_t c) {
        ellipse(x-12,y-8,29,28,c); ellipse(x+12,y-8,29,28,c);
        ellipse(x,y,30,24,c);
        line(x-16,y-2,x,y+16,18,c); line(x+16,y-2,x,y+16,18,c);
    }
};
}

const char *dizzy_face_name(int id) {
    return id >= 0 && id <= DIZZY_FACE_FAULT ? names[id] : "";
}
const char *dizzy_face_style(int id) {
    return id < 0 || id >= DIZZY_FACE_COUNT ? "Status" :
        id < 8 ? "Mint" : id < 16 ? "Pixel" : "Starlight";
}

int dizzy_face(int id, int ms, DizzyShape *out, int capacity) {
    if (!out || capacity <= 0) return 0;
    if (id < 0 || id > DIZZY_FACE_FAULT) id = DIZZY_FACE_IDLE;
    int style = id < 24 ? id / 8 : 0;
    int mood = id < 24 ? id % 8 : -1;
    uint32_t bright = eyeColors[style];
    if (id == DIZZY_FACE_ALARM || id == DIZZY_FACE_FAULT) bright = 0xFFA06E;
    Painter p{out, capacity};
    const int pulse = (int)std::round(std::sin(ms * 0.009) * 5);
    const int lift = id < 24 ? pulse : 0;
    const bool blink = id == DIZZY_FACE_IDLE && ms % 5300 >= 5160;
    // Full-width idle expression, sized for the round panel and the lower UI controls.
    if (id == DIZZY_FACE_IDLE) {
        const int h = blink ? 16 : 164;
        for (int side : {-1,1})
            p.rect(233+114*side-79,212-h/2,158,h,blink ? 8 : 58,0xA3F7E8);
        p.line(198,307,213,315,10,0xA3F7E8);
        p.line(213,315,233,318,10,0xA3F7E8);
        p.line(233,318,253,315,10,0xA3F7E8);
        p.line(253,315,268,307,10,0xA3F7E8);
        return p.size;
    }
    for (int side : {-1,1}) {
        int x = 233 + 75*side, y = 195 + lift;
        int w = 70, h = 91, radius = style == 1 ? 6 : 31;
        if (mood == 3 && side == 1) h = 12;
        if (mood == 5) h = 22;
        if (mood == 6) { w += 7; h += 14; }
        if (mood == 2) { y += 12*side; h += 12*side; }
        if (mood == 1) { h = 51; y -= 8; }
        if (mood == 7) { h = 57; y += 4; }
        if (id == DIZZY_FACE_THINKING) y += side*7;
        if (id == DIZZY_FACE_RECORDING) { w += 8+pulse; h += 2*pulse; bright=0xFF8276; }
        if (id == DIZZY_FACE_FAULT) h = 26;
        if (mood == 4) p.star(x,y,34+pulse,bright);
        else if (mood == 7 && style == 1) {
            p.rect(x-24,y-18,20,8,0,bright); p.rect(x+4,y-18,20,8,0,bright);
            p.rect(x-30,y-10,60,14,0,bright);
            for(int n=1;n<=4;n++) p.rect(x-30+n*6,y+4+(n-1)*6,60-n*12,6,0,bright);
        }
        else if (mood == 7) p.heart(x,y,bright);
        else p.rect(x-w/2,y-h/2,w,h,std::min(radius,h/2),bright);
        if (h > 55 && mood != 4 && mood != 7) {
            int gaze = mood == 2 ? 11 : 0;
            p.ellipse(x+gaze,y+9,29,35,0);
            p.ellipse(x+gaze-4,y+3,11,10,0xEDF9FE);
        }
    }
    if (id == DIZZY_FACE_SPEAKING || mood == 6) {
        p.ellipse(233,273,31,31+(id==DIZZY_FACE_SPEAKING ? pulse*3 : 10),bright);
        p.ellipse(233,274,20,18,0);
    } else if (mood == 1) {
        p.line(203,262,217,279,9,bright);
        p.line(217,279,249,279,9,bright);
        p.line(249,279,263,262,9,bright);
    } else if (mood == 5 || id == DIZZY_FACE_THINKING || id == DIZZY_FACE_FAULT) {
        p.rect(217,274,32,8,4,bright);
    } else {
        p.line(213,267,224,276,7,bright);
        p.line(224,276,243,276,7,bright);
        p.line(243,276,253,267,7,bright);
    }
    // Keep the clock and mode rows clear while using the width of the round display.
    auto sx=[](int x){return 233+std::lround((x-233)*1.55);};
    auto sy=[](int y){return 211+std::lround((y-205)*1.26);};
    for(int i=0;i<p.size;i++){
        auto &s=p.out[i];
        s.x=sx(s.x);s.y=sy(s.y);
        if(s.kind==DIZZY_LINE){
            s.a=sx(s.a);s.b=sy(s.b);
        }else{
            s.a=std::lround(s.a*1.55);s.b=std::lround(s.b*1.26);
        }
        s.radius=std::lround(s.radius*1.26);
    }
    return p.size;
}
