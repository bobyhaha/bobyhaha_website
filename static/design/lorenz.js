(() => {
  const canvas = document.querySelector(".plot canvas");
  const ctx = canvas.getContext("2d");
  const backdrop = document.createElement("canvas");
  const ink = backdrop.getContext("2d");
  const motion = document.querySelector(".motion");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let playing = !reduced.matches, visible = false, frame, last = 0, elapsed = 0;
  let yaw = .82, pitch = -.21, drag;
  // Integrate the Lorenz equations with the midpoint method. Drop the transient.
  const points = [], screen = [];
  let x = 1, y = 1, z = 1;
  const dt = .004;
  for (let i = -5000; i < 48000; i++) {
    const a = x + dt * 5 * (y - x);
    const b = y + dt / 2 * (x * (28 - z) - y);
    const c = z + dt / 2 * (x * y - 8 * z / 3);
    x += dt * 10 * (b - a);
    y += dt * (a * (28 - c) - b);
    z += dt * (a * b - 8 * c / 3);
    if (i >= 0 && i % 2 === 0) {
      points.push([x,y,z-25]);
      screen.push([0,0]);
    }
  }
  // Positions and speeds for these three scenes use a 600 by 380 drawing area.
  const scenes = ["Lorenz attractor","Emergent flocking","Closed string · worldsheet","Wave interference"];
  const selectors = document.querySelectorAll(".scenes button");
  let scene = 0, flock = [], stepTime = 0;

  function seedFlock() {
    let seed = 24;
    const random = () => ((seed = seed * 16807 % 2147483647) / 2147483647);
    flock = Array.from({length:170},(_,i) => {
      const a = random()*2*Math.PI, r = Math.sqrt(random());
      const x = 300+235*r*Math.cos(a), y = 190+143*r*Math.sin(a);
      const dir = Math.floor(i/42)*1.57 + .5*random();
      return {x,y,vx:Math.cos(dir)*69,vy:Math.sin(dir)*69,tail:[]};
    });
    for (let i=0;i<28;i++) stepFlock();
  }
  function stepFlock() {
    // Each bird sees a local neighborhood. Compute all changes before moving any bird.
    for (const b of flock) {
      let ax=0, ay=0, count=0, sx=0, sy=0;
      for (const other of flock) {
        const dx=other.x-b.x, dy=other.y-b.y, d=dx*dx+dy*dy;
        if (d===0 || d>54*54) continue;
        ax += (other.vx-b.vx)*1.8+dx*3;
        ay += (other.vy-b.vy)*1.8+dy*3;
        count++;
        if (d<17*17) {
          sx -= dx*1300/(d+6);
          sy -= dy*1300/(d+6);
        }
      }
      const edgeX = Math.max(62, Math.min(538,b.x))-b.x;
      const edgeY = Math.max(62, Math.min(318,b.y))-b.y;
      b.ax = ax/(count||1)+sx+edgeX*13;
      b.ay = ay/(count||1)+sy+edgeY*13;
    }
    for (const b of flock) {
      b.tail.push([b.x,b.y]);
      if (b.tail.length>24) b.tail.shift();
      b.vx+=b.ax/40; b.vy+=b.ay/40;
      const speed=Math.hypot(b.vx,b.vy)||1;
      const factor=Math.min(94,Math.max(54,speed))/speed;
      b.vx*=factor; b.vy*=factor;
      b.x+=b.vx/40; b.y+=b.vy/40;
    }
  }
  function drawFlock() {
    ctx.save();
    ctx.translate(300,190);
    const angle=(yaw-.82)*.35;
    const zoom=(.87+.08*Math.sin(pitch+.21))/(1+.7*Math.abs(Math.sin(angle)));
    ctx.rotate(angle);
    ctx.scale(zoom,zoom);
    ctx.translate(-300,-190);
    ctx.lineWidth=1.2;
    for (const b of flock) {
      ctx.globalAlpha=.25;
      ctx.beginPath();
      for (const point of b.tail) ctx.lineTo(...point);
      ctx.stroke();
      ctx.globalAlpha=.9;
      ctx.save();
      ctx.translate(b.x,b.y);
      ctx.rotate(Math.atan2(b.vy,b.vx));
      ctx.beginPath();
      ctx.moveTo(7,0); ctx.lineTo(-5,3.2);ctx.lineTo(-3,0);ctx.lineTo(-5,-3.2);
      ctx.fill();
      ctx.restore();
    }
    ctx.restore();
  }

  // A closed loop with counterpropagating periodic modes. Each slice is an earlier time.
  function drawString(time) {
    const slices=74;
    for (let j=slices;j>=0;j--) {
      const u=j/slices, t=time-5.5*u;
      ctx.beginPath();
      for (let k=0;k<=170;k++) {
        const a=k*Math.PI/85;
        const r=87+17*Math.cos(3*a-2*t)+12*Math.sin(2*a+1.3*t);
        const X=r*Math.cos(a+yaw);
        const Y=r*Math.sin(a+yaw);
        const Z=34*Math.sin(2*a+1.3*t)+21*Math.cos(3*a-2*t);
        const x=495-390*u+.58*X+.6*Z;
        const y=225-70*u+Y*Math.cos(pitch)-Z*Math.sin(pitch);
        ctx.lineTo(x,y);
      }
      ctx.closePath();
      ctx.lineWidth=j===0 ? 3 : j%8===0 ? 1.25 : .8;
      ctx.globalAlpha=j===0 ? 1 : .32+.34*(1-u);
      ctx.stroke();
    }
  }
  // Superpose two radial wave trains and project the surface as a wire mesh.
  function drawWaves(time) {
    const angle=yaw-.36, c=Math.cos(angle), s=Math.sin(angle);
    const tilt=.45+.25*Math.sin(pitch);
    const scale=Math.min(1,159/(232*tilt+55));
    for(let j=0;j<=88;j++) {
      const v=(j-44)*5, half=Math.sqrt(220*220-v*v);
      ctx.beginPath();
      for (let k=0;k<=150;k++) {
        const u=half*(k/75-1);
        const x=u*c-v*s, y=u*s+v*c;
        const ripple=d=>Math.cos(d*.103-time*3.6)*43/Math.sqrt(1+d/35);
        const z=ripple(Math.hypot(x-82,y))+ripple(Math.hypot(x+82,y));
        ctx.lineTo(300+u*1.2,191+scale*(v*tilt-z));
      }
      ctx.lineWidth=j%5===0 ? 1.5:.88;
      ctx.globalAlpha=.75;
      ctx.stroke();
    }
  }
  function drawScene() {
    ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.save();
    ctx.scale(canvas.width/600,canvas.height/380);
    ctx.strokeStyle=ctx.fillStyle=getComputedStyle(root).getPropertyValue("--blue").trim();
    if (scene===1) drawFlock();
    if (scene===2) drawString(elapsed/1000);
    if (scene===3) drawWaves(elapsed/1000);
    ctx.restore();
  }
  selectors.forEach((button,i)=>button.onclick=()=>{
    scene=i;
    selectors.forEach((b,j)=>b.setAttribute("aria-pressed",i===j));
    document.querySelector(".figure-number").textContent="Fig. 0"+(i+1);
    document.querySelector(".scene-label").textContent=scenes[i];
    canvas.setAttribute("aria-label",scenes[i]+". Drag or use arrow keys to adjust. Double-click to reset.");
    reset();
  });
  function project() {
    if (scene) return drawScene();
    const w = canvas.width, h = canvas.height;
    const color = root.dataset.theme === "dark" ? "#86aaff" : "#133fe8";
    ink.clearRect(0,0,w,h);
    ink.strokeStyle = color;
    ink.lineWidth = w / 1070;
    ink.globalAlpha = .54;
    const c = Math.cos(yaw), s = Math.sin(yaw);
    const u = Math.cos(pitch), v = Math.sin(pitch);
    // Tilt the drawing slightly on the page.
    const t = -.23, ct = Math.cos(t), st = Math.sin(t);
    // Keep the full orbit inside the frame, including after a drag.
    let extent = 1;
    for (let i = 0; i < points.length; i++) {
      const [x,y,z] = points[i];
      const X = x*c + y*s, Y = (y*c-x*s)*v - z*u;
      const p = screen[i];
      p[0] = (X*ct - Y*st)/74;
      p[1] = (X*st + Y*ct)*.84/74;
      extent = Math.max(extent, Math.abs(p[0])/.48, Math.abs(p[1])*w/(h*.47));
    }
    const scale = w/extent;
    for (let i = 0; i < screen.length; i++) {
      const p = screen[i];
      p[0] = w/2 + p[0]*scale;
      p[1] = h/2 + p[1]*scale;
      if (i % 90 === 0) {
        ink.beginPath();
        if (i) ink.moveTo(...screen[i-1]);
      }
      ink.lineTo(...p);
      if (i % 90 === 89 || i === points.length-1) ink.stroke();
    }
    paint();
  }
  function paint() {
    if (scene) return drawScene();
    ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.drawImage(backdrop,0,0);
    ctx.fillStyle = ctx.strokeStyle = root.dataset.theme === "dark" ? "#d1e5ff" : "#082ac8";
    ctx.lineWidth = canvas.width/530;
    for (let n = 0; n < 7; n++) {
      const head = Math.floor((elapsed*.085 + n*3111) % (screen.length - 45)) + 45;
      ctx.beginPath();
      for (let i = head-45; i <= head; i++) ctx.lineTo(...screen[i]);
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(...screen[head],canvas.width/220,0,2*Math.PI);
      ctx.fill();
    }
  }
  function animate(now) {
    const delta = Math.max(0, Math.min(now-last,50));
    elapsed += delta;
    if (scene===1) {
      stepTime += delta;
      while (stepTime>=25) { stepFlock(); stepTime-=25; }
    }
    last = now;
    paint();
    frame = requestAnimationFrame(animate);
  }
  function update() {
    cancelAnimationFrame(frame);
    const label = playing ? "Pause animation" : "Play animation";
    motion.setAttribute("aria-label",label);
    motion.title = label;
    motion.classList.toggle("paused",!playing);
    if (playing && visible && !document.hidden) {
      last = performance.now();
      frame = requestAnimationFrame(animate);
    }
  }
  function reset() {
    yaw=.82; pitch=-.21; elapsed=stepTime=0;
    if (scene===1) seedFlock();
    project();
  }
  motion.onclick = () => { playing = !playing; update(); };
  document.querySelector(".reset-view").onclick = canvas.ondblclick = reset;
  canvas.onpointerdown = e => {
    canvas.setPointerCapture(e.pointerId);
    drag = [e.clientX,e.clientY,yaw,pitch];
  };
  canvas.onlostpointercapture = () => { drag = null; };
  canvas.onpointermove = e => {
    if (!drag) return;
    yaw = drag[2]+(e.clientX-drag[0])*.009;
    pitch = drag[3]+(e.clientY-drag[1])*.009;
    project();
  };
  canvas.onkeydown = e => {
    if (!e.key.startsWith("Arrow")) return;
    e.preventDefault();
    yaw += (e.key === "ArrowLeft" ? -.1 : e.key === "ArrowRight" ? .1 : 0);
    pitch += (e.key === "ArrowUp" ? -.1 : e.key === "ArrowDown" ? .1 : 0);
    project();
  };
  new ResizeObserver(() => {
    const ratio = Math.max(2,devicePixelRatio);
    canvas.width = backdrop.width = canvas.clientWidth*ratio;
    canvas.height = backdrop.height = canvas.clientHeight*ratio;
    project();
  }).observe(canvas);
  new MutationObserver(project).observe(root,{attributes:true,attributeFilter:["data-theme"]});
  new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; update(); }).observe(canvas);
  reduced.onchange = () => { playing = !reduced.matches; update(); };
  document.addEventListener("visibilitychange",update);
})();
