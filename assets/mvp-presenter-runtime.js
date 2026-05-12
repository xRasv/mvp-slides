/* MVP Slides presenter runtime.
 * Adapted from html-ppt's speaker-notes/presenter-mode behavior.
 *
 * Features:
 * - N: current-slide notes drawer
 * - S: presenter popup with current preview, next preview, speaker notes, timer
 * - ?preview=N: iframe preview mode used by the presenter popup
 * - BroadcastChannel sync between audience and presenter windows
 *
 * Works with any deck using .slide elements and notes in
 * .notes, aside.notes, or .speaker-notes.
 */
(function () {
  "use strict";

  if (window.__MVPSlidesPresenterRuntime) return;
  window.__MVPSlidesPresenterRuntime = true;

  function ready(fn) {
    if (document.readyState !== "loading") fn();
    else document.addEventListener("DOMContentLoaded", fn);
  }

  function injectStyles() {
    if (document.getElementById("mvp-presenter-runtime-style")) return;
    var style = document.createElement("style");
    style.id = "mvp-presenter-runtime-style";
    style.textContent = [
      ".notes, aside.notes, .speaker-notes{display:none!important}",
      ".mvp-notes-overlay{position:fixed;left:0;right:0;bottom:0;max-height:42vh;overflow:auto;z-index:99999;padding:20px 32px;background:rgba(13,17,23,.96);color:#e6edf3;border-top:1px solid rgba(255,255,255,.12);box-shadow:0 -18px 48px rgba(0,0,0,.35);font:16px/1.65 system-ui,-apple-system,Segoe UI,sans-serif;transform:translateY(105%);transition:transform .25s ease}",
      ".mvp-notes-overlay.open{transform:translateY(0)}",
      ".mvp-notes-overlay p{margin:0 0 .65em}",
      ".mvp-notes-overlay strong{color:#f0883e}",
      ".mvp-notes-overlay em{color:#58a6ff;font-style:normal}",
      ".mvp-progress{position:fixed;left:0;right:0;bottom:0;height:3px;z-index:99998;background:transparent}",
      ".mvp-progress>span{display:block;height:100%;width:0;background:currentColor;transition:width .2s ease}",
      "html[data-mvp-preview='1'],body[data-mvp-preview='1']{overflow:hidden!important}",
      "@media (prefers-reduced-motion:reduce){.mvp-notes-overlay{transition:none}}"
    ].join("\n");
    document.head.appendChild(style);
  }

  function previewIndex() {
    var match = /[?&]preview=(\d+)/.exec(location.search || "");
    return match ? parseInt(match[1], 10) - 1 : -1;
  }

  function slideTitle(slide, i) {
    var heading = slide.querySelector("h1,h2,h3");
    return (
      slide.getAttribute("data-title") ||
      (heading ? heading.textContent : "") ||
      "Slide " + (i + 1)
    ).trim();
  }

  function noteHtml(slide) {
    var note = slide.querySelector(".notes, aside.notes, .speaker-notes");
    return note ? note.innerHTML : "";
  }

  function parseHash() {
    var match = /^#\/(\d+)/.exec(location.hash || "");
    return match ? Math.max(0, parseInt(match[1], 10) - 1) : 0;
  }

  function closestSlideIndex(slides, fallback) {
    var active = document.querySelector(".slide.is-active,.slide.active");
    if (active) {
      var activeIndex = slides.indexOf(active);
      if (activeIndex >= 0) return activeIndex;
    }

    var center = window.innerHeight / 2;
    var best = fallback || 0;
    var bestDistance = Infinity;
    slides.forEach(function (slide, i) {
      var rect = slide.getBoundingClientRect();
      var distance = Math.abs(rect.top + rect.height / 2 - center);
      if (distance < bestDistance) {
        bestDistance = distance;
        best = i;
      }
    });
    return best;
  }

  function plainDeckUrl() {
    return location.href.split("#")[0].split("?")[0];
  }

  ready(function () {
    var slides = Array.prototype.slice.call(document.querySelectorAll(".slide"));
    if (!slides.length) return;

    injectStyles();

    var pidx = previewIndex();
    if (pidx >= 0 && pidx < slides.length) {
      document.documentElement.setAttribute("data-mvp-preview", "1");
      document.body.setAttribute("data-mvp-preview", "1");

      function showPreview(n) {
        slides.forEach(function (slide, i) {
          var active = i === n;
          slide.classList.toggle("is-active", active);
          slide.classList.toggle("active", active);
          slide.classList.toggle("visible", active);
          slide.style.display = active ? "" : "none";
          if (active) {
            slide.style.opacity = "1";
            slide.style.visibility = "visible";
            slide.style.transform = "none";
          }
        });
      }

      showPreview(pidx);
      document.querySelectorAll(".progress-bar,.mvp-progress,.mvp-notes-overlay,.nav-dots,.overview,.notes,aside.notes,.speaker-notes").forEach(function (el) {
        el.style.display = "none";
      });

      window.addEventListener("message", function (event) {
        if (!event.data) return;
        if (event.data.type === "preview-goto") {
          var n = parseInt(event.data.idx, 10);
          if (n >= 0 && n < slides.length) showPreview(n);
        }
      });

      try {
        window.parent && window.parent.postMessage({ type: "preview-ready" }, "*");
      } catch (err) {}
      return;
    }

    var idx = Math.min(slides.length - 1, parseHash());
    var channelName = "mvp-slides-presenter:" + location.pathname;
    var bc = null;
    try {
      bc = new BroadcastChannel(channelName);
    } catch (err) {}

    var overlay = document.querySelector(".mvp-notes-overlay");
    if (!overlay) {
      overlay = document.createElement("div");
      overlay.className = "mvp-notes-overlay";
      overlay.setAttribute("role", "dialog");
      overlay.setAttribute("aria-label", "Speaker notes");
      document.body.appendChild(overlay);
    }

    var progress = document.querySelector(".progress-bar");
    if (!progress) {
      progress = document.createElement("div");
      progress.className = "mvp-progress";
      progress.innerHTML = "<span></span>";
      document.body.appendChild(progress);
    }
    var progressFill = progress.querySelector("span");

    function setActive(n, options) {
      options = options || {};
      n = Math.max(0, Math.min(slides.length - 1, n));
      idx = n;

      slides.forEach(function (slide, i) {
        slide.classList.toggle("is-active", i === n);
        slide.classList.toggle("active", i === n);
        slide.classList.toggle("visible", i === n);
        slide.classList.toggle("is-prev", i < n);
      });

      overlay.innerHTML = noteHtml(slides[n]) || "<p>No speaker notes for this slide.</p>";
      if (progressFill) progressFill.style.width = ((n + 1) / slides.length) * 100 + "%";

      if (options.scroll !== false && slides[n].scrollIntoView) {
        slides[n].scrollIntoView({ block: "start", behavior: options.smooth ? "smooth" : "instant" });
      }

      var hash = "#/" + (n + 1);
      if (location.hash !== hash && options.hash !== false) {
        history.replaceState(null, "", hash);
      }

      if (!options.remote && bc) bc.postMessage({ type: "go", idx: n });
    }

    function toggleNotes(force) {
      var open = force === undefined ? !overlay.classList.contains("open") : !!force;
      overlay.classList.toggle("open", open);
      if (open) overlay.innerHTML = noteHtml(slides[idx]) || "<p>No speaker notes for this slide.</p>";
    }

    var presenterWin = null;

    function openPresenterWindow() {
      idx = closestSlideIndex(slides, idx);
      setActive(idx, { scroll: false, hash: true });

      if (presenterWin && !presenterWin.closed) {
        presenterWin.focus();
        return;
      }

      var meta = slides.map(function (slide, i) {
        return {
          title: slideTitle(slide, i),
          notes: noteHtml(slide)
        };
      });

      presenterWin = window.open("", "mvp-slides-presenter", "width=1280,height=820,menubar=no,toolbar=no");
      if (!presenterWin) {
        alert("Allow popups to use presenter view.");
        return;
      }

      presenterWin.document.open();
      presenterWin.document.write(buildPresenterHtml(plainDeckUrl(), meta, idx, channelName, location.pathname));
      presenterWin.document.close();
    }

    function buildPresenterHtml(deckUrl, meta, startIdx, channel, pathKey) {
      var metaJson = JSON.stringify(meta);
      var urlJson = JSON.stringify(deckUrl);
      var channelJson = JSON.stringify(channel);
      var storageJson = JSON.stringify("mvp-slides-presenter:" + pathKey);
      var startJson = JSON.stringify(startIdx);

      return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Presenter View</title>
<style>
*{box-sizing:border-box}html,body{width:100%;height:100%;margin:0;overflow:hidden;background:#1a1d24;color:#e6edf3;font-family:system-ui,-apple-system,Segoe UI,sans-serif}
#stage{position:absolute;inset:0 0 34px 0;overflow:hidden}
.pcard{position:absolute;display:flex;flex-direction:column;min-width:180px;min-height:100px;overflow:hidden;background:#0d1117;border:1px solid rgba(255,255,255,.12);border-radius:12px;box-shadow:0 8px 32px rgba(0,0,0,.45)}
.pcard.dragging,.pcard.resizing{z-index:9999;border-color:#58a6ff;box-shadow:0 16px 48px rgba(0,0,0,.6)}
.head{display:flex;align-items:center;gap:10px;flex:0 0 auto;padding:8px 12px;background:rgba(255,255,255,.045);border-bottom:1px solid rgba(255,255,255,.07);cursor:move;user-select:none}
.dot{width:8px;height:8px;border-radius:50%;background:var(--dot,#58a6ff)}.title{flex:1;color:#8b949e;font-size:11px;font-weight:800;letter-spacing:.14em;text-transform:uppercase}.meta{color:#6e7681;font-size:11px}
.body{position:relative;flex:1;min-height:0;overflow:hidden}.preview .body{background:#000}.preview iframe{position:absolute;top:0;left:0;width:1920px;height:1080px;border:0;transform-origin:top left;background:transparent;pointer-events:none}
.notes .body{padding:16px 20px;overflow:auto;color:#d0d7de;font-size:18px;line-height:1.75}.notes .body p{margin:0 0 .7em}.notes strong{color:#f0883e}.notes em{color:#58a6ff;font-style:normal}.empty{color:#6e7681;font-style:italic}
.timer .body{display:flex;flex-direction:column;justify-content:center;gap:14px;padding:18px 20px}.time{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:42px;font-weight:800;color:#3fb950}.count{color:#8b949e}.count b{color:#e6edf3}.controls{display:flex;gap:8px;flex-wrap:wrap}button{font:inherit;cursor:pointer;border-radius:6px;border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.06);color:#e6edf3;padding:6px 12px}button:hover{border-color:#58a6ff;background:rgba(88,166,255,.14)}
.resize{position:absolute;right:0;bottom:0;width:18px;height:18px;cursor:nwse-resize;background:linear-gradient(135deg,transparent 50%,rgba(255,255,255,.3) 50%,rgba(255,255,255,.3) 60%,transparent 60%,transparent 70%,rgba(255,255,255,.3) 70%,rgba(255,255,255,.3) 80%,transparent 80%)}
.end{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:#484f58;font-size:14px;letter-spacing:.12em}
.hint{position:fixed;left:0;right:0;bottom:0;display:flex;align-items:center;gap:18px;height:34px;padding:0 16px;background:rgba(0,0,0,.6);border-top:1px solid rgba(255,255,255,.08);color:#8b949e;font-size:11px}.hint kbd{padding:1px 6px;border-radius:3px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.1);color:#e6edf3}.hint button{margin-left:auto;padding:3px 10px;color:#8b949e}
body.dragging *{user-select:none!important}body.dragging iframe{pointer-events:none!important}
</style>
</head>
<body>
<div id="stage">
  <section class="pcard preview" id="cur" style="--dot:#58a6ff"><div class="head" data-drag><span class="dot"></span><span class="title">Current</span><span class="meta" id="curMeta"></span></div><div class="body"><iframe id="curFrame"></iframe></div><div class="resize" data-resize></div></section>
  <section class="pcard preview" id="next" style="--dot:#bc8cff"><div class="head" data-drag><span class="dot"></span><span class="title">Next</span><span class="meta" id="nextMeta"></span></div><div class="body"><iframe id="nextFrame"></iframe></div><div class="resize" data-resize></div></section>
  <section class="pcard notes" id="notesCard" style="--dot:#f0883e"><div class="head" data-drag><span class="dot"></span><span class="title">Speaker Script</span></div><div class="body" id="notesBody"></div><div class="resize" data-resize></div></section>
  <section class="pcard timer" id="timer" style="--dot:#3fb950"><div class="head" data-drag><span class="dot"></span><span class="title">Timer</span></div><div class="body"><div class="time" id="time">00:00</div><div class="count">Slide <b id="count"></b></div><div class="controls"><button id="prev">Prev</button><button id="nextBtn">Next</button></div></div><div class="resize" data-resize></div></section>
</div>
<div class="hint"><span><kbd>Left/Right</kbd> navigate</span><span><kbd>Esc</kbd> close</span><span>Drag card headers. Resize from bottom-right.</span></div>
<script>
(function(){
var meta=${metaJson},deckUrl=${urlJson},idx=${startJson},storageKey=${storageJson};
var bc=null;try{bc=new BroadcastChannel(${channelJson});}catch(e){}
var curFrame=document.getElementById("curFrame"),nextFrame=document.getElementById("nextFrame"),notesBody=document.getElementById("notesBody"),curMeta=document.getElementById("curMeta"),nextMeta=document.getElementById("nextMeta"),count=document.getElementById("count"),time=document.getElementById("time");
var ready={cur:false,next:false};
function defaults(){var w=innerWidth,h=innerHeight-34,m=Math.round(w*.55);return{cur:{x:16,y:16,w:m-24,h:Math.round(h*.62)-16},next:{x:m+8,y:16,w:w-m-24,h:Math.round(h*.42)-16},notesCard:{x:m+8,y:Math.round(h*.42)+8,w:w-m-24,h:h-Math.round(h*.42)-16},timer:{x:16,y:Math.round(h*.62)+8,w:m-24,h:h-Math.round(h*.62)-16}}}
function apply(l){Object.keys(l).forEach(function(id){var el=document.getElementById(id),v=l[id];if(el&&v){el.style.left=v.x+"px";el.style.top=v.y+"px";el.style.width=v.w+"px";el.style.height=v.h+"px"}});scaleAll()}
function read(){try{return JSON.parse(localStorage.getItem(storageKey))||defaults()}catch(e){return defaults()}}
function save(){var l={};["cur","next","notesCard","timer"].forEach(function(id){var el=document.getElementById(id);l[id]={x:parseInt(el.style.left,10)||0,y:parseInt(el.style.top,10)||0,w:parseInt(el.style.width,10)||300,h:parseInt(el.style.height,10)||200}});try{localStorage.setItem(storageKey,JSON.stringify(l))}catch(e){}}
function scaleFrame(f){if(!f||f.style.display==="none")return;var b=f.parentElement,cw=b.clientWidth,ch=b.clientHeight,s=Math.min(cw/1920,ch/1080),sw=1920*s,sh=1080*s;f.style.transform="scale("+s+")";f.style.left=Math.max(0,(cw-sw)/2)+"px";f.style.top=Math.max(0,(ch-sh)/2)+"px"}
function scaleAll(){scaleFrame(curFrame);scaleFrame(nextFrame)}
addEventListener("resize",scaleAll);
function dragSetup(sel,kind){document.querySelectorAll(sel).forEach(function(h){h.addEventListener("mousedown",function(e){if(e.button!==0)return;var c=h.closest(".pcard");e.preventDefault();c.classList.add(kind);document.body.classList.add("dragging");var sx=e.clientX,sy=e.clientY,sl=parseInt(c.style.left,10)||0,st=parseInt(c.style.top,10)||0,sw=parseInt(c.style.width,10)||c.offsetWidth,sh=parseInt(c.style.height,10)||c.offsetHeight;function move(ev){if(kind==="dragging"){c.style.left=Math.max(0,sl+ev.clientX-sx)+"px";c.style.top=Math.max(0,st+ev.clientY-sy)+"px"}else{c.style.width=Math.max(180,sw+ev.clientX-sx)+"px";c.style.height=Math.max(100,sh+ev.clientY-sy)+"px";scaleAll()}}function up(){c.classList.remove(kind);document.body.classList.remove("dragging");removeEventListener("mousemove",move);removeEventListener("mouseup",up);save()}addEventListener("mousemove",move);addEventListener("mouseup",up)})})}
dragSetup("[data-drag]","dragging");dragSetup("[data-resize]","resizing");
addEventListener("message",function(e){if(!e.data||e.data.type!=="preview-ready")return;if(e.source===curFrame.contentWindow){ready.cur=true;post(curFrame,idx)}if(e.source===nextFrame.contentWindow){ready.next=true;post(nextFrame,Math.min(idx+1,meta.length-1))}scaleAll()});
function post(f,n){try{f.contentWindow.postMessage({type:"preview-goto",idx:n},"*")}catch(e){}}
function update(n,remote){idx=Math.max(0,Math.min(meta.length-1,n));if(ready.cur)post(curFrame,idx);curMeta.textContent=(idx+1)+"/"+meta.length;if(idx+1<meta.length){nextFrame.style.display="";var end=document.querySelector("#next .end");if(end)end.remove();if(ready.next)post(nextFrame,idx+1);nextMeta.textContent=(idx+2)+"/"+meta.length}else{nextFrame.style.display="none";if(!document.querySelector("#next .end")){var div=document.createElement("div");div.className="end";div.textContent="END OF DECK";document.querySelector("#next .body").appendChild(div)}nextMeta.textContent="END"}notesBody.innerHTML=meta[idx].notes||'<span class="empty">No speaker notes for this slide.</span>';count.textContent=(idx+1)+" / "+meta.length;if(!remote&&bc)bc.postMessage({type:"go",idx:idx})}
if(bc)bc.onmessage=function(e){if(e.data&&e.data.type==="go")update(e.data.idx,true)};
document.getElementById("prev").onclick=function(){update(idx-1)};
document.getElementById("nextBtn").onclick=function(){update(idx+1)};
var start=Date.now();setInterval(function(){var s=Math.floor((Date.now()-start)/1000);time.textContent=String(Math.floor(s/60)).padStart(2,"0")+":"+String(s%60).padStart(2,"0")},1000);
document.addEventListener("keydown",function(e){if(e.metaKey||e.ctrlKey||e.altKey)return;if(e.key==="ArrowRight"||e.key===" "||e.key==="PageDown"){update(idx+1);e.preventDefault()}else if(e.key==="ArrowLeft"||e.key==="PageUp"){update(idx-1);e.preventDefault()}else if(e.key==="Home"){update(0)}else if(e.key==="End"){update(meta.length-1)}else if(e.key==="Escape"){close()}});
apply(read());curFrame.src=deckUrl+"?preview="+(idx+1);nextFrame.src=deckUrl+"?preview="+Math.min(idx+2,meta.length);update(idx,true);
})();
<\/script>
</body>
</html>`;
    }

    if (bc) {
      bc.onmessage = function (event) {
        if (event.data && event.data.type === "go" && typeof event.data.idx === "number") {
          setActive(event.data.idx, { remote: true, smooth: false });
        }
      };
    }

    var scrollTimer = 0;
    window.addEventListener("scroll", function () {
      clearTimeout(scrollTimer);
      scrollTimer = setTimeout(function () {
        idx = closestSlideIndex(slides, idx);
        overlay.innerHTML = noteHtml(slides[idx]) || "<p>No speaker notes for this slide.</p>";
        if (progressFill) progressFill.style.width = ((idx + 1) / slides.length) * 100 + "%";
      }, 80);
    }, { passive: true });

    document.addEventListener("keydown", function (event) {
      if (event.metaKey || event.ctrlKey || event.altKey) return;
      var target = event.target;
      if (target && (target.closest && target.closest("input,textarea,select,[contenteditable='true']"))) return;

      switch (event.key) {
        case "s":
        case "S":
          openPresenterWindow();
          event.preventDefault();
          break;
        case "n":
        case "N":
          idx = closestSlideIndex(slides, idx);
          toggleNotes();
          event.preventDefault();
          break;
        case "ArrowRight":
        case " ":
        case "PageDown":
          setActive(idx + 1, { smooth: true });
          event.preventDefault();
          break;
        case "ArrowLeft":
        case "PageUp":
          setActive(idx - 1, { smooth: true });
          event.preventDefault();
          break;
        case "Home":
          setActive(0, { smooth: true });
          break;
        case "End":
          setActive(slides.length - 1, { smooth: true });
          break;
        case "Escape":
          toggleNotes(false);
          break;
      }
    });

    window.addEventListener("hashchange", function () {
      setActive(parseHash(), { scroll: true, remote: true });
    });

    setActive(idx, { scroll: false, hash: false });
  });
})();
