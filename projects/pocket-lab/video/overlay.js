exports.css = `
:root{--plg:#3df0b0;--plo:#ffb454}
*{box-sizing:border-box}
#pl-cursor{position:fixed;left:0;top:0;z-index:2147483647;width:28px;height:28px;margin:-14px 0 0 -14px;pointer-events:none;opacity:0;transition:opacity .35s ease}
#pl-cursor .dot{position:absolute;left:50%;top:50%;width:7px;height:7px;margin:-3.5px 0 0 -3.5px;border-radius:50%;background:#dffff7;box-shadow:0 0 12px rgba(61,240,176,.95)}
#pl-cursor .ring{position:absolute;inset:0;border:1.5px solid rgba(61,240,176,.75);border-radius:50%;transition:transform .12s ease,background .12s ease}
#pl-cursor.down .ring{transform:scale(.72);background:rgba(61,240,176,.18)}
.pl-ripple{position:fixed;z-index:2147483646;width:16px;height:16px;margin:-8px 0 0 -8px;border:2px solid rgba(61,240,176,.85);border-radius:50%;pointer-events:none;animation:plrip .65s ease-out forwards}
@keyframes plrip{to{transform:scale(3.2);opacity:0}}
.pl-hot{outline:2px solid rgba(61,240,176,.9)!important;outline-offset:3px!important;border-radius:8px!important;transition:outline-color .2s}
#pl-hud{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:2147482000;display:flex;align-items:center;gap:16px;max-width:1380px;padding:13px 22px;border:1px solid rgba(61,240,176,.22);border-radius:14px;background:rgba(5,10,12,.88);backdrop-filter:blur(12px);box-shadow:0 14px 44px rgba(0,0,0,.55);color:#eafff7;font-family:"Microsoft YaHei","PingFang SC",sans-serif;opacity:0;transition:opacity .35s ease}
#pl-hud.on{opacity:1}
#pl-hud .tag{flex:none;font-family:Consolas,monospace;font-size:13px;letter-spacing:.1em;color:var(--plg);border-right:1px solid rgba(61,240,176,.25);padding-right:16px;white-space:nowrap}
#pl-hud .cap{font-size:19px;line-height:1.45;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#pl-steps{position:fixed;left:50%;top:76px;transform:translateX(-50%);z-index:2147482000;display:flex;gap:10px;font-family:"Microsoft YaHei",sans-serif;opacity:0;transition:opacity .3s ease}
#pl-steps.on{opacity:1}
#pl-steps .step{padding:9px 16px;border-radius:999px;border:1px solid rgba(160,195,205,.2);background:rgba(5,10,12,.82);color:rgba(185,210,218,.6);font-size:15px;letter-spacing:.02em;white-space:nowrap;transition:all .3s ease}
#pl-steps .step.on{border-color:rgba(61,240,176,.75);color:#eafff7;background:rgba(9,40,32,.92);box-shadow:0 0 18px rgba(61,240,176,.25)}
#pl-intro,#pl-outro,#pl-shot{position:fixed;inset:0;z-index:2147483000;display:none;font-family:"Microsoft YaHei","PingFang SC",sans-serif;color:#eafff7;overflow:hidden}
#pl-intro{background:#05080a;align-items:center;justify-content:center;opacity:1;transition:opacity .75s ease}
#pl-intro.pl-out{opacity:0}
.pl-grid{position:absolute;inset:0;background-image:linear-gradient(rgba(61,240,176,.055) 1px,transparent 1px),linear-gradient(90deg,rgba(61,240,176,.055) 1px,transparent 1px);background-size:52px 52px;mask-image:radial-gradient(ellipse 70% 65% at 50% 48%,#000 20%,transparent 78%)}
.pl-glow{position:absolute;left:50%;top:46%;width:1200px;height:760px;transform:translate(-50%,-50%);background:radial-gradient(ellipse,rgba(29,150,112,.24),rgba(8,30,24,.1) 45%,transparent 70%);filter:blur(10px)}
.pl-wrap{position:relative;text-align:center;z-index:2}
.pl-brandline{display:flex;align-items:center;justify-content:center;gap:14px;color:var(--plg);font-family:Consolas,monospace;font-size:14px;letter-spacing:.32em;margin-bottom:34px;animation:plup .8s .1s both}
.pl-logo{width:44px;height:44px;color:var(--plg);filter:drop-shadow(0 0 12px rgba(61,240,176,.35))}
.pl-kicker{display:inline-flex;align-items:center;gap:9px;padding:8px 18px;border:1px solid rgba(61,240,176,.28);border-radius:999px;background:rgba(7,23,19,.6);font-size:15px;letter-spacing:.12em;color:#a9f3dc;animation:plup .8s .2s both}
.pl-kicker i{width:7px;height:7px;border-radius:50%;background:var(--plo);box-shadow:0 0 12px var(--plo)}
#pl-intro h1{font-size:136px;line-height:1;margin:30px 0 22px;font-weight:800;letter-spacing:.08em;background:linear-gradient(180deg,#ffffff 12%,#bff9e8 58%,#66d9b8 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 10px 40px rgba(29,150,112,.25));animation:plup 1s .32s both}
.pl-sub{font-size:30px;letter-spacing:.12em;color:#b9d8d0;margin:0 0 34px;animation:plup .9s .46s both}
.pl-chips{display:flex;gap:12px;justify-content:center;animation:plup .9s .6s both}
.pl-chips span{padding:9px 18px;border:1px solid rgba(61,240,176,.18);background:rgba(8,20,18,.7);border-radius:8px;font-size:16px;color:#9ec4bb;letter-spacing:.05em}
.pl-url{margin-top:40px;font-family:Consolas,monospace;font-size:16px;letter-spacing:.14em;color:#5f8d83;animation:plup .9s .74s both}
.pl-wave{position:absolute;left:0;bottom:40px;width:100%;height:220px;opacity:.55;z-index:1}
.pl-wave path{fill:none;stroke:rgba(61,240,176,.55);stroke-width:2;stroke-dasharray:2600;stroke-dashoffset:2600;animation:pldraw 2.6s .35s ease-out forwards;filter:drop-shadow(0 0 8px rgba(61,240,176,.35))}
@keyframes plup{from{opacity:0;transform:translateY(26px)}to{opacity:1;transform:none}}
@keyframes pldraw{to{stroke-dashoffset:0}}
#pl-outro{background:#05080a;align-items:center;justify-content:center}
#pl-outro .pl-glow{top:50%}
.pl-outro-grid{position:relative;z-index:2;display:flex;align-items:center;gap:110px}
.pl-outro-left h1{font-size:104px;margin:20px 0 16px;font-weight:800;letter-spacing:.06em;background:linear-gradient(180deg,#fff,#a9f3dc);-webkit-background-clip:text;background-clip:text;color:transparent}
.pl-outro-left .pl-sub{font-size:28px;margin-bottom:26px}
.pl-outro-left .pl-url{margin-top:26px;font-size:17px;color:#8fd8c5}
.pl-qr-card{width:340px;padding:20px 20px 16px;background:#eafff7;border-radius:18px;box-shadow:0 24px 70px rgba(0,0,0,.5),0 0 60px rgba(61,240,176,.12);text-align:center;animation:plup 1s .3s both}
.pl-qr-card img{width:300px;height:300px;display:block;margin:0 auto;border-radius:6px}
.pl-qr-card span{display:block;margin-top:10px;font-size:15px;letter-spacing:.22em;color:#0d3a30;font-weight:700}
.pl-foot{position:absolute;left:0;right:0;bottom:54px;text-align:center;font-size:16px;letter-spacing:.28em;color:#5f8d83;z-index:2}
#pl-shot{background:rgba(3,6,8,.94);align-items:center;justify-content:center;flex-direction:column;gap:22px;backdrop-filter:blur(8px)}
#pl-shot img{max-width:84vw;max-height:76vh;border:1px solid rgba(61,240,176,.35);border-radius:12px;box-shadow:0 30px 90px rgba(0,0,0,.65),0 0 60px rgba(61,240,176,.08)}
.pl-shot-cap{font-size:20px;letter-spacing:.06em;color:#b9d8d0;padding:12px 24px;border:1px solid rgba(61,240,176,.2);border-radius:999px;background:rgba(5,10,12,.8)}
`;

exports.overlayHTML = (QR) => `
<div id="pl-cursor"><div class="ring"></div><div class="dot"></div></div>
<div id="pl-hud"><span class="tag" id="pl-tag"></span><span class="cap" id="pl-cap"></span></div>
<div id="pl-steps"><span class="step" data-s="1">① 调密 · 20 ms/div</span><span class="step" data-s="2">② STOP · 冻结深存储</span><span class="step" data-s="3">③ 调疏 · 0.5 ms/div</span></div>
<div id="pl-intro">
  <div class="pl-grid"></div><div class="pl-glow"></div>
  <div class="pl-wrap">
    <div class="pl-brandline"><svg class="pl-logo" viewBox="0 0 40 40"><path d="M3 21c3.2 0 3.6-11 7-11s4.1 20 7.4 20 4.1-20 7.4-20 3.8 11 6.6 11H37" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg><span>POCKET LAB</span></div>
    <div class="pl-kicker"><i></i>1024 造物挑战 · 网页应用</div>
    <h1>口袋实验室</h1>
    <p class="pl-sub">浏览器里的示波器 · 频谱仪 · 双通道信号源</p>
    <div class="pl-chips"><span>真实示波器流程</span><span>频谱 / 李萨如</span><span>通信原理</span><span>一键导出</span></div>
    <div class="pl-url">pocket-lab.app.workbuddy.host</div>
  </div>
  <svg class="pl-wave" viewBox="0 0 1920 220" preserveAspectRatio="none"><path d="M0 110 C 60 20, 120 20, 180 110 S 300 200, 360 110 S 480 20, 540 110 S 660 200, 720 110 S 840 20, 900 110 S 1020 200, 1080 110 S 1200 20, 1260 110 S 1380 200, 1440 110 S 1560 20, 1620 110 S 1740 200, 1800 110 S 1890 40, 1920 110"/></svg>
</div>
<div id="pl-outro">
  <div class="pl-grid"></div><div class="pl-glow"></div>
  <div class="pl-outro-grid">
    <div class="pl-outro-left">
      <div class="pl-kicker"><i></i>1024 造物挑战 · 网页应用</div>
      <h1>口袋实验室</h1>
      <p class="pl-sub">把实验室装进口袋里</p>
      <div class="pl-chips"><span>示波器</span><span>频谱</span><span>李萨如</span><span>信号源</span><span>通信协议</span></div>
      <div class="pl-url">pocket-lab.app.workbuddy.host</div>
    </div>
    <div class="pl-qr-card"><img src="data:image/png;base64,${QR}" alt="扫码打开"><span>扫码打开</span></div>
  </div>
  <div class="pl-foot">浏览器打开就能做实验 · 所有计算都在本地完成</div>
</div>
<div id="pl-shot"><img id="pl-shot-img" alt="导出的实验记录"><div class="pl-shot-cap">导出的实验记录 · 波形 + 频率 / 周期 / Vpp / RMS / 占空比</div></div>
`;
