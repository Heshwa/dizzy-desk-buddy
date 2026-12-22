// Render the actual compiled display commands on the CAD model and a readable inset.
const {chromium}=require('../.work/npm/node_modules/playwright-core');
const path=require('node:path'),{pathToFileURL}=require('node:url'),{spawn}=require('node:child_process'),{once}=require('node:events'),fs=require('node:fs');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--enable-unsafe-swiftshader']});
 const out=path.resolve(__dirname,'../reports/M2');
 const tmp=path.resolve(__dirname,'../.work/m4');
 fs.mkdirSync(tmp,{recursive:true});
 try{
 const page=await browser.newPage({viewport:{width:1480,height:1040}});
 await page.goto(pathToFileURL(out+'/Dizzy-Studio.html').href);
 await page.waitForFunction(()=>window.dizzy!==undefined);
 await page.addStyleTag({content:'#stage{width:840px!important;height:850px!important}'});
 const run=JSON.parse(fs.readFileSync(out+'/../M2-motion.json'));
 const png=await page.evaluate(run=>{
   const c=document.createElement('canvas');c.width=1440;c.height=900;
   const g=c.getContext('2d');
   g.fillStyle='#0b232de8';g.beginPath();g.roundRect(44,54,360,284,26);g.fill();
   const line=(s,y,font,color)=>{g.font=font+'px system-ui';g.fillStyle=color;g.fillText(s,75,y,302)};
   line('WEBOTS    /    STOP & HOLD',105,'650 18','#9de3d3');
   line((run.course_delta_mm[0]/10).toFixed(3)+' cm',174,'650 48','#ffffff');
   line('Settled  ·  30 cm target',211,'500 21','#cde8e5');
   line('Peak travel   '+(run.furthest_forward_before_dance_mm/10).toFixed(2)+' cm',264,'500 20','#e1eff0');
   line('Side drift      '+(run.course_delta_mm[1]/10).toFixed(2)+' cm',296,'500 20','#e1eff0');
   return c.toDataURL().split(',')[1]
 },run);
 fs.writeFileSync(tmp+'/hold.png',Buffer.from(png,'base64'));
 const proof=await page.evaluate(async()=>{
   const c=document.createElement('canvas');c.width=1600;c.height=580;
   const g=c.getContext('2d');g.fillStyle='#dce9e8';g.fillRect(0,0,c.width,c.height);
   g.fillStyle='#17303a';g.font='650 32px system-ui';g.fillText('Dizzy    /    Display profile',40,58);
   g.textAlign='center';
   for(let i=0;i<4;i++){
     dizzy.frame(24,.4,300,-30*i,0,true);
     g.drawImage(document.querySelector('#stage canvas'),i*400,92,400,405);
     g.font='600 23px system-ui';g.fillText(['Front','30°','60°','Side'][i],i*400+200,540);
   }
   return c.toDataURL().split(',')[1]
 });
 fs.writeFileSync(out+'/Display-views.png',Buffer.from(proof,'base64'));
 for(const layout of ['Faces','Assembly']){
   const png=await page.evaluate(layout=>{
     const face=layout==='Faces',c=document.createElement('canvas');
     const w=face?190:410,h=face?190:430,cols=face?6:4;
     c.width=w*cols;c.height=h*(face?5:2);
     const g=c.getContext('2d');g.fillStyle=face?'#11272d':'#dbe9e8';g.fillRect(0,0,c.width,c.height);
     g.font='550 15px system-ui';g.textAlign='center';g.fillStyle=face?'#e1f6f1':'#1c4446';
     for(let i=0;i<(face?30:8);i++){
       const x=i%cols*w,y=Math.floor(i/cols)*h;
       dizzy.frame(face?i:24,.4,400,face?0:-45*i,face?0:i%2?14:0,face);
       if(face){
         g.save();g.beginPath();g.arc(x+w/2,y+82,73,0,2*Math.PI);g.clip();
         g.drawImage(document.getElementById('mirror'),x+w/2-73,y+9,146,146);g.restore();
       }else g.drawImage(document.querySelector('#stage canvas'),x,y,w,402);
       g.fillText(face?document.getElementById('title').textContent:(i*45+'°'),x+w/2,y+h-11);
     }
     return c.toDataURL().split(',')[1]
   },layout);
   fs.writeFileSync(out+'/'+layout+'.png',Buffer.from(png,'base64'));
 }
 if(process.argv.includes('--still'))return;
 const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','15','-vcodec','mjpeg','-i','pipe:0','-vf','fps=30,scale=in_range=full:out_range=tv,format=yuv420p','-color_range','tv','-pix_fmt','yuv420p','-c:v','libx264','-preset','fast','-crf','16','-movflags','+faststart',out+'/Expressions.mp4'],{stdio:['pipe','inherit','inherit']});
 const finished=once(ff,'close');
 for(let n=0;n<720;n++){
  const jpeg=await page.evaluate(n=>{
   const id=Math.floor(n/24), ms=n%24*1000/15;
   dizzy.frame(id,.4,(id===24?4600:0)+ms,-8+7*Math.sin(n*Math.PI/180),5,true);
   const c=window.reel||(window.reel=document.createElement('canvas'));
   c.width=1440;c.height=900;
   const g=c.getContext('2d'),bg=g.createRadialGradient(380,420,110,460,420,950);
   bg.addColorStop(0,'#f8fbf9');bg.addColorStop(1,'#c2dad5');
   g.fillStyle=bg;g.fillRect(0,0,1440,900);
   g.drawImage(document.querySelector('#stage canvas'),0,25,840,850);
   const box=(x,y,w,h,r,color)=>{g.fillStyle=color;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()};
   const label=(text,x,y,font,color)=>{g.font=font+'px system-ui';g.fillStyle=color;g.fillText(text,x,y,460)};
   box(832,95,524,710,40,'#102b32');
   g.textAlign='center';
   label('DIZZY     /     FACE LIBRARY',1094,168,'650 21','#9edbcf');
   g.save();g.beginPath();g.arc(1094,396,175,0,2*Math.PI);g.clip();
   g.drawImage(document.getElementById('mirror'),919,221,350,350);g.restore();
   label(document.getElementById('collection').textContent.toUpperCase(),1094,639,'600 21','#9edbcf');
   label(document.getElementById('title').textContent,1094,702,'650 46','#f9fdfc');
   for(let i=0;i<30;i++)box(886+i*14,751,10,6,3,i<=id?'#84f3cc':'#32525a');
   return c.toDataURL('image/jpeg',.95).split(',')[1];
  },n);
  const frame=Buffer.from(jpeg,'base64');
  if(n%120===0){fs.writeFileSync(tmp+'/face'+n+'.jpg',frame);console.log(n)}
  if(!ff.stdin.write(frame))await once(ff.stdin,'drain');
 }
 ff.stdin.end();if((await finished)[0])throw Error('ffmpeg failed');
 }finally{await browser.close()}
})();
