const $ = selector => document.querySelector(selector);

// Draw an original landscape at double resolution.
function drawLandscape() {
  const ctx = $('canvas').getContext('2d');
  ctx.scale(2,2);
  const ink = '#23231f', paper = '#faf9f4';
  function line(x,y,a,b,color=ink,width=1) {
    ctx.strokeStyle=color;
    ctx.lineWidth=width;
    ctx.beginPath();
    ctx.moveTo(x,y);
    ctx.lineTo(a,b);
    ctx.stroke();
  }
  for(let x=40;x<=560;x+=20)
    for(let y=30;y<=510;y+=20){
      ctx.fillStyle='#c8c6ba';
      ctx.fillRect(x,y,1.6,1.6);
    }
  for(const x of [40,560]) for(const y of [30,510]){
    line(x-7,y,x+7,y);
    line(x,y-7,x,y+7);
  }
  ctx.save();
  ctx.beginPath();
  ctx.arc(316,232,171,0,2*Math.PI);
  ctx.clip();
  ctx.fillStyle='#ff5729';
  ctx.fill();
  ctx.fillStyle=paper;
  for(let n=0;n<13;n++) ctx.fillRect(100,200+n*15,400,1+n*.77);
  ctx.restore();

  // Sample each ridge from back to front, masking hidden edges.
  function point(u,v){
    const peak = (center,w) => Math.exp(-(((u-center)/w)**2));
    const height = 155*peak(.23+v*.16,.125)+202*peak(.74-v*.16,.135)
      +52*peak(.48,.09)+16*Math.sin(31*u+v*6)+9*Math.cos(51*u+v*8);
    const edge = Math.sin(Math.PI*u);
    return [300+(u-.5)*(566-115*v*v),350+v*45+edge*(95*v-height*(1-v)**1.6)+10*Math.sin(u*13+v*5)];
  }
  let prev;
  for(let j=0;j<=36;j++){
    const row=Array.from({length:77},(_,i)=>point(i/76,j/36));
    if(prev){
      ctx.beginPath();
      for(const p of [...prev,...row.slice().reverse()]) ctx.lineTo(...p);
      ctx.closePath();
      ctx.fillStyle=paper;
      ctx.fill();
      row.forEach((p,i)=>line(...prev[i],...p,ink,1.12));
    }
    row.slice(1).forEach((p,i)=>line(...row[i],...p,ink,1.12));
    prev=row;
  }
  for(const [x,y,r] of [[115,135,23],[506,99,13],[72,207,8],[540,225,22]]){
    ctx.beginPath();
    ctx.moveTo(x,y-r);
    for(const [a,b] of [[r,0],[0,r],[-r,0],[0,-r]])ctx.quadraticCurveTo(x,y,x+a,y+b);
    ctx.fillStyle=ink;
    ctx.fill();
  }
}
drawLandscape();

const modal = $('dialog');
modal.querySelector('button').onclick = () => modal.close();
function showProject(project) {
  modal.querySelector('small').textContent = project.category;
  $('#title').textContent = project.title;
  modal.querySelector('p').textContent = project.details;
  modal.querySelector('strong').textContent = project.stack;
  modal.showModal();
}

const cards = $('#cards');
function render(projects, filter) {
  cards.replaceChildren();
  for (const p of projects) {
    if (filter !== 'All' && p.category !== filter) continue;
    const card = document.createElement('button');
    card.className = 'card';
    card.innerHTML = '<div aria-hidden="true" class="art"></div><b>↗</b><strong></strong><p></p>';
    const art = card.querySelector('.art');
    art.classList.add(p.slug);
    art.textContent = ({repo:'>_', gram:'◉', fraud:'◇'})[p.slug]+' '+p.title;
    card.querySelector('strong').textContent = p.title;
    card.querySelector('p').textContent = p.summary;
    card.onclick = () => showProject(p);
    cards.append(card);
  }
}
async function loadProjects(){
  try {
    const response = await fetch('/api/projects');
    if (!response.ok) throw Error();
    const projects = await response.json();
    const filters = document.querySelectorAll('#filters button');
    for (const button of filters) button.onclick = () => {
      filters.forEach(b => b.setAttribute('aria-pressed', String(b===button)));
      render(projects,button.textContent);
    };
    render(projects,'All');
  } catch {
    cards.textContent = 'Could not load projects. Refresh to try again.';
  }
}
loadProjects();

const form = $('form');
form.onsubmit = async event => {
  event.preventDefault();
  const button = form.querySelector('button');
  button.disabled = true;
  $('output').textContent = 'Sending…';
  try {
    const response = await fetch('/api/contact',{
      method:'POST', headers:{'Content-Type':'application/json'},
      body:JSON.stringify(Object.fromEntries(new FormData(form)))
    });
    const data = await response.json();
    if (data.saved) form.reset();
    $('output').textContent = data.saved ? 'Thanks! Your message has been saved.' : data.error;
  } catch {
    $('output').textContent = 'Connection failed. Please retry.';
  } finally {
    button.disabled = false;
  }
};
function updateNav(){
  for (const link of document.querySelectorAll('.links a')) {
    if(link.hash === (location.hash || '#home')) link.setAttribute('aria-current','page');
    else link.removeAttribute('aria-current');
  }
}
window.addEventListener('hashchange',updateNav);
updateNav();
