
(function(){
  'use strict';
  var $ = function(s){ return document.querySelector(s); };
  var $$ = function(s){ return Array.prototype.slice.call(document.querySelectorAll(s)); };
  var clamp = function(x,a,b){ return Math.min(b, Math.max(a, x)); };
  var lerp = function(a,b,p){ return a + (b-a)*p; };
  var smooth = function(a,b,x){ var p = clamp((x-a)/(b-a || 1),0,1); return p*p*(3-2*p); };
  var easeOutCubic = function(x){ return 1 - Math.pow(1-x,3); };
  var easeOutBack = function(x){ var c1=1.70158, c3=c1+1; return 1 + c3*Math.pow(x-1,3) + c1*Math.pow(x-1,2); };
  var easeInOutSine = function(x){ return -(Math.cos(Math.PI*x)-1)/2; };

  var SCENES = [
    { id:'day',    start:3.0,  end:8.2,  scroll:56,   accent:'#7cb9f7' },
    { id:'week',   start:8.2,  end:13.2, scroll:1500, accent:'#68d9cf' },
    { id:'labs',   start:13.2, end:18.0, scroll:560,  accent:'#ffab5e' },
    { id:'exams',  start:18.0, end:22.4, scroll:1020, accent:'#b49bff' },
    { id:'mine',   start:22.4, end:27.0, scroll:120,  accent:'#6fe0a8' }
  ];

  var layers = SCENES.map(function(s){ return document.querySelector('.layer[data-layer="'+s.id+'"]'); });
  var scrolls = layers.map(function(el){ return el.querySelector('.screen-scroll'); });
  var copies = $$('.copy');
  var captions = $$('.caption');
  var floatGroups = $$('.float-group');
  var floatCards = $$('.float-card');
  var glows = $$('.glow');
  var orbs = $$('.orb');
  var steps = $('#steps');
  var stepEls = $$('.step');
  var privacyCard = $('.privacy-card');
  var importNote = $('.import-note');
  var shieldMark = $('#shieldMark');
  var intro = $('#intro');
  var outro = $('#outro');
  var introPill = $('#introPill'), introLogo = $('#introLogo'), introTitle = $('#introTitle'),
      introSub = $('#introSub'), introLine = $('#introLine'), ring1 = $('#ring1'), ring2 = $('#ring2');
  var outroLogo = $('#outroLogo'), outroTitle = $('#outroTitle'), outroTag = $('#outroTag'), outroFoot = $('#outroFoot');
  var corner = $('#corner'), deviceWrap = $('#deviceWrap'), statusbar = $('#statusbar'),
      topScrim = $('#topScrim'), shine = $('#shine'), dots = $$('#dots i');
  var captionsWrap = $('#captions');
  var endFade = $('#endFade');

  SCENES.forEach(function(s,i){
    var img = scrolls[i].querySelector('img');
    var h = (img.naturalHeight || 1) * (596 / (img.naturalWidth || 1));
    s.scrollPx = Math.max(0, Math.min(s.scroll, h - 1290));
  });

  var parts = [];
  (function makeParticles(){
    var host = $('#particles');
    for (var i=0;i<26;i++){
      var el = document.createElement('i');
      var size = 1.4 + Math.random()*3.2;
      el.style.width = size+'px';
      el.style.height = size+'px';
      el.style.left = (40 + Math.random()*1000)+'px';
      el.style.top = (80 + Math.random()*1680)+'px';
      el.style.opacity = 0.1 + Math.random()*0.3;
      host.appendChild(el);
      parts.push({ el:el, x:parseFloat(el.style.left), y:parseFloat(el.style.top),
        phase:Math.random()*6.28, amp:6+Math.random()*18, base:parseFloat(el.style.opacity) });
    }
  })();

  function setCardMotion(card, inP, outP){
    card.style.opacity = inP * (1 - outP);
    card.style.transform = 'translateY(' + ((1-inP)*22 - outP*8).toFixed(2) + 'px) scale(' + (0.97 + 0.03*inP).toFixed(3) + ')';
  }

  function renderAt(t){
    // intro
    var introOut = smooth(2.55, 3.16, t);
    intro.style.opacity = 1 - introOut;
    intro.style.transform = 'scale(' + (1 + 0.035*introOut).toFixed(4) + ') translateY(' + (-24*introOut).toFixed(2) + 'px)';
    var lp = clamp(t/0.92, 0, 1);
    introLogo.style.transform = 'translate(-50%,-50%) scale(' + (0.48 + 0.52*easeOutBack(lp)).toFixed(4) + ') rotate(' + lerp(-7,0,easeOutCubic(lp)).toFixed(2) + 'deg)';
    var tp = smooth(0.3, 0.98, t);
    introTitle.style.opacity = tp;
    introTitle.style.transform = 'translateY(' + (26*(1-tp)).toFixed(2) + 'px)';
    var sp = smooth(0.62, 1.28, t);
    introSub.style.opacity = sp;
    introSub.style.transform = 'translateY(' + (18*(1-sp)).toFixed(2) + 'px)';
    var pp = smooth(0.08, 0.7, t);
    introPill.style.opacity = pp;
    introPill.style.transform = 'translateY(' + (12*(1-pp)).toFixed(2) + 'px)';
    introLine.style.width = (100 * smooth(0.85, 1.45, t)).toFixed(1) + 'px';
    var r1 = clamp(t/2.7, 0, 1), r2 = clamp((t-0.25)/2.7, 0, 1);
    ring1.style.transform = 'translate(-50%,-50%) scale(' + (0.82 + 0.55*easeOutCubic(r1)).toFixed(3) + ')';
    ring1.style.opacity = (0.5 * (1-r1)).toFixed(3);
    ring2.style.transform = 'translate(-50%,-50%) scale(' + (0.86 + 0.42*easeOutCubic(r2)).toFixed(3) + ')';
    ring2.style.opacity = (0.32 * (1-r2)).toFixed(3);

    // outro
    var outroIn = smooth(26.86, 27.62, t);
    outro.style.opacity = outroIn;
    outro.style.transform = 'scale(' + (0.965 + 0.035*easeOutCubic(outroIn)).toFixed(4) + ')';
    var olp = smooth(27.0, 27.72, t);
    outroLogo.style.transform = 'translate(-50%,-50%) scale(' + (0.72 + 0.28*easeOutBack(olp)).toFixed(4) + ')';
    var otp = smooth(27.18, 27.9, t);
    outroTitle.style.opacity = otp;
    outroTitle.style.transform = 'translateY(' + (24*(1-otp)).toFixed(2) + 'px)';
    var ogp = smooth(27.34, 28.05, t);
    outroTag.style.opacity = ogp;
    outroTag.style.transform = 'translateY(' + (18*(1-ogp)).toFixed(2) + 'px)';
    var ofp = smooth(27.52, 28.2, t);
    outroFoot.style.opacity = ofp;
    outroFoot.style.transform = 'translateY(' + (14*(1-ofp)).toFixed(2) + 'px)';

    // stage / phone
    var enterP = easeOutCubic(clamp((t-2.9)/1.22, 0, 1));
    var exitP = easeInOutSine(clamp((t-26.55)/0.76, 0, 1));
    var stageVis = clamp((t-2.9)/0.5, 0, 1) * (1-exitP);
    var y = lerp(176, 0, enterP) + Math.sin((t-3)*1.15)*4.5 + 20*exitP;
    var x = 0;
    var sc = lerp(0.9, 1, enterP) * (1 - 0.07*exitP);
    var ry = lerp(9, 0, enterP);
    var p5 = easeInOutSine(clamp((t-22.46)/1.02, 0, 1));
    x += 194*p5;
    sc *= 1 - 0.16*p5;
    y += 26*p5;
    deviceWrap.style.transform = 'translate3d(' + x.toFixed(2) + 'px,' + y.toFixed(2) + 'px,0) scale(' + sc.toFixed(4) + ') rotateY(' + ry.toFixed(3) + 'deg)';
    deviceWrap.style.opacity = clamp((t-2.9)/0.45,0,1) * (1-exitP);

    corner.style.opacity = (0.94 * stageVis).toFixed(3);

    // scenes
    var active = 0;
    for (var i=0;i<SCENES.length;i++){
      if (t >= SCENES[i].start) active = i;
    }
    var activeOpacity = 0;
    SCENES.forEach(function(s, idx){
      var dur = s.end - s.start;
      var sprog = clamp((t - s.start - 0.55)/(dur - 1.3), 0, 1);
      var eased = easeInOutSine(sprog);
      scrolls[idx].style.transform = 'translate3d(0,' + (-(s.scrollPx||0)*eased).toFixed(2) + 'px,0)';

      var inP = idx === 0 ? smooth(2.92, 3.52, t) : smooth(s.start-0.42, s.start+0.16, t);
      var outP = idx === SCENES.length-1 ? 0 : smooth(s.end-0.3, s.end+0.22, t);
      var op = inP * (1-outP);
      layers[idx].style.opacity = op;
      layers[idx].style.transform = 'translate3d(' + ((1-inP)*58 - outP*58).toFixed(2) + 'px,0,0)';
      layers[idx].style.visibility = op > 0.002 ? 'visible' : 'hidden';

      var cin = idx === 0 ? smooth(3.08, 3.72, t) : smooth(s.start+0.06, s.start+0.52, t);
      var cout = idx === SCENES.length-1 ? 0 : smooth(s.end-0.38, s.end+0.08, t);
      var cop = cin * (1-cout);
      copies[idx].style.opacity = cop;
      copies[idx].style.transform = 'translate3d(0,' + ((1-cin)*20 - cout*10).toFixed(2) + 'px,0)';

      var base = idx === 0 ? s.start+0.72 : s.start+0.52;
      var fout = smooth(s.end-0.42, s.end, t);
      floatGroups[idx].style.opacity = 1 - fout;
      floatCards[idx*2].style.opacity = 0; floatCards[idx*2+1].style.opacity = 0;
      var f1 = smooth(base, base+0.52, t);
      var f2 = smooth(base+0.14, base+0.66, t);
      setCardMotion(floatCards[idx*2], f1, fout);
      setCardMotion(floatCards[idx*2+1], f2, fout);

      var capIn = idx === 0 ? smooth(3.7, 4.25, t) : smooth(s.start+0.42, s.start+0.9, t);
      var capOut = smooth(s.end-0.35, s.end+0.02, t);
      captions[idx].style.opacity = capIn * (1-capOut);

      glows[idx].style.opacity = (op * 0.95).toFixed(3);
      orbs[idx].style.opacity = (op * 0.2).toFixed(3);
      if (idx === active) activeOpacity = op;
    });

    // scene 5 content
    var stIn = smooth(22.95, 23.4, t);
    var stOut = smooth(26.62, 27.06, t);
    steps.style.opacity = stIn * (1-stOut);
    var stepTimes = [23.05, 23.32, 23.59];
    stepEls.forEach(function(el,i){
      var p = smooth(stepTimes[i], stepTimes[i]+0.46, t);
      el.style.opacity = p;
      el.style.transform = 'translateX(' + (-22*(1-p)).toFixed(2) + 'px)';
    });
    var pcp = smooth(23.86, 24.35, t);
    privacyCard.style.opacity = pcp;
    privacyCard.style.transform = 'translateY(' + (16*(1-pcp)).toFixed(2) + 'px)';
    var inp = smooth(24.06, 24.5, t);
    importNote.style.opacity = inp;
    var shp = smooth(23.2, 24.4, t);
    shieldMark.style.opacity = (0.55 * shp * (1-stOut)).toFixed(3);

    // status bar / scrim / shine
    var activeScene = SCENES[active];
    var asp = clamp((t - activeScene.start - 0.55)/(activeScene.end - activeScene.start - 1.3), 0, 1);
    var sb = activeOpacity * (1 - smooth(0.03, 0.28, asp));
    statusbar.style.opacity = sb.toFixed(3);
    topScrim.style.opacity = (0.2 + 0.5*sb).toFixed(3);
    var shineP = clamp((t-4.35)/1.0, 0, 1);
    var shine2 = clamp((t-18.9)/0.95, 0, 1);
    var sh = Math.max(shineP > 0 && shineP < 1 ? Math.sin(shineP*Math.PI) : 0,
                      shine2 > 0 && shine2 < 1 ? Math.sin(shine2*Math.PI)*0.8 : 0);
    shine.style.opacity = (0.42*sh).toFixed(3);
    var shx = shineP < 1 ? lerp(-620, 620, easeInOutSine(shineP)) : lerp(-620, 620, easeInOutSine(shine2));
    shine.style.transform = 'translateX(' + shx.toFixed(1) + 'px) rotate(16deg)';

    // dots
    var dotsVis = clamp((t-3.2)/0.5,0,1) * (1 - smooth(26.7,27.2,t));
    $('#dots').style.opacity = dotsVis.toFixed(3);
    dots.forEach(function(d,i){ d.className = (i === active ? 'on' : ''); });

    // particles
    for (var j=0;j<parts.length;j++){
      var p = parts[j];
      p.el.style.transform = 'translate3d(' + (Math.sin(t*0.24 + p.phase)*10).toFixed(2) + 'px,' + (Math.sin(t*0.5 + p.phase)*p.amp).toFixed(2) + 'px,0)';
      p.el.style.opacity = (p.base * (0.65 + 0.35*Math.sin(t*0.7 + p.phase))).toFixed(3);
    }

    endFade.style.opacity = (0.9 * smooth(29.28, 29.96, t)).toFixed(3);
  }

  window.renderAt = renderAt;
  window.__ready = false;

  var imgs = $$('img');
  var ready = Promise.all(imgs.map(function(im){
    if (im.complete && im.naturalWidth) return Promise.resolve();
    return new Promise(function(res){ im.addEventListener('load', res, {once:true}); im.addEventListener('error', res, {once:true}); });
  }));
  Promise.all([ready, document.fonts ? document.fonts.ready : Promise.resolve()]).then(function(){
    SCENES.forEach(function(s,i){
      var img = scrolls[i].querySelector('img');
      var h = (img.naturalHeight || 1) * (596 / (img.naturalWidth || 1));
      s.scrollPx = Math.max(0, Math.min(s.scroll, h - 1290));
    });
    renderAt(0);
    window.__ready = true;
  });
})();
