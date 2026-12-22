// Offscreen Apple Metal renderer. BGRA frames go to ffmpeg through stdout.
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <cstdio>
#include <cstdlib>
#include <vector>

static id<MTLDevice> gpu;
static id<MTLLibrary> library;
static id<MTLTexture> texture(MTLPixelFormat format, int w,int h,int samples,MTLTextureUsage usage) {
    auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:format width:w height:h mipmapped:NO];
    d.storageMode=MTLStorageModePrivate;
    d.usage=usage;
    if(samples>1){d.textureType=MTLTextureType2DMultisample;d.sampleCount=samples;}
    return [gpu newTextureWithDescriptor:d];
}
static id<MTLRenderPipelineState> pipeline(bool depth,int samples) {
    auto d=[MTLRenderPipelineDescriptor new];
    d.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
    d.rasterSampleCount=samples;
    d.vertexFunction=[library newFunctionWithName:depth?@"shadow":@"project"];
    if(!depth) {
        d.fragmentFunction=[library newFunctionWithName:@"studio"];
        d.colorAttachments[0].pixelFormat=MTLPixelFormatRGBA8Unorm;
    }
    NSError *err=nil;
    auto pipe=[gpu newRenderPipelineStateWithDescriptor:d error:&err];
    if(!pipe){NSLog(@"%@",err);exit(1);}
    return pipe;
}

int main(int argc,char **argv) { @autoreleasepool {
    if(argc!=6)return 2;
    gpu=MTLCreateSystemDefaultDevice();
    NSError *err=nil;
    NSString *shader=[NSString stringWithContentsOfFile:@(argv[1]) encoding:NSUTF8StringEncoding error:&err];
    library=[gpu newLibraryWithSource:shader options:nil error:&err];
    if(!library){NSLog(@"%@",err);return 1;}
    NSString *root=@(argv[2]);
    auto read=[&](NSString *suffix){
        NSData *file=[NSData dataWithContentsOfFile:[root stringByAppendingPathComponent:suffix]];
        if(!file)exit(3);
        return file;
    };
    NSData *vertices=read(@"vertices");
    NSData *indices=read(@"indices");
    NSData *keys=read(@(argv[3]));
    auto vb=[gpu newBufferWithBytes:vertices.bytes length:vertices.length options:MTLResourceStorageModeShared];
    auto ib=[gpu newBufferWithBytes:indices.bytes length:indices.length options:MTLResourceStorageModeShared];
    auto ptr=(unsigned*)ib.contents;
    for(unsigned i=0;i<ib.length/4;i++)ptr[i]+=4;
    int width=atoi(argv[4]),height=atoi(argv[5]),samples=4;
    float aspect=float(width)/height,resolution[]={float(width),float(height)};
    auto queue=[gpu newCommandQueue];
    auto depth=[MTLDepthStencilDescriptor new];
    depth.depthCompareFunction=MTLCompareFunctionLess;
    depth.depthWriteEnabled=YES;
    auto test=[gpu newDepthStencilStateWithDescriptor:depth];
    auto key=pipeline(true,1),main=pipeline(false,samples);
    auto shadow=texture(MTLPixelFormatDepth32Float,1536,1536,1,MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead);
    auto color=texture(MTLPixelFormatRGBA8Unorm,width,height,samples,MTLTextureUsageRenderTarget);
    auto zz=texture(MTLPixelFormatDepth32Float,width,height,samples,MTLTextureUsageRenderTarget);
    auto result=texture(MTLPixelFormatRGBA8Unorm,width,height,1,MTLTextureUsageRenderTarget);
    NSUInteger bytes=width*height*4;
    auto pixels=[gpu newBufferWithLength:bytes options:MTLResourceStorageModeShared];
    const int size=(9*16+8)*4;
    for(int frame=0;frame<keys.length/size;frame++) @autoreleasepool {
        const char *pose=(const char*)keys.bytes+frame*size;
        auto command=[queue commandBuffer];
        for(int p=0;p<2;p++) {
            auto pass=[MTLRenderPassDescriptor renderPassDescriptor];
            pass.depthAttachment.texture=p?zz:shadow;
            pass.depthAttachment.clearDepth=1;
            pass.depthAttachment.loadAction=MTLLoadActionClear;
            pass.depthAttachment.storeAction=p?MTLStoreActionDontCare:MTLStoreActionStore;
            if(p) {
                pass.colorAttachments[0].texture=color;
                pass.colorAttachments[0].resolveTexture=result;
                pass.colorAttachments[0].loadAction=MTLLoadActionDontCare;
                pass.colorAttachments[0].storeAction=MTLStoreActionMultisampleResolve;
            }
            auto e=[command renderCommandEncoderWithDescriptor:pass];
            [e setDepthStencilState:test];
            [e setRenderPipelineState:p?main:key];
            [e setVertexBuffer:vb offset:0 atIndex:0];
            [e setVertexBytes:pose length:size atIndex:1];
            if(p) {
                [e setVertexBytes:&aspect length:4 atIndex:2];
                [e setFragmentBytes:pose length:size atIndex:1];
                [e setFragmentBytes:&resolution length:8 atIndex:3];
                [e setFragmentTexture:shadow atIndex:0];
                [e drawPrimitives:MTLPrimitiveTypeTriangleStrip vertexStart:0 vertexCount:4];
            }
            [e drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:indices.length/4 indexType:MTLIndexTypeUInt32 indexBuffer:ib indexBufferOffset:0];
            [e endEncoding];
        }
        auto copy=[command blitCommandEncoder];
        [copy copyFromTexture:result sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0,0,0)
            sourceSize:MTLSizeMake(width,height,1) toBuffer:pixels destinationOffset:0
            destinationBytesPerRow:width*4 destinationBytesPerImage:bytes];
        [copy endEncoding];
        [command commit];
        [command waitUntilCompleted];
        if(command.error){NSLog(@"%@",command.error);return 4;}
        if(fwrite(pixels.contents,1,bytes,stdout)!=bytes) return 5;
    }
    return 0;
}}
