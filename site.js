(function(){
  'use strict';
  const fa = document.body.classList.contains('fa');
  const labels = fa ? {listen:'پخش در بندکمپ',hide:'بستن پخش‌کننده',album:'صفحهٔ آلبوم',track:'قطعه'} : {listen:'Open Bandcamp player',hide:'Close player',album:'Album page',track:'track'};
  const grid = document.getElementById('release-grid');
  const albums = window.NIKMASOO_ALBUMS || [];
  const count = document.getElementById('release-count');
  if(grid){
    grid.innerHTML = albums.map((a,i)=>`<article class="release-card" data-year="${a.year}">
      <a class="release-cover" href="${a.url}" target="_blank" rel="noopener"><img src="${a.image}" alt="${(fa?a.faTitle:a.title).replace(/"/g,'&quot;')} album cover" loading="lazy" onerror="if(!this.dataset.fallback){this.dataset.fallback='1';this.src=this.src.replace('_5.jpg','_10.jpg')}else{this.style.visibility='hidden'}"><span class="release-year">${a.year}</span></a>
      <div class="release-info"><h3>${fa?a.faTitle:a.title}</h3><p class="release-meta">${a.year} · ${a.tracks}${a.group ? ' · ' + (fa?a.faGroup:a.group) : ''}</p><p class="release-desc">${fa?a.faDesc:a.desc}</p>
      <div class="release-actions">${a.bc ? `<button class="player-toggle" type="button" data-album="${i}" aria-expanded="false">▶ ${labels.listen}</button>` : ''}<a class="album-link" href="${a.url}" target="_blank" rel="noopener">${labels.album} ↗</a></div>
      ${a.bc ? `<div class="album-embed" id="album-embed-${i}"><iframe title="Bandcamp player — ${a.title}" loading="lazy" allow="autoplay" src="https://bandcamp.com/EmbeddedPlayer/album=${a.bc}/size=large/bgcol=F4F1EB/linkcol=BD5037/tracklist=false/artwork=small/transparent=true/"></iframe></div>` : ''}</div></article>`).join('');
    if(count) count.textContent = albums.length;
  }
  document.querySelectorAll('.player-toggle').forEach(btn=>btn.addEventListener('click',()=>{
    const n=btn.dataset.album, panel=document.getElementById('album-embed-'+n), open=!panel.classList.contains('open');
    document.querySelectorAll('.album-embed.open').forEach(p=>p.classList.remove('open'));
    document.querySelectorAll('.player-toggle[aria-expanded="true"]').forEach(b=>{b.setAttribute('aria-expanded','false');b.innerHTML='▶ '+labels.listen;});
    panel.classList.toggle('open',open);btn.setAttribute('aria-expanded',String(open));btn.innerHTML=(open?'× ':'▶ ')+(open?labels.hide:labels.listen);
  }));
  document.querySelectorAll('.filter-button').forEach(btn=>btn.addEventListener('click',()=>{
    document.querySelectorAll('.filter-button').forEach(b=>b.classList.toggle('active',b===btn));
    const year=btn.dataset.year;let shown=0;
    document.querySelectorAll('.release-card').forEach(card=>{const show=year==='all'||card.dataset.year===year;card.hidden=!show;if(show)shown++;});
    if(count)count.textContent=shown;
  }));
  const toggle=document.querySelector('.menu-toggle'), nav=document.querySelector('.main-nav');
  if(toggle&&nav){toggle.addEventListener('click',()=>{const open=nav.classList.toggle('open');toggle.setAttribute('aria-expanded',String(open));});nav.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{nav.classList.remove('open');toggle.setAttribute('aria-expanded','false');}));}
  const yr=document.getElementById('yr');if(yr)yr.textContent=new Date().getFullYear();
  // The Spotify iframe API enforces a 30-second preview for each selected track in this sampler.
  window.onSpotifyIframeApiReady=function(IFrameAPI){
    const mount=document.getElementById('spotify-embed');if(!mount)return;
    IFrameAPI.createController(mount,{uri:'spotify:artist:6lg3j3cDzhho8pwHScwI3D',width:'100%',height:352},function(controller){
      let previewTimer=null;
      const clearPreviewTimer=()=>{if(previewTimer){clearTimeout(previewTimer);previewTimer=null;}};
      const limitAt=ms=>{clearPreviewTimer();if(ms<=0){controller.pause();return;}previewTimer=setTimeout(()=>controller.pause(),ms);};
      controller.addListener('playback_started',function(){limitAt(30000);});
      controller.addListener('playback_update',function(event){
        const data=event&&event.data;if(!data)return;
        if(data.isPaused||data.isBuffering){clearPreviewTimer();return;}
        if(Number.isFinite(Number(data.position)))limitAt(30000-Number(data.position));
      });
    });
  };
  const spotifyApi=document.createElement('script');spotifyApi.src='https://open.spotify.com/embed/iframe-api/v1';spotifyApi.async=true;document.body.appendChild(spotifyApi);
  // Album-level Spotify/TIDAL IDs can be added to albums.js as spotifyAlbum / tidalAlbum.
  // TIDAL supports album/track/video/playlist embeds; an artist profile URL is a profile link, not an album embed.
})();
