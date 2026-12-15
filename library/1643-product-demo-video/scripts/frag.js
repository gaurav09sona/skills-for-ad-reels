// Fragment-shader grounds and post passes (maxx toolkit, references/toolkit.md). Loaded by demo.html
// and by post.mjs's page. A shader is a pure function of time: same t → same pixels.
//
// window.FRAGS (fx/frags.js, written by `toolkit.mjs glsl`): { name: { src, colors: ['#hex', …] } }
// The source is GLSL ES 1.0 (LYGIA's dialect), includes already resolved. Uniforms it may use:
//   u_resolution vec2 · u_time float (seconds since the scene / pass began) · u_film float (film seconds)
//   u_c0 … u_c3 vec3 (the frag's colours, else the brand's) · u_tex sampler2D (post passes: the frame)
window.makeFrag = (canvas, name, brandColors = []) => {
  const def = (window.FRAGS || {})[name]
  if (!def) throw new Error(`frag "${name}" is not in fx/frags.js. Fix: run toolkit.mjs glsl`)
  const gl = canvas.getContext('webgl', { preserveDrawingBuffer: true, premultipliedAlpha: false, antialias: false })
  if (!gl) throw new Error('no WebGL for frag ' + name)
  const sh = (type, src) => {
    const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s)
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(`frag "${name}": ${gl.getShaderInfoLog(s)}`)
    return s
  }
  const pre = 'precision highp float;\nuniform vec2 u_resolution;\nuniform float u_time;\nuniform float u_film;\nuniform vec3 u_c0;\nuniform vec3 u_c1;\nuniform vec3 u_c2;\nuniform vec3 u_c3;\nuniform sampler2D u_tex;\nvarying vec2 v_uv;\n'
  const prog = gl.createProgram()
  gl.attachShader(prog, sh(gl.VERTEX_SHADER, 'attribute vec2 p; varying vec2 v_uv; void main(){ v_uv = p * 0.5 + 0.5; gl_Position = vec4(p, 0.0, 1.0); }'))
  gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, pre + def.src))
  gl.linkProgram(prog)
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(`frag "${name}": ${gl.getProgramInfoLog(prog)}`)
  gl.useProgram(prog)
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW)
  const loc = gl.getAttribLocation(prog, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0)
  const U = (n) => gl.getUniformLocation(prog, n)
  const rgb = (h) => { const m = /^#?([\da-f]{2})([\da-f]{2})([\da-f]{2})/i.exec(h || '') || [0, '80', '80', '80']; return [1, 2, 3].map((i) => parseInt(m[i], 16) / 255) }
  const cols = [0, 1, 2, 3].map((i) => rgb((def.colors || [])[i] || brandColors[i]))
  cols.forEach((c, i) => gl.uniform3fv(U('u_c' + i), c))
  const tex = gl.createTexture()
  gl.bindTexture(gl.TEXTURE_2D, tex)
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v)
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true)
  gl.uniform1i(U('u_tex'), 0)
  return (time, film, picture) => {
    gl.viewport(0, 0, canvas.width, canvas.height)
    gl.uniform2f(U('u_resolution'), canvas.width, canvas.height)
    gl.uniform1f(U('u_time'), time); gl.uniform1f(U('u_film'), film)
    if (picture) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, picture)
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    return canvas
  }
}
