#include <metal_stdlib>
using namespace metal;

struct Vertex { float4 p,n,c; };
struct Frame { float4x4 bone[9]; float4 camera; float4 lens; };
struct Varying {
    float4 screen [[position]];
    float3 world;
    float3 normal;
    float4 paint;
};
constant float3 lightDir=float3(.39,-.41,.824);
float3 toLight(float3 p,constant Frame& f) {
    p-=f.bone[0][3].xyz+float3(0,0,195);
    float3 across=normalize(cross(float3(0,0,1),lightDir));
    return float3(dot(p,across)/410,dot(p,cross(lightDir,across))/410,.5-dot(p,lightDir)/1500);
}
vertex float4 shadow(uint i [[vertex_id]],device const Vertex *v [[buffer(0)]],constant Frame& f [[buffer(1)]]) {
    float3 p=(f.bone[uint(v[i].p.w)]*float4(v[i].p.xyz,1)).xyz;
    return float4(toLight(p,f),1);
}
float3 eye(constant Frame& f) {
    float a=.01745329252*f.camera.w,h=.01745329252*f.lens.x;
    return float3(cos(a)*cos(h),sin(a)*cos(h),sin(h));
}
vertex Varying project(uint i [[vertex_id]],device const Vertex *v [[buffer(0)]],constant Frame& f [[buffer(1)]],
                         constant float& aspect [[buffer(2)]]) {
    Varying o;
    float3 dir=eye(f);
    float3 side=normalize(cross(float3(0,0,1),dir));
    float3 up=cross(dir,side);
    if(i<4) {
        float2 pt=float2(i&1,i>>1)*2-1;
        float3 plane=f.camera.xyz+(side*pt.x+up*pt.y/aspect)*.5*f.lens.y;
        o.world=plane-dir*(plane.z/max(.0001f,dir.z));
        o.normal=float3(0,0,1);
        o.screen=float4(pt,.9999,1);
        o.paint=float4(0,0,0,-1);
    }else{
        Vertex vert=v[i-4];
        float4x4 m=f.bone[uint(vert.p.w)];
        o.world=(m*float4(vert.p.xyz,1)).xyz;
        o.normal=(m*float4(vert.n.xyz,0)).xyz;
        o.paint=vert.c;
        float3 p=o.world-f.camera.xyz;
        o.screen=float4(2*dot(p,side)/f.lens.y,2*aspect*dot(p,up)/f.lens.y,.5-dot(p,dir)/2000,1);
    }
    return o;
}

float shadowing(float3 world,constant Frame& f,depth2d<float> map) {
    float3 p=toLight(world,f);
    if(max(abs(p.x),abs(p.y))>.99)return 0;
    float2 uv=p.xy*float2(.5,-.5)+.5;
    constexpr sampler s(coord::normalized,filter::linear,address::clamp_to_edge,compare_func::greater);
    float amount=0;
    // Soft studio key. The penumbra widens away from contact.
    float2 v=float2(1,0);
    float sep=0;
    for(int i=0;i<10;++i) {
        float d=map.sample(s,uv+v*.014f*sqrt(float(i)/10));
        sep+=max(0.f,p.z-d);
        v=float2(-.73737*v.x-.67549*v.y,.67549*v.x-.73737*v.y);
    }
    float radius=.0018+min(.083f,sep*.08f);
    for(int i=0;i<32;++i) {
        amount+=map.sample_compare(s,uv+v*radius*sqrt((i+.5f)/32),p.z-.0015f);
        v=float2(-.73737*v.x-.67549*v.y,.67549*v.x-.73737*v.y);
    }
    return amount/32.;
}
float grid(float x,float d) {
    float a=abs(fract(x/d+.5)-.5)*d;
    return 1-smoothstep(.15f,.15f+max(.55f,fwidth(x)),a);
}
fragment float4 studio(Varying o [[stage_in]],constant Frame& f [[buffer(1)]],
                       constant float2& resolution [[buffer(3)]], depth2d<float> map [[texture(0)]]) {
    float3 p=o.world,n=normalize(o.normal),v=eye(f);
    float2 screen=o.screen.xy/resolution;
    float3 col;
    if(o.paint.w<0) {
        float fac=smoothstep(.0f,.94f,screen.y);
        col=mix(float3(.19,.25,.29),float3(.63,.72,.76),fac);
        if(f.lens.w>.5) {
            float lines=max(grid(p.x,200),grid(p.y,200));
            float fine=max(grid(p.x,50),grid(p.y,50));
            col+=(lines*.056+fine*.018)*smoothstep(.47f,.84f,screen.y);
            float lane=(1-smoothstep(1.f,2.f,abs(p.y+189)));
            float stripe=grid(p.x,200);
            col+=float3(.13,.19,.18)*(lane*.6+stripe*(1-smoothstep(7.f,14.f,abs(p.y+189))))*
                smoothstep(.55f,.88f,screen.y);
        }
        if(f.lens.x>0) {
            float ground=shadowing(p,f,map);
            float ao=0;
            for(int i=0;i<2;++i){
                float4x4 m=f.bone[i==0?5:8];
                float3 local=(p-m[3].xyz);
                float2 q=float2(dot(local,m[0].xyz),dot(local,m[1].xyz))-float2(18,i==0?94:-94);
                float d=length(max(abs(q)-float2(53,23),float2(0)));
                ao+=.23*exp(-d*d/1500)+.42*exp(-d*d/300);
            }
            col*=1-.115*ground-min(.64f,ao);
        }
        col*=1-.20*dot(screen-.5,screen-.5);
    }else if(o.paint.w>.5) {
        col=o.paint.xyz;
    }else{
        float3 base=o.paint.rgb;
        float nl=dot(n,lightDir);
        float occ=nl>0?shadowing(p+n*.7,f,map):0;
        float fill=max(0.f,dot(n,float3(.51,.77,.36)));
        float up=.5+.5*n.z;
        float key=max(0.f,nl)*(1-.72*occ);
        float rim=max(0.f,dot(n,float3(-.69,.41,.59)));
        float shade=.625+.17*up+.195*key+.13*fill+.20*rim;
        float spec=pow(saturate(dot(n,normalize(v+lightDir))),36.f)*.145*(1-.8*occ);
        spec+=pow(saturate(dot(n,normalize(v+float3(-.44,.33,.83)))),44.f)*.245;
        spec+=pow(saturate(dot(n,normalize(v+float3(.24,.96,.14)))),30.f)*.048;
        spec+=.088*pow(1-saturate(dot(n,v)),3.f);
        col=base*shade+spec*(base.x<.14?.24:1.);
        col*=.81+.19*smoothstep(0.f,25.f,p.z);
        col=mix(col,1-.1*exp(-max(col-.90,0.)*10),step(.90,col));
    }
    return float4(col.bgr,1);
}
