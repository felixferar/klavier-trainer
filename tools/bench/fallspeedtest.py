"""v5.82 Vergleich im gleichen Rhythmus wie das Video (Felix 28.11., Snowman): die Fallgeschwindigkeit wird beim Umwandeln aus barDelay gespeichert
(video.fall) und im Vergleich benutzt; unplausible Messungen (< 0,08 Höhen/s) werden verworfen. Zahlen aus der Snowman-Diagnose 28.11. 13:59."""
import sys,asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await br.new_page(viewport={'width':420,'height':800});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+sys.argv[1]);await pg.wait_for_timeout(500);await pg.evaluate("localStorage.clear()")
        r=await pg.evaluate("""async()=>{const o={};
          scanRows={yA:0.7078,yB:0.8877,yC:0.6328,yT:0.6678};SCAN.natArgs={rows:[0.7078,0.8877,0.6328,0.2842,0.2888,0.2934,0.298]};SCAN.barDelay=1.597;o.fall=fallSpeed();
          SCAN.barDelay=null;o.none=fallSpeed();
          const lo=48,n=20,kx=[];for(let i=0;i<n;i++)kx.push(0.05+i*0.9/n);const geo={x:[kx[0],kx[n-1]],kw:0.06,yT:0.6678,yA:0.7078,yB:0.8877,yC:0.6328,sh:0,kx,ar:2.3531};
          const notes=[];for(let i=0;i<20;i++)notes.push({m:57+i%5,start:1+i*0.5,dur:0.4,hand:'R'});
          const it={id:'t1',type:'midi',title:'T',data:b64FromBuf(writeMidi(notes)),fromYT:'abcdefghijk',video:{v:2,src:'yt',start:0,first:6.45,keys:[lo,lo+n-1],geo,fall:0.2402}};LIB=[it];
          window.openYT=(it,a,c)=>{cmpMode(!!CMP);show('yt')};ytp={getCurrentTime:()=>6.45,getDuration:()=>100,pauseVideo(){},seekTo(){},setPlaybackRate(){},playVideo(){},getPlayerState:()=>2};
          openCompare(it);o.cmpFall=CMP.fall;o.speed=CMP.speed;cmpDraw();
          const V=$('#cmpCv').getBoundingClientRect();o.pps=CMP.hit.pps;o.ppsExp=0.2402*cmpVidH(geo,V.width,V.height);
          o.bad=cmpSpeedNotes([],[],0,geo,100,100);
          return o}""")
        print(r,errs)
        ok=(abs(r['fall']-0.2402)<0.001 and r['none'] is None and abs(r['cmpFall']-0.2402)<1e-6 and r['speed'] is None and abs(r['pps']-r['ppsExp'])<0.01 and r['pps']>0 and not errs)
        print('OK' if ok else 'FAIL');sys.exit(0 if ok else 1)
asyncio.run(main())
