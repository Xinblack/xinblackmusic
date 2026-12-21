#!/usr/bin/env python3
"""Stage the Xinblack demo drop after the verified July UI/RPG overlay.

Usage: python3 apply.py JULY_UI_RPG_CANDIDATE PRIVATE_DEMO_MP3_FOLDER NEW_OUTPUT
This code-only repository overlay does not publish a site or house private masters.
"""
from hashlib import sha256
from pathlib import Path
from shutil import copytree, copy2
from tempfile import TemporaryDirectory
from subprocess import run
import sys

BASE = {'beats.html': '2dd033b2339563f3949397069555d2438fbcddc3f22cc2d0bf6f542334fec0f6', 'player.js': 'fa05102729ce837121706e4d15661245db114e31d1845254bcc4369b6a9b085f', 'visualizer.html': '81ba9e8c2f509032fc32b1b9f0e5a842dd7c6d6de06e8ed28701ec87efbacbe9'}
PATCHED = {'beats.html': 'd8828576b19a9c392f3773abac96d5bf80a9980881236a7f3524eb7cf8c63058', 'player.js': '0a56df51632d0aaec040ad4bdc6978506e3bb7768eb640bd56ffbcee82464708', 'visualizer.html': 'b3b3c27a85ce77f9b58825ed520e483f4db86789e07d492bd902197c0d2a7152'}
MEDIA = {'1250nn.mp3': 'e9367e12862e5cee3096b7aac1733d0c3180e9d2bd30cf5e34647b3a9afde567', '2223555.mp3': 'bc804112992ded65500b35bafe6ad52a85baf52c379d791d753e411648acef56', '273222.mp3': 'f9bef62dd871aa58d9e933da506a6fcdac672f4ff719add5bd5ac03eee7aabf0', '36646x.mp3': 'a66da03c2462cfe4b1d59e3aa449a295ec42a0010af027089d03aa67f08bf5f8', '888362.mp3': 'b296a947ec9a0a508ba7882cef4c9f163ebbbe57ba0d94a79d21db728d9eab28', '999aa.mp3': '3c4c2fc7eb0f8dd77fe2776493d74968be7fbf1336d12743efeb326ce0d189a3'}

PATCH = r'''--- a/beats.html
+++ b/beats.html
@@ -266,6 +266,7 @@
         <div class="catalog-title">
           <h2 id="catalog-heading">Available Beats</h2>
           <span id="beat-count">Loading</span>
+          <button class="track-play" style="width:auto;padding:5px 12px" data-demo-shuffle aria-pressed="false" type="button">Demo shuffle</button>
         </div>
         <label class="search-wrap">
           <span style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Search beats</span>
@@ -334,7 +335,7 @@
 
           var tag = document.createElement('span');
           tag.className = 'track-tag';
-          tag.textContent = track.source ? track.source + ' vault' : 'Beat vault';
+          tag.textContent = track.demoDrop ? 'New demo' : track.source ? track.source + ' vault' : 'Beat vault';
 
           var button = document.createElement('button');
           button.className = 'track-play';
--- a/player.js
+++ b/player.js
@@ -41,7 +41,13 @@
     { title: "888P", file: "888p.mp3" },
     { title: "999AC", file: "999ac.mp3" },
     { title: "999PP", file: "999pp.mp3" },
-    { title: "999YY", file: "999yy.mp3" }
+    { title: "999YY", file: "999yy.mp3" },
+    { title: "2223555", file: "assets/demo-drop/2223555.mp3", demoDrop: true },
+    { title: "273222", file: "assets/demo-drop/273222.mp3", demoDrop: true },
+    { title: "999AA", file: "assets/demo-drop/999aa.mp3", demoDrop: true },
+    { title: "888362", file: "assets/demo-drop/888362.mp3", demoDrop: true },
+    { title: "36646X", file: "assets/demo-drop/36646x.mp3", demoDrop: true },
+    { title: "1250NN", file: "assets/demo-drop/1250nn.mp3", demoDrop: true }
   ];
 
   var audio = new Audio();
@@ -53,6 +59,7 @@
   var isPlaying = false;
   var currentTrack = 0;
   var shuffleEnabled = false;
+  var demoPoolEnabled = false;
   var shuffleHistory = [];
   var bassLevel = 0, midLevel = 0, trebleLevel = 0, hiHatLevel = 0, overallLevel = 0;
   var lastSaveAt = 0;
@@ -267,6 +274,14 @@
   }
 
   function getRandomIndex() {
+    if (demoPoolEnabled) {
+      var demo = PLAYLIST.map(function(t,i) { return t.demoDrop ? i : -1; })
+        .filter(function(i) { return i >= 0 && i !== currentTrack; });
+      var recentDemo = shuffleHistory.slice(-2);
+      var fresh = demo.filter(function(i) { return recentDemo.indexOf(i) === -1; });
+      var pool = fresh.length ? fresh : demo;
+      if (pool.length) return pool[Math.floor(Math.random() * pool.length)];
+    }
     if (PLAYLIST.length <= 1) return currentTrack;
     if (PLAYLIST.length <= 3) {
       var n = currentTrack;
@@ -338,9 +353,32 @@
     loadTrack(currentTrack - 1);
   }
 
+  function toggleDemoPool(force) {
+    demoPoolEnabled = !!force;
+    if (demoPoolEnabled) toggleShuffle(true);
+    syncDemoButtons();
+  }
+  function syncDemoButtons() {
+    document.querySelectorAll('[data-demo-shuffle]').forEach(function(el) {
+      el.setAttribute('aria-pressed', String(demoPoolEnabled && shuffleEnabled));
+      el.textContent = demoPoolEnabled && shuffleEnabled ? 'Demo shuffle: ON' : 'Demo shuffle';
+    });
+  }
+  document.querySelectorAll('[data-demo-shuffle]').forEach(function(el) {
+    el.addEventListener('click', function() {
+      var enabling = !(demoPoolEnabled && shuffleEnabled);
+      toggleDemoPool(enabling);
+      if (enabling && !PLAYLIST[currentTrack].demoDrop) {
+        playNext();
+        if (!isPlaying) togglePlay();
+      }
+    });
+  });
   function toggleShuffle(force) {
     shuffleEnabled = typeof force === 'boolean' ? force : !shuffleEnabled;
+    if (!shuffleEnabled) demoPoolEnabled = false;
     updateShuffleBtn();
+    syncDemoButtons();
   }
 
   function togglePlay() {
@@ -419,6 +457,7 @@
         playing: isPlaying,
         volume: audio.volume,
         shuffle: shuffleEnabled,
+        demoPool: demoPoolEnabled,
         savedAt: Date.now()
       }));
     } catch (e) {}
@@ -443,6 +482,8 @@
       currentTrack = restoredIndex;
       audio.volume = state.volume !== undefined ? state.volume : 0.8;
       shuffleEnabled = !!state.shuffle;
+      demoPoolEnabled = shuffleEnabled && !!state.demoPool;
+      syncDemoButtons();
       els.volumeSlider.value = audio.volume;
 
       var currentFile = PLAYLIST[0].file;
@@ -522,6 +563,7 @@
     get hiHatLevel() { return hiHatLevel; },
     get overallLevel() { return overallLevel; },
     get isShuffle() { return shuffleEnabled; },
+    get isDemoPool() { return demoPoolEnabled; },
     get isPlaying() { return isPlaying; },
     get currentTrack() { return currentTrack; },
     playlist: PLAYLIST,
--- a/visualizer.html
+++ b/visualizer.html
@@ -369,7 +369,8 @@
         <button class="action-btn" id="btn-hide"><kbd>H</kbd> Hide</button>
         <button class="action-btn" id="btn-mic"><kbd>M</kbd> Mic-Warp</button>
         <button class="action-btn" id="btn-auto"><kbd>A</kbd> Auto</button>
-        <button class="action-btn" id="btn-shuffle"><kbd>S</kbd> Shuffle</button>
+        <button class="action-btn" id="btn-shuffle"><kbd>S</kbd> Shuffle FX</button>
+        <button class="action-btn" type="button" data-demo-shuffle aria-pressed="false">Demo shuffle</button>
       </div>
 
       <details class="mosh-tuning">
@@ -581,7 +582,8 @@
   uniform float uMode;       // Current mode (0-4, fractional for blending)
   uniform float uPalette;    // Current palette (0-4, fractional for blending)
   uniform float uTextureMode; // Current texture mode (0-5, fractional for blending)
-  uniform float uTextureMix;  // Texture blend amount
+  uniform float uTextureMix;
+  uniform float uSwitchGlow;  // Texture blend amount
 
   // ---- Simplex Noise ----
   vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
@@ -667,7 +669,7 @@
 
   // Smooth palette blending
   vec3 getPalette(float t, float palIdx) {
-    float idx = mod(palIdx, 5.0);
+    float idx = mod(palIdx, 8.0);
     float i0 = floor(idx);
     float frac = fract(idx);
     // Smooth crossfade
@@ -679,14 +681,20 @@
     else if (i0 < 1.5) { c0 = palFire(t); }
     else if (i0 < 2.5) { c0 = palIce(t); }
     else if (i0 < 3.5) { c0 = palVoid(t); }
-    else { c0 = palPsych(t); }
-
-    float i1 = mod(i0 + 1.0, 5.0);
+    else if (i0 < 4.5) { c0 = palPsych(t); }
+    else if (i0 < 5.5) { c0 = mix(vec3(.12,.02,.31), vec3(.99,.56,.21), .5+.5*sin(t*6.283)); }
+    else if (i0 < 6.5) { c0 = mix(vec3(.04,.16,.18), vec3(.27,.98,.74), .5+.5*cos(t*6.283)); }
+    else { c0 = mix(vec3(.29,.015,.17), vec3(.36,.65,1.), .5+.5*sin(t*6.283+1.4)); }
+
+    float i1 = mod(i0 + 1.0, 8.0);
     if (i1 < 0.5) { c1 = palNeon(t); }
     else if (i1 < 1.5) { c1 = palFire(t); }
     else if (i1 < 2.5) { c1 = palIce(t); }
     else if (i1 < 3.5) { c1 = palVoid(t); }
-    else { c1 = palPsych(t); }
+    else if (i1 < 4.5) { c1 = palPsych(t); }
+    else if (i1 < 5.5) { c1 = mix(vec3(.12,.02,.31), vec3(.99,.56,.21), .5+.5*sin(t*6.283)); }
+    else if (i1 < 6.5) { c1 = mix(vec3(.04,.16,.18), vec3(.27,.98,.74), .5+.5*cos(t*6.283)); }
+    else { c1 = mix(vec3(.29,.015,.17), vec3(.36,.65,1.), .5+.5*sin(t*6.283+1.4)); }
 
     return mix(c0, c1, blend);
   }
@@ -941,7 +949,7 @@
   }
 
   float getTextureLayer(vec2 p, vec2 uv, float texIdx) {
-    float idx = mod(texIdx, 6.0);
+    float idx = mod(texIdx, 9.0);
     float i0 = floor(idx);
     float blend = smoothstep(0.0, 1.0, fract(idx));
     float t = uTime;
@@ -952,22 +960,28 @@
     else if (i0 < 2.5) { s0 = textureHex(p, t); }
     else if (i0 < 3.5) { s0 = textureFilm(uv, t); }
     else if (i0 < 4.5) { s0 = textureRipples(p, t); }
-    else { s0 = textureCracks(p, t); }
-
-    float i1 = mod(i0 + 1.0, 6.0);
+    else if (i0 < 5.5) { s0 = textureCracks(p, t); }
+    else if (i0 < 6.5) { s0 = .5+.5*sin(21.0*p.x+13.0*p.y+5.0*sin(p.y*7.0-t*.8)+uBass*2.0); }
+    else if (i0 < 7.5) { s0 = .4+.6*abs(snoise(p*22.0+vec2(t*.09,0.0))); }
+    else { s0 = smoothstep(.09,.43,abs(fract(p.x*8.0+abs(p.y)*5.0+t*.14)-.5)); }
+
+    float i1 = mod(i0 + 1.0, 9.0);
     if (i1 < 0.5) { s1 = textureChecker(uv, t); }
     else if (i1 < 1.5) { s1 = textureWeave(p, t); }
     else if (i1 < 2.5) { s1 = textureHex(p, t); }
     else if (i1 < 3.5) { s1 = textureFilm(uv, t); }
     else if (i1 < 4.5) { s1 = textureRipples(p, t); }
-    else { s1 = textureCracks(p, t); }
+    else if (i1 < 5.5) { s1 = textureCracks(p, t); }
+    else if (i1 < 6.5) { s1 = .5+.5*sin(21.0*p.x+13.0*p.y+5.0*sin(p.y*7.0-t*.8)+uBass*2.0); }
+    else if (i1 < 7.5) { s1 = .4+.6*abs(snoise(p*22.0+vec2(t*.09,0.0))); }
+    else { s1 = smoothstep(.09,.43,abs(fract(p.x*8.0+abs(p.y)*5.0+t*.14)-.5)); }
 
     return mix(s0, s1, blend);
   }
 
   // ---- Mode Blending ----
   float getStructure(vec2 p, float angle, float r, float depth, float zScroll, vec2 cylUV, float modeIdx) {
-    float idx = mod(modeIdx, 7.0);
+    float idx = mod(modeIdx, 10.0);
     float i0 = floor(idx);
     float frac = fract(idx);
     float blend = smoothstep(0.0, 1.0, frac);
@@ -988,16 +1002,22 @@
     else if (i0 < 3.5) { s0 = fractalKaleido(p, angle, r); }
     else if (i0 < 4.5) { s0 = organicMacabre(p, angle, r); }
     else if (i0 < 5.5) { s0 = liquidSpace(p, angle, r); }
-    else { s0 = glitchStorm(p, angle, r); }
-
-    float i1 = mod(i0 + 1.0, 7.0);
+    else if (i0 < 6.5) { s0 = glitchStorm(p, angle, r); }
+    else if (i0 < 7.5) { s0 = 1.0-smoothstep(.005,.075,abs(r-(.24+.098*cos(angle*7.0-uTime*.45)+uBass*.13))); }
+    else if (i0 < 8.5) { s0 = smoothstep(.34,.89,abs(sin(p.x*18.0+6.0*sin(p.y*3.6+uTime*.65)+uMid*2.0))); }
+    else { s0 = smoothstep(.30,.92,abs(cos(r*(28.0+uBass*7.0)-angle*6.0-uTime*.72)*sin(r*34.0+angle*4.0))); }
+
+    float i1 = mod(i0 + 1.0, 10.0);
     if (i1 < 0.5) { s1 = tunnelRings(cylUV, depth, zScroll, angle); }
     else if (i1 < 1.5) { s1 = mandala(p, angle, r); }
     else if (i1 < 2.5) { s1 = spirograph(p, angle, r); }
     else if (i1 < 3.5) { s1 = fractalKaleido(p, angle, r); }
     else if (i1 < 4.5) { s1 = organicMacabre(p, angle, r); }
     else if (i1 < 5.5) { s1 = liquidSpace(p, angle, r); }
-    else { s1 = glitchStorm(p, angle, r); }
+    else if (i1 < 6.5) { s1 = glitchStorm(p, angle, r); }
+    else if (i1 < 7.5) { s1 = 1.0-smoothstep(.005,.075,abs(r-(.24+.098*cos(angle*7.0-uTime*.45)+uBass*.13))); }
+    else if (i1 < 8.5) { s1 = smoothstep(.34,.89,abs(sin(p.x*18.0+6.0*sin(p.y*3.6+uTime*.65)+uMid*2.0))); }
+    else { s1 = smoothstep(.30,.92,abs(cos(r*(28.0+uBass*7.0)-angle*6.0-uTime*.72)*sin(r*34.0+angle*4.0))); }
 
     return mix(s0, s1, blend);
   }
@@ -1059,6 +1079,10 @@
 
     // ---- Color from Palette ----
     vec3 base = getPalette(zScroll * 0.1 + a * 0.3 + uBass * 0.5, uPalette) * structure;
+
+    // A local edge sweep on track handoff; no full-screen flash.
+    float ring = 1.0-smoothstep(.014,.078,abs(r-(.15+(1.0-uSwitchGlow)*.72)));
+    base += base * ring * uSwitchGlow * .18;
 
     // Bass pulses add deep color pumping
     base += getPalette(0.5 + uBass, uPalette) * uBass * 0.3 * smoothstep(0.3, 0.0, r);
@@ -1262,6 +1286,7 @@
     uPalette: gl.getUniformLocation(prog, 'uPalette'),
     uTextureMode: gl.getUniformLocation(prog, 'uTextureMode'),
     uTextureMix: gl.getUniformLocation(prog, 'uTextureMix'),
+    uSwitchGlow: gl.getUniformLocation(prog, 'uSwitchGlow'),
   };
   gl.uniform1i(U.uPrev, 0);
 
@@ -1361,6 +1386,30 @@
      AUTO MODE ENGINE
      =================================================================== */
   let autoMode = false;
+  let lastAudibleTrack = '';
+  let switchGlow = 0;
+  function onTrackAudioReady() {
+    const player = window.XBPlayer;
+    const file = player?.playlist?.[player.currentTrack]?.file;
+    if (!autoMode || !player?.isDemoPool) {
+      lastAudibleTrack = '';
+      return;
+    }
+    if (!file || player.audio.paused || player.audio.readyState < 2 || file === lastAudibleTrack) return;
+    const firstDemo = !lastAudibleTrack;
+    autoTargetMode = firstDemo ? 7 : 7 + ((autoTargetMode >= 7 ? autoTargetMode - 7 + 1 : 0) % 3);
+    autoTargetPalette = 5 + (autoTargetMode - 7);
+    autoTargetTexture = 6 + (autoTargetMode - 7);
+    autoModeTimer = autoPaletteTimer = autoTextureTimer = 0;
+    if (firstDemo) {
+      currentMode = autoTargetMode;
+      currentPalette = autoTargetPalette;
+      currentTexture = autoTargetTexture;
+    } else {
+      switchGlow = 1;
+    }
+    lastAudibleTrack = file;
+  }
   let autoTime = 0;
   let currentMode = 0.0;
   let currentPalette = 0.0;
@@ -1371,10 +1420,10 @@
   let autoModeTimer = 0;
   let autoPaletteTimer = 0;
   let autoTextureTimer = 0;
-  const MODE_NAMES = ['Tunnel', 'Mandala', 'Spirograph', 'Fractal', 'Organic', 'Liquid', 'Glitch Storm'];
-  const TEXTURE_NAMES = ['Grid', 'Weave', 'Hex', 'Film', 'Ripples', 'Cracks'];
+  const MODE_NAMES = ['Tunnel', 'Mandala', 'Spirograph', 'Fractal', 'Organic', 'Liquid', 'Glitch Storm', 'Prism Bloom', 'Ribbon Current', 'Moire Portal'];
+  const TEXTURE_NAMES = ['Grid', 'Weave', 'Hex', 'Film', 'Ripples', 'Cracks', 'Oil Foil', 'Velvet Grain', 'Cut Glass'];
   const MODE_COUNT = MODE_NAMES.length;
-  const PALETTE_COUNT = 5;
+  const PALETTE_COUNT = 8;
   const TEXTURE_COUNT = TEXTURE_NAMES.length;
   const AUTO_MODE_MIN = 4.0;
   const AUTO_MODE_MAX = 11.0;
@@ -1405,6 +1454,9 @@
     { vel: 0.6, pix: 0.05, fb: 0.96, warp: 1.8, exp: 1.25, slide: 1.2, hue: 0.4, rot: 0.4, cplx: 0.5, glitch: 0.05, texmix: 0.65, contrast: 1.1 },
     // Mode 6: Glitch Storm
     { vel: 1.5, pix: 0.45, fb: 0.80, warp: 0.5, exp: 1.40, slide: 0.2, hue: 0.8, rot: 0.0, cplx: 0.9, glitch: 0.6, texmix: 0.75, contrast: 1.4 },
+    { vel: .58, pix: .04, fb: .89, warp: 1.14, exp: 1.36, slide: .36, hue: .02, rot: .17, cplx: .67, glitch: .03, texmix: .65, contrast: 1.25 },
+    { vel: .77, pix: .06, fb: .94, warp: 1.64, exp: 1.28, slide: .82, hue: .18, rot: .29, cplx: .73, glitch: .05, texmix: .57, contrast: 1.12 },
+    { vel: .4, pix: .02, fb: .91, warp: 1.0, exp: 1.45, slide: .24, hue: .33, rot: .08, cplx: .85, glitch: .03, texmix: .73, contrast: 1.3 },
   ];
 
   function randRange(min, max) {
@@ -1623,6 +1675,8 @@
     lastFrameTime = now;
 
     pollAudio();
+    onTrackAudioReady();
+    switchGlow *= Math.exp(-dt * 2.4);
     updateAutoMode(dt);
     enforceVisibilityControls();
 
@@ -1656,6 +1710,7 @@
     gl.uniform1f(U.uComplexity, +ui.cplx.value);
     gl.uniform1f(U.uTextureMode, currentTexture);
     gl.uniform1f(U.uTextureMix, +ui.texmix.value);
+    gl.uniform1f(U.uSwitchGlow, switchGlow);
     gl.uniform1f(U.uAudio, Math.min(1.0, audioLevel * 3.0));
     gl.uniform1f(U.uBass, Math.min(1.0, bassLevel));
     gl.uniform1f(U.uMid, Math.min(1.0, midLevel));
'''

def check(file, expected):
    return file.is_file() and sha256(file.read_bytes()).hexdigest() == expected

def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    base, media, out = (Path(a).resolve() for a in sys.argv[1:])
    if not base.is_dir() or out.exists() or out.is_relative_to(base):
        sys.exit('Use a verified input directory and a fresh separate output path.')
    for name in ('index.html','beats.html','game.html','merch.html','vault.html','mosh-ui.css'):
        if not (base/name).is_file():
            sys.exit('Incomplete July UI/RPG candidate: '+name)
    for member in base.rglob('*'):
        if member.is_symlink() or member.name in {'.git','.netlify','.npmrc','.DS_Store'} or member.name.startswith('.env'):
            sys.exit('Use a site-only archive; exclude '+str(member.relative_to(base)))
    for name, digest in BASE.items():
        if not check(base/name, digest):
            sys.exit('Unexpected July UI/RPG source bytes: '+name)
    for name, digest in MEDIA.items():
        if not check(media/name,digest):
            sys.exit('Missing or altered owner-supplied demo: '+name)
    if (base/'assets/demo-drop').exists():
        sys.exit('The destination demo folder already exists.')
    with TemporaryDirectory() as tmp:
        staged=Path(tmp)/'site'
        copytree(base, staged)
        run(['patch','--batch','--forward','--fuzz=0','-p1'],cwd=staged,input=PATCH.encode(),check=True)
        for name, digest in PATCHED.items():
            if not check(staged/name,digest):
                sys.exit('Unexpected patched result: '+name)
        audio=staged/'assets/demo-drop'
        audio.mkdir(parents=True)
        for name in MEDIA:
            copy2(media/name,audio/name)
        copytree(staged,out)
    print('Verified three code files and six private demo tracks; nothing published.')
if __name__ == '__main__':
    main()
