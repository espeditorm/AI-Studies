// Uso: node exportar.cjs <index.html> <saida.mp4>          exporta o vídeo 1080x1920 com som
//      node exportar.cjs <index.html> <grade.png> --grade  um quadro por cena, para conferir
const {chromium}=require('playwright'),fs=require('fs'),os=require('os'),path=require('path'),{execFileSync:run}=require('child_process');
(async()=>{
  const [,,html,out,flag]=process.argv,tmp=fs.mkdtempSync(path.join(os.tmpdir(),'filme-'));
  const b=await chromium.launch();
  const open=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e.message);process.exitCode=1});
    await p.goto('file://'+path.resolve(html));await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>filme.hide());return p};
  const p0=await open(),info=await p0.evaluate(()=>({FPS:filme.FPS,FRAMES:filme.FRAMES,starts:filme.starts,TOTAL:filme.TOTAL}));
  const shot=async(p,f,name)=>{await p.evaluate(f=>filme.draw(f),f);await p.screenshot({path:path.join(tmp,name),type:'jpeg',quality:95})};
  const num=i=>String(i).padStart(4,'0')+'.jpg';
  if(flag==='--grade'){
    let n=0;for(let i=0;i<info.starts.length;i++){const s=info.starts[i],e=info.starts[i+1]??info.TOTAL;for(const q of [.2,.85])await shot(p0,Math.floor((s+(e-s)*q)*info.FPS),num(n++))}
    run('ffmpeg',['-v','error','-y','-i',path.join(tmp,'%04d.jpg'),'-vf',`scale=405:-1,tile=4x${Math.ceil(n/4)}:padding=10`,'-frames:v','1',out]);
  }else{
    const N=3,pages=[p0,...await Promise.all(Array.from({length:N-1},open))];
    await Promise.all(pages.map(async(p,k)=>{for(let f=k;f<info.FRAMES;f+=N)await shot(p,f,num(f))}));
    const pcm=Int16Array.from(await p0.evaluate(()=>filme.wav()));fs.writeFileSync(path.join(tmp,'a.raw'),Buffer.from(pcm.buffer));
    run('ffmpeg',['-v','error','-y','-framerate',String(info.FPS),'-i',path.join(tmp,'%04d.jpg'),'-f','s16le','-ar','44100','-ac','1','-i',path.join(tmp,'a.raw'),'-r','24','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',out]);
  }
  await b.close();fs.rmSync(tmp,{recursive:true});
})();
