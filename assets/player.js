const root=document.getElementById("watchRoot");
const params=new URLSearchParams(location.search);
const id=params.get("id");
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function fail(message){root.innerHTML='<p class="eyebrow">PLAYBACK UNAVAILABLE</p><h1>We can’t play this title here.</h1><p class="hero-copy">'+esc(message)+'</p><a class="primary-btn" href="index.html">Return to catalogue</a>';}
fetch("data/movies.json").then(r=>{if(!r.ok)throw Error("Catalogue could not be loaded.");return r.json();}).then(data=>{
 const movies=Array.isArray(data)?data:(data.movies||[]);
 const movie=movies.find(m=>String(m.id)===String(id));
 if(!movie){fail("This title is not in the catalogue.");return;}
 const heading='<p class="eyebrow">NOW PLAYING</p><h1>'+esc(movie.title)+'</h1><p class="watch-description">'+esc(movie.description||"")+'</p>';
 if(movie.embedUrl&&movie.embedAllowed===true){
   const u=new URL(movie.embedUrl);
   if(u.protocol!=="https:"){fail("Only secure HTTPS embed links are supported.");return;}
   root.innerHTML=heading+'<div class="player-frame"><iframe src="'+esc(u.href)+'" title="'+esc(movie.title)+'" allow="autoplay; fullscreen; picture-in-picture; encrypted-media" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div><p class="notice">This is an authorized third-party embed. Playback availability and terms are controlled by its provider.</p>';
 }else if(movie.videoUrl&&movie.videoAllowed===true){
   const u=new URL(movie.videoUrl);
   if(u.protocol!=="https:"){fail("Only secure HTTPS video links are supported.");return;}
   root.innerHTML=heading+'<video class="native-player" controls playsinline preload="metadata"><source src="'+esc(u.href)+'"></video><p class="notice">Only play media you own or are authorized to distribute.</p>';
 }else{fail("The catalogue entry has no authorized embed or direct video URL. Add an approved embedUrl with embedAllowed=true, or a licensed videoUrl with videoAllowed=true.");}
}).catch(()=>fail("Please try again later."));
