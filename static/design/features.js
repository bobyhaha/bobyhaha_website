(() => {
  const byId = id => document.getElementById(id);
  const source = document.currentScript.dataset.source;
  const show = id => byId(id).querySelectorAll('.experiment-controls').forEach(el => el.hidden = false);
  function choices(id, onSelect) {
    const buttons = byId(id).querySelectorAll('button');
    buttons.forEach((button,i) => button.onclick = () => {
      buttons.forEach((el,j) => el.setAttribute('aria-pressed', i === j));
      onSelect(i);
    });
  }
  const writes = [
    [28,156,'Embedding · (0, 0)','Use the starting vector at the equals sign as the origin. No earlier digits have been read yet.'],
    [138,134,'Attention 1 · (+5, +1)','The first head brings in context from earlier characters. The running sum is (5, 1).'],
    [160,68,'MLP 1 · (+1, +3)','The MLP reads the edited vector at this position. Its update takes the sum to (6, 4).'],
    [270,90,'Attention 2 · (+5, −1)','This head can use keys changed by the first block. Its write takes the sum to (11, 3).'],
    [160,24,'MLP 2 · (−5, +3)','The last write cancels the previous move to the right. The sum ends at (6, 6).']
  ];
  choices('write-controls', i => {
    const [x,y,title,copy] = writes[i];
    byId('token-pos').setAttribute('cx',x);
    byId('token-pos').setAttribute('cy',y);
    byId('write-title').textContent = title;
    byId('write-copy').textContent = copy;
    Array.from(byId('updates').children).forEach((arrow,j) => {
      arrow.style.opacity = j >= i ? 0 : j === i-1 ? 1 : .46;
    });
  });
  byId('write-controls').firstElementChild.click();
  show('writes');

  function historyChart({tasks,steps}) {
    const plot = byId('history'), slider = byId('step');
    const fmt = n => n.toLocaleString('en-US');
    slider.max = steps.length-1;
    let x, y;
    function select() {
      const i = +slider.value;
      byId('step-value').textContent = fmt(steps[i]);
      slider.setAttribute('aria-valuetext','Step '+steps[i]);
      const pos = x(steps[i]);
      byId('cursor').setAttribute('transform','translate('+pos+' 0)');
      for (const [name,key] of [['square','sq'],['gaussian','ga']]) {
        const count = tasks[name].counts[i];
        byId(key+'-count').textContent = count;
        byId(key+'-accuracy').textContent = tasks[name].accuracy[i].toFixed(1)+'% token accuracy';
        byId(key+'-point').setAttribute('cy',y(count));
      }
    }
    function draw() {
      const width = Math.max(240,plot.clientWidth), height = Math.round(Math.min(250,Math.max(165,width*.36)));
      x = step => 43+(width-64)*step/3000;
      y = n => height-32-(height-46)*n/1000;
      const curve = task => tasks[task].counts.map((n,i) => x(steps[i])+','+y(n)).join(' ');
      const yt = [0,250,500,750,1000].map(n =>
        `<path d="M43 ${y(n)}H${width-21}" stroke="var(--rule)"/><text x="35" y="${y(n)+4}" text-anchor="end">${fmt(n)}</text>`).join('');
      const xt = [0,1000,2000,3000].map(n =>
        `<text x="${x(n)}" y="${height-9}" text-anchor="middle">${fmt(n)}</text>`).join('');
      plot.innerHTML = `<svg width="100%" height="${height}" aria-hidden="true">${yt}${xt}
        <path d="M${curve('square').replaceAll(' ',' L')}V${y(0)}H43Z" fill="var(--blue)" fill-opacity=".055"/>
        <g fill="none" stroke-width="2.4" stroke-linejoin="round">
          <polyline stroke="var(--blue)" points="${curve('square')}"/>
          <polyline stroke="var(--accent)" stroke-dasharray="6 3" points="${curve('gaussian')}"/>
        </g>
        <g id="cursor"><path d="M0 10V${y(0)}" stroke="var(--quiet)" stroke-dasharray="3 3"/>
          <circle id="sq-point" r="5" fill="var(--blue)" stroke="var(--paper)" stroke-width="2"/>
          <circle id="ga-point" r="5" fill="var(--accent)" stroke="var(--paper)" stroke-width="2"/>
        </g></svg>`;
      select();
    }
    slider.oninput = select;
    plot.onclick = e => {
      const desired = (e.clientX-plot.getBoundingClientRect().left-x(0))*3000/(x(3000)-x(0));
      slider.value = steps.reduce((best,n,i) => Math.abs(n-desired)<Math.abs(steps[best]-desired) ? i : best,0);
      select();
    };
    draw();
    new ResizeObserver(draw).observe(plot);
    show('neighbors');
  }

  function clouds({tasks,xs}) {
    const range = byId('magnitude');
    const panels = Object.entries({square:'Square',gaussian:'Gaussian',identity:'Identity',sin:'Sine'}).map(([key,name]) => {
      const el = document.createElement('div');
      el.innerHTML = `<div><b>${name}</b><span></span></div>
        <svg viewBox="0 0 320 204" role="img"><g></g>
        <line stroke="currentColor" stroke-width="1.6" stroke-dasharray="4 3"/>
        <circle r="9" stroke="var(--blue)"/><circle r="6" stroke="var(--accent)"/></svg>`;
      byId('cloud-grid').append(el);
      return {el,name,data:tasks[key],svg:el.querySelector('svg')};
    });
    function highlight() {
      const pos=500+Number(range.value), neg=999-pos;
      const value=xs[pos].toFixed(3);
      byId('pair-value').textContent = '±'+value;
      range.setAttribute('aria-valuetext','Plus and minus '+value);
      for (const {el,svg,data,points,name} of panels) {
        const n=Number(data.hits[neg])+Number(data.hits[pos]);
        el.querySelector('span').textContent = 'Neighbors '+n+'/2';
        svg.setAttribute('aria-label',name+' at ±'+value+', '+n+' of two neighbor lists include the opposite input.');
        const line=svg.querySelector('line');
        svg.querySelectorAll('circle').forEach((circle,i) => {
          const [x,y]=points[i ? pos : neg];
          circle.setAttribute('cx',x);
          circle.setAttribute('cy',y);
          line.setAttribute('x'+(i+1),x);
          line.setAttribute('y'+(i+1),y);
        });
      }
    }
    function render(index) {
      for(const p of panels) {
        const [xs,ys] = p.data[index ? 'umap' : 'pca'];
        const x0=Math.min(...xs), x1=Math.max(...xs), y0=Math.min(...ys), y1=Math.max(...ys);
        const scale=Math.min(288/(x1-x0),172/(y1-y0));
        p.points=xs.map((x,i)=>[(160+scale*(x-(x0+x1)/2)).toFixed(1),(102-scale*(ys[i]-(y0+y1)/2)).toFixed(1)]);
        const paths=['',''];
        p.points.forEach(([x,y],i)=>paths[i<500 ? 0 : 1]+='M'+x+','+y+'h.01');
        p.svg.querySelector('g').innerHTML = `<path stroke="var(--blue)" d="${paths[0]}"/><path stroke="var(--accent)" d="${paths[1]}"/>`;
      }
      highlight();
    }
    choices('projection',render);
    range.oninput=highlight;
    render(0);
    show('clouds');
  }

  fetch(source).then(r=>r.json()).then(data=>{
    historyChart(data);
    clouds(data);
  }).catch(()=>{
    for(const id of ['history','cloud-grid']) {
      byId(id).textContent='Couldn’t load the chart. The original 3D plots are linked below the results table.';
    }
  });
})();
