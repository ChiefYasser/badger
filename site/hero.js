// Draws the badger with a transparent background, plus a floor reflection.
// hero.mp4 holds the colour picture on its left half and the transparency mask on its right half.
// The shader also removes the old beige studio colour from the fur edges, so no halo shows on black.
// If WebGL or the video is unavailable, the still image stays visible.
(function () {
  "use strict";

  var stage = document.querySelector("[data-stage]");
  if (!stage) return;
  var subject = stage.querySelector(".subject");
  var still = subject.querySelector("img");
  var canvas = subject.querySelector("canvas.live");
  var mirror = subject.querySelector("canvas.reflection");
  var mctx = mirror.getContext("2d");

  function reflect(source) {
    mctx.clearRect(0, 0, mirror.width, mirror.height);
    mctx.save();
    mctx.scale(1, -1);
    mctx.drawImage(source, 0, -mirror.height, mirror.width, mirror.height);
    mctx.restore();
  }

  function reflectStill() {
    if (still.complete && still.naturalWidth) reflect(still);
    else still.addEventListener("load", function () { reflect(still); }, { once: true });
  }

  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return reflectStill();

  var gl = canvas.getContext("webgl", { premultipliedAlpha: true });
  if (!gl) return reflectStill();

  function shader(type, source) {
    var s = gl.createShader(type);
    gl.shaderSource(s, source);
    gl.compileShader(s);
    return s;
  }

  var program = gl.createProgram();
  gl.attachShader(program, shader(gl.VERTEX_SHADER,
    "attribute vec2 p; varying vec2 uv;" +
    "void main(){ uv = vec2(p.x * .5 + .5, .5 - p.y * .5); gl_Position = vec4(p, 0., 1.); }"));
  gl.attachShader(program, shader(gl.FRAGMENT_SHADER,
    "precision mediump float; uniform sampler2D t; varying vec2 uv;" +
    "const vec3 studio = vec3(.718, .675, .620);" +
    "void main(){ float x = clamp(uv.x * .5, .001, .499);" +
    "  vec3 c = texture2D(t, vec2(x, uv.y)).rgb;" +
    "  float m = texture2D(t, vec2(x + .5, uv.y)).r;" +
    "  c = clamp((c - studio * (1. - m)) / max(m, .15), 0., 1.);" +
    "  float a = smoothstep(.05, .95, m);" +
    "  gl_FragColor = vec4(c * a, a); }"));
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return reflectStill();
  gl.useProgram(program);

  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  var position = gl.getAttribLocation(program, "p");
  gl.enableVertexAttribArray(position);
  gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);

  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
  [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(function (k) { gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); });
  [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER].forEach(function (k) { gl.texParameteri(gl.TEXTURE_2D, k, gl.LINEAR); });

  var video = document.createElement("video");
  video.muted = true;
  video.loop = true;
  video.playsInline = true;
  video.preload = "auto";
  video.src = "assets/hero.mp4";

  reflectStill();
  var visible = true;
  function draw() {
    if (visible && video.readyState >= 2) {
      try {
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, video);
      } catch (error) {
        return; // for example when the page is opened as a local file
      }
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      reflect(canvas);
      subject.classList.add("is-live");
    }
    requestAnimationFrame(draw);
  }

  function play() {
    var started = video.play();
    if (started) started.catch(function () {});
  }

  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[0].isIntersecting;
      if (visible) play(); else video.pause();
    }).observe(stage);
  }

  play();
  requestAnimationFrame(draw);
})();
