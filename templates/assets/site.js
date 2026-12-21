document.querySelectorAll('form[data-preview]').forEach(function(f){
  f.addEventListener('submit',function(e){e.preventDefault();var n=f.querySelector('.preview-note');if(n){n.hidden=false;n.scrollIntoView({block:'nearest',behavior:'smooth'});}});
});
const menu = document.getElementById('menu');
const toggle = document.querySelector('.burger');
function setMenu(open) {
  menu.classList.toggle('open', open);
  toggle.setAttribute('aria-expanded', String(open));
}
toggle.addEventListener('click', () => setMenu(!menu.classList.contains('open')));
menu.addEventListener('click', () => setMenu(false));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.classList.contains('open')) {
    setMenu(false);
    toggle.focus();
  }
});

/* Driveway cutaway: the swatches and the illustration share one selection. */
const cutaway = document.getElementById('driveway-layers');
if (cutaway) {
  const list = cutaway.querySelector('.materials');
  const tabs = [...list.querySelectorAll('button')];
  const art = cutaway.querySelector('.layer-art');
  const panels = tabs.map(tab => document.getElementById(tab.getAttribute('aria-controls')));
  const marker = document.createElement('span');
  marker.className = 'layer-marker';
  marker.setAttribute('aria-hidden', 'true');
  const lens = document.createElement('span');
  lens.className = 'layer-lens';
  marker.append(lens);
  const surfaces = [];

  function select(index) {
    if (art.dataset.layer === String(index + 1)) return;
    tabs.forEach((tab, i) => {
      const active = i === index;
      tab.setAttribute('aria-selected', active);
      tab.tabIndex = active ? 0 : -1;
      panels[i].setAttribute('aria-hidden', !active);
      panels[i].tabIndex = active ? 0 : -1;
    });
    art.dataset.layer = index + 1;
  }

  tabs.forEach((tab, i) => {
    panels[i].setAttribute('role', 'tabpanel');
    panels[i].setAttribute('aria-labelledby', tab.id);
    tab.addEventListener('click', () => select(i));
    tab.addEventListener('keydown', event => {
      const next = {
        ArrowLeft: (i + tabs.length - 1) % tabs.length,
        ArrowRight: (i + 1) % tabs.length,
        Home: 0, End: tabs.length - 1
      }[event.key];
      if (next === undefined) return;
      event.preventDefault();
      select(next);
      tabs[next].focus();
    });

    // Enlarged hit regions on the render mirror the keyboard-accessible tabs.
    const surface = document.createElement('span');
    surface.className = 'surface';
    surface.setAttribute('aria-hidden', 'true');
    surface.addEventListener('click', () => select(i));
    surfaces.push(surface);
    art.append(surface);
  });

  // Scrub the lens along the cut face. Only the lens captures vertical gestures;
  // the rest of the illustration still lets touch users scroll the page.
  lens.addEventListener('pointerdown', event => {
    if (!event.isPrimary || event.button !== 0) return;
    const pin = marker.getBoundingClientRect();
    const offset = event.clientY - pin.top;
    lens.setPointerCapture(event.pointerId);
    lens.onpointermove = move => {
      if (move.pointerId !== event.pointerId) return;
      const { top, height } = art.getBoundingClientRect();
      const y = move.clientY - offset;
      const index = surfaces.indexOf(document.elementFromPoint(pin.left, y));
      if (index < 0) return;
      marker.classList.add('dragging');
      marker.style.setProperty('--y', (y - top) * 100 / height);
      select(index);
    };
  });
  lens.addEventListener('lostpointercapture', () => {
    lens.onpointermove = null;
    marker.classList.remove('dragging');
    marker.style.removeProperty('--y');
  });
  art.append(marker);
  select(0);
  list.hidden = false;
}

/* Photo grid lightbox: prev/next, Esc, arrow keys, swipe */
(function(){
  var grids=document.querySelectorAll('.pgrid');
  if(!grids.length) return;
  var lb=document.createElement('div');
  lb.className='lb';lb.hidden=true;lb.setAttribute('role','dialog');lb.setAttribute('aria-modal','true');lb.setAttribute('aria-label','Photo viewer');
  lb.innerHTML='<figure><img alt=""><figcaption></figcaption></figure><button class="lb-close" aria-label="Close">&times;</button><button class="lb-prev" aria-label="Previous photo">&#8249;</button><button class="lb-next" aria-label="Next photo">&#8250;</button>';
  document.body.appendChild(lb);
  var img=lb.querySelector('img'),cap=lb.querySelector('figcaption'),items=[],i=0,last=null;
  function show(n){
    i=(n+items.length)%items.length;var a=items[i],t=a.querySelector('img');
    img.src=a.href;img.alt=t?t.alt:'';cap.textContent=(t?t.alt.replace(/ \(photo \d+ of \d+\)$/,'')+': ':'')+(i+1)+' / '+items.length;
    var p=items[(i+1)%items.length];if(p){var pre=new Image();pre.src=p.href;}
  }
  function open(list,n){items=list;last=document.activeElement;lb.hidden=false;document.body.classList.add('lb-open');show(n);lb.querySelector('.lb-close').focus();}
  function close(){lb.hidden=true;img.removeAttribute('src');document.body.classList.remove('lb-open');if(last)last.focus();}
  grids.forEach(function(g){
    var list=Array.prototype.slice.call(g.querySelectorAll('a[data-lb]'));
    list.forEach(function(a,n){a.addEventListener('click',function(e){e.preventDefault();open(list,n);});});
  });
  lb.querySelector('.lb-close').addEventListener('click',close);
  lb.querySelector('.lb-prev').addEventListener('click',function(e){e.stopPropagation();show(i-1);});
  lb.querySelector('.lb-next').addEventListener('click',function(e){e.stopPropagation();show(i+1);});
  lb.addEventListener('click',function(e){if(e.target===lb)close();});
  document.addEventListener('keydown',function(e){
    if(lb.hidden)return;
    if(e.key==='Escape'){close();}
    else if(e.key==='ArrowLeft'){show(i-1);}
    else if(e.key==='ArrowRight'){show(i+1);}
  });
  var x0=null,y0=null;
  lb.addEventListener('touchstart',function(e){x0=e.touches[0].clientX;y0=e.touches[0].clientY;},{passive:true});
  lb.addEventListener('touchend',function(e){
    if(x0===null)return;var dx=e.changedTouches[0].clientX-x0,dy=e.changedTouches[0].clientY-y0;x0=null;
    if(Math.abs(dx)>40&&Math.abs(dx)>Math.abs(dy)){show(dx<0?i+1:i-1);}
  },{passive:true});
})();
