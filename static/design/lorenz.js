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
  const scenes = ["Lorenz attractor","Emergent flocking","String interaction","QCD · Particle jets"];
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

  // A worldsheet with two interaction points. Each time slice is a Cassini
  // oval |w² - a| = b in the transverse plane. Its two square-root branches
  // form one closed string for a < b and two separate loops for a > b.
  const tau=2*Math.PI, segments=96;
  const angles=Array.from({length:segments+1},(_,k)=>{
    const t=tau*(k/segments-.5), angle=t+.62*Math.sin(t);
    return [Math.cos(angle),Math.sin(angle)];
  });
  function drawString(time) {
    const css=getComputedStyle(root), blue=ctx.strokeStyle;
    const paper=css.getPropertyValue("--paper").trim();
    const az=.49+yaw-.82+.08*Math.sin(time*.46);
    const c=Math.cos(az), s=Math.sin(az);
    const roll=pitch+.21, v=Math.sin(roll), w=Math.cos(roll);
    const size=Math.min(1,172/(235*Math.abs(v)+150*Math.abs(w)));
    ctx.translate(300,190);
    ctx.rotate(-.105);
    ctx.scale(size,size);
    ctx.lineJoin="round";
    ctx.lineCap="round";

    function slice(u) {
      const h=Math.sin(Math.PI*u)**2;
      const a=1.28*h, b=.67+.07*Math.cos(tau*u-time*1.3);
      const twist=.51*Math.sin(tau*u-.72*time)+.22*Math.cos(2*tau*u+.56*time);
      const ct=Math.cos(twist), st=Math.sin(twist);
      const x=(u-.5)*464;
      const rings=[[],[]];
      for (const [ca,sa] of angles) {
        const re=a+b*ca, im=b*sa, length=Math.hypot(re,im);
        const y=106*Math.sqrt(Math.max(0,(length+re)/2));
        const z=106*Math.sign(im)*Math.sqrt(Math.max(0,(length-re)/2))*(1+.62*h);
        const dy=y*ct-z*st, dz=y*st+z*ct;
        for(let i=0;i<2;i++) {
          const sign=i ? -1 : 1;
          const X=x*c+sign*dz*s;
          const Y=sign*dy*w-(sign*dz*c-x*s)*v;
          rings[i].push([X,Y]);
        }
      }
      return {rings,split:a>b};
    }
    function outline({rings,split}) {
      ctx.beginPath();
      for (const ring of rings) {
        if (split) ctx.moveTo(...ring[0]);
        for (const p of ring) ctx.lineTo(...p);
        if (split) ctx.closePath();
      }
      ctx.closePath();
    }
    const count=84, phase=(time/7+.59)%1;
    let prev;
    for (let j=0;j<=count;j++) {
      const u=s<0 ? 1-j/count : j/count;
      const layer=slice(u);
      if (prev) {
        ctx.beginPath();
        for (let i=0;i<2;i++) {
          for(let k=0;k<segments;k+=12) {
            ctx.moveTo(...prev.rings[i][k]);
            ctx.lineTo(...layer.rings[i][k]);
          }
        }
        ctx.lineWidth=.8;
        ctx.globalAlpha=.28;
        ctx.stroke();
      }
      outline(layer);
      ctx.fillStyle=paper;
      ctx.globalAlpha=.095;
      ctx.fill();
      const rim=j===0 || j===count;
      ctx.lineWidth=rim ? 2 : .92;
      ctx.globalAlpha=rim ? .94 : .38+.26*j/count;
      ctx.stroke();
      prev=layer;
    }
    // Follow a single time slice through the split and recombination.
    const active=slice(phase);
    outline(active);
    ctx.globalAlpha=Math.min(1,phase*24,(1-phase)*24);
    ctx.strokeStyle=paper;
    ctx.lineWidth=5;
    ctx.stroke();
    ctx.strokeStyle=ctx.fillStyle=blue;
    ctx.lineWidth=2.8;
    ctx.stroke();
    for (const ring of active.rings) {
      const k=Math.floor(segments*(.5+.46*Math.sin(time*2)));
      ctx.beginPath();
      ctx.arc(...ring[k],4.5,0,tau);
      ctx.fill();
    }
  }
  // Stylized collider event display. The solenoid axis is x. Charged
  // tracks follow helices out to the barrel or one of the endcaps.
  const radius=130, end=220;
  const shell=[];
  function ring(x,r) {
    return Array.from({length:81},(_,j)=>[x,r*Math.cos(j*tau/80),r*Math.sin(j*tau/80)]);
  }
  function detectorLayer(r,length,count) {
    for (let i=-count;i<=count;i++) {
      const rim=Math.abs(i)===count;
      shell.push([ring(i*length/count,r),rim ? .54 : .17,rim ? 1.3 : .8]);
    }
    for (let i=0;i<24;i++) {
      const y=r*Math.cos(i*tau/24), z=r*Math.sin(i*tau/24);
      shell.push([[[-length,y,z],[length,y,z]],.2,.8]);
    }
  }
  detectorLayer(radius,end,6);
  detectorLayer(52,118,3);
  for (const x of [-end,end]) {
    for (const r of [22,86,120]) shell.push([ring(x,r),.33,.9]);
    for (let i=0;i<48;i++) {
      const a=i*tau/48, r=i%4===0 ? 22 : 120;
      shell.push([[[x,r*Math.cos(a),r*Math.sin(a)],[x,radius*Math.cos(a),radius*Math.sin(a)]],.42,1]);
    }
  }

  let eventId, tracks;
  function collision(id) {
    eventId=id;
    let seed=718+id;
    const random=()=>((seed=seed*16807%2147483647)/2147483647);
    const spread=()=>random()+random()+random()-1.5;
    const theta=[.52,-.62,.85,-.47][id%4], phi=.55*spread();
    tracks=[];
    for (const sign of [-1,1]) {
      for (let i=0;i<53;i++) {
        const soft=i>=39, width=soft ? 1.9 : .33;
        const angle=theta+width*spread(), depth=phi+width*spread();
        const vx=sign*Math.cos(angle)*Math.cos(depth);
        const vy=sign*Math.sin(angle)*Math.cos(depth), vz=sign*Math.sin(depth);
        const bend=(random()<.5 ? 1 : -1)*(soft ? .016+random()*.023 : .0005+random()*.003);
        const path=[[0,0,0]];
        for (let s=4;s<=410;s+=4) {
          const sin=Math.sin(s*bend)/bend, cos=(1-Math.cos(s*bend))/bend;
          const p=[s*vx,vy*sin-vz*cos,vz*sin+vy*cos];
          const extent=Math.max(Math.abs(p[0])/end,Math.hypot(p[1],p[2])/radius);
          if (extent>=1) {
            path.push(p.map(v=>v/extent));
            break;
          }
          path.push(p);
        }
        tracks.push({path,soft,delay:.35*random(),energy:soft ? 0 : .04+.16*random()**2});
      }
    }
  }

  function drawJets(time) {
    const clock=time+1.45, age=clock%5.5, id=Math.floor(clock/5.5);
    if (eventId!==id) collision(id);
    const angle=.42+(yaw-.82)+.14*Math.sin(time*.55);
    const roll=pitch+.21+time*.16;
    const c=Math.cos(angle), s=Math.sin(angle), u=Math.cos(roll), v=Math.sin(roll);
    // Allow for the detector tilt and the energy bars beyond its surface.
    const scale=.94;
    ctx.translate(300,190);
    ctx.rotate(-.13);
    ctx.scale(scale,scale);
    function projectPoint([x,y,z]) {
      return [x*c+(z*u+y*v)*s,y*u-z*v];
    }
    function dot(p,r,alpha) {
      ctx.globalAlpha=alpha;
      ctx.beginPath();
      ctx.arc(...projectPoint(p),r,0,tau);
      ctx.fill();
    }
    function trace(path,alpha,width) {
      ctx.globalAlpha=alpha;
      ctx.lineWidth=width;
      ctx.beginPath();
      for (const p of path) ctx.lineTo(...projectPoint(p));
      ctx.stroke();
    }
    for (const line of shell) trace(...line);
    trace([[-282,0,0],[282,0,0]],.38,1);
    const fade=Math.min(1,(5.5-age)/.75);
    for (const {path,soft,delay,energy} of tracks) {
      const t=age-delay;
      if (t<0) continue;
      const n=path.length-1, head=Math.min(n,Math.floor(t*69));
      trace(path.slice(0,head+1),fade*(soft ? .45 : .76),soft ? 1 : 1.35);
      if (head<n) dot(path[head],2.3,fade);
      else if (energy) {
        const hit=path[n], size=energy*Math.min(1,(t-n/69)*5);
        const tip=hit.map(a=>a*(1+size));
        trace([hit,tip],.54*fade,3.7);
        dot(hit,2,fade);
      }
    }
    // Highlight a few paths at a time, including during the event hold.
    for (let i=0;i<tracks.length;i+=7) {
      const {path,delay}=tracks[i];
      const f=(age-delay)*.48;
      if (f<0) continue;
      const k=Math.min(Math.floor((f%1)*(path.length-1)),Math.floor((age-delay)*69));
      trace(path.slice(Math.max(0,k-6),k+1),fade,2.2);
      dot(path[k],2.8,fade);
    }
    dot([0,0,0],5,1);
    dot([0,0,0],10+17*Math.min(1,age),Math.max(0,.23-age*.25));
  }
  function drawScene() {
    ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.save();
    ctx.scale(canvas.width/600,canvas.height/380);
    ctx.strokeStyle=ctx.fillStyle=getComputedStyle(root).getPropertyValue("--blue").trim();
    if (scene===1) drawFlock();
    if (scene===2) drawString(elapsed/1000);
    if (scene===3) drawJets(elapsed/1000);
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
