/* Every exported submission is visible; hearted projects are featured first. */
let galleryVersion='',galleryRecords=[],galleryTag='';
let galleryWeeks=[];
let galleryRender=0;
const notebookLoads=new Map();
let featuredIDs=null,featuredVersion='';
function applyFeatured(){if(featuredIDs!==null)galleryRecords.forEach(record=>{record.featured=(record.submission_ids||[record.id]).some(id=>featuredIDs.has(id));});}
async function updateFeatured(){
  try{
    const response=await fetch('submissions/featured.json?t='+Date.now(),{cache:'no-store'});
    if(!response.ok)return;
    const data=await response.json();
    if(!Array.isArray(data.ids)||data.ids.some(id=>typeof id!=='string'||! /^[a-f0-9]{20}$/.test(id)))return;
    const version=JSON.stringify([...data.ids].sort());
    if(featuredVersion!==version){featuredVersion=version;featuredIDs=new Set(data.ids);applyFeatured();if(galleryVersion)renderGallery();}
  }catch{}
}
const galleryHost=document.getElementById('gallery-content');
const weekTOC=document.getElementById('gallery-week-toc');
const weekLabel=week=>'Week '+String(week).padStart(2,'0');
function assignmentTitle(week,language) {
  const meta=galleryWeeks.find(w=>w.week===Number(week));
  return (language==='ja'?meta?.gallery_title_ja||meta?.title_ja:meta?.gallery_title||meta?.title)||weekLabel(week);
}
function weekEntries(week) {
  return galleryRecords.filter(record=>record.week===week).sort((a,b)=>Number(!!b.featured)-Number(!!a.featured));
}
function projectNames(record) {
  const people=record.members?.length?record.members:record.submitters?.length?record.submitters:
    [{name:record.student_name||'Student',reading:record.student_reading}];
  return {
    japanese:people.map(person=>person.name).join(' / '),
    roman:people.map(person=>person.reading).filter(Boolean).join(' / '),
  };
}
function nameHeading(names) {
  return esc(names.japanese)+(names.roman&&names.roman!==names.japanese?
    '<span class="gallery-project-roman">'+esc(names.roman)+'</span>':'');
}
function groupLabel(record) {
  return record.submission_count>1?'<p class="gallery-group-note"><span class="lang-ja">提出 '+record.submission_count+'件をグループで表示</span><span class="lang-en">'+record.submission_count+' submissions, one group</span></p>':'';
}
function versionLinks(record,chosen) {
  if((record.variants||[]).length<2)return null;
  const nav=document.createElement('nav');nav.className='gallery-versions';nav.setAttribute('aria-label','Submitted notebook versions');
  const label=document.createElement('span');label.innerHTML='<span class="lang-ja">提出Notebook：</span><span class="lang-en">Submitted notebooks: </span>';nav.append(label);
  record.variants.forEach(version=>{
    const link=document.createElement('a');link.href='gallery.html?week='+record.week+'&id='+record.id+'&variant='+version.id;
    link.textContent=version.submitters.map(person=>person.name).join(' / ');
    if(version.has_notebook===false?version.id===chosen.id:version.notebook_path===chosen.notebook_path)link.setAttribute('aria-current','page');
    nav.append(link);
  });
  return nav;
}
function colabURL(record) {
  return /^submissions\/notebooks\/[a-f0-9]{20}\.ipynb$/.test(record.notebook_path||'')
    ? 'https://colab.research.google.com/github/yohman/26-2-Programming/blob/main/'+record.notebook_path : null;
}
const featuredBadge='<span class="gallery-featured-label"><span aria-hidden="true">♥</span><span class="sr-only"><span class="lang-ja">注目の作品</span><span class="lang-en">Featured</span></span></span>';
async function loadNotebook(record) {
  if(record.notebook?.cells || record.has_notebook===false)return;
  const cacheKey=record.notebook_path||record.id;
  if(!notebookLoads.has(cacheKey))notebookLoads.set(cacheKey,(async()=>{
    const requests=[fetch(record.notebook_path,{cache:'no-store'})];
    if(record.replay_path)requests.push(fetch(record.replay_path,{cache:'no-store'}));
    const responses=await Promise.all(requests);
    if(responses.some(response=>!response.ok))throw new Error('Notebook unavailable');
    const data=await Promise.all(responses.map(response=>response.json()));
    return {notebook:data[0],replay:data[1]||{cells:[]}};
  })().catch(error=>{notebookLoads.delete(cacheKey);throw error;}));
  Object.assign(record,await notebookLoads.get(cacheKey));
}
function downloadableNotebook(record) {
  return {
    nbformat:4,nbformat_minor:4,
    metadata:{kernelspec:{display_name:'Python 3',language:'python',name:'python3'},language_info:{name:'python'}},
    cells:record.notebook.cells.map(cell=>{
      const copy={...cell,metadata:{},source:cell.source||''};
      if(cell.cell_type==='code'){
        copy.execution_count=cell.execution_count??null;
        copy.outputs=cell.outputs||[];
      }
      return copy;
    })
  };
}
function notebookDownload(record) {
  const actions=document.createElement('div');actions.className='gallery-download-actions';
  if(record.has_notebook===false){
    actions.innerHTML=record.preview_status==='unreadable'?'<p><span class="lang-ja">提出ファイルが空か読み取れないため、プレビュー・ダウンロードはありません。</span><span class="lang-en">The submitted file is empty or unreadable; no preview or download is available.</span></p>':'<p><span class="lang-ja">Notebookファイルは提出されていません。ダウンロードはありません。</span><span class="lang-en">No notebook file was submitted; no download is available.</span></p>';
    return actions;
  }
  const button=document.createElement('button');button.type='button';button.className='gallery-icon-button gallery-download';
  button.title='Notebookを保存 / Download notebook';
  button.innerHTML='<span aria-hidden="true">↓</span><span class="sr-only"><span class="lang-ja">Notebookを保存</span><span class="lang-en">Download notebook</span></span>';
  button.onclick=async()=>{
    await loadNotebook(record);
    // Download only the already-public, sanitized code and saved outputs.
    const blob=new Blob([JSON.stringify(downloadableNotebook(record),null,2)],{type:'application/x-ipynb+json'});
    const url=URL.createObjectURL(blob),link=document.createElement('a');
    link.href=url;link.download='week-'+String(record.week).padStart(2,'0')+'-'+record.id+'.ipynb';
    document.body.append(link);link.click();link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  };
  actions.append(button);
  const colab=colabURL(record);
  if(colab){
    const link=document.createElement('a');link.className='gallery-icon-button gallery-colab';link.href=colab;link.target='_blank';link.rel='noopener noreferrer';link.title='Colabで開く / Open in Colab';
    link.innerHTML='<span aria-hidden="true">↗</span><span class="sr-only"><span class="lang-ja">Colabで開く</span><span class="lang-en">Open in Colab</span></span>';
    actions.append(link);
  }
  return actions;
}
function fillWeekTOC(selected) {
  const weeks=[...new Set([selected,...galleryRecords.map(record=>record.week)])].sort((a,b)=>b-a);
  const links=weeks.map(week=>{
    const label=weekLabel(week);
    const titles=['ja','en'].map(lang=>{
      const title=assignmentTitle(week,lang);
      return title===label?'':'<span class="gallery-week-title lang-'+lang+'">'+esc(title)+'</span>';
    }).join('');
    const number=String(week).padStart(2,'0');
    return '<li><a href="gallery.html?week='+week+'"'+(week===selected?' aria-current="true"':'')+
      '><span class="gallery-week-number"><span class="sr-only">Week </span>'+number+'</span>'+titles+'</a></li>';
  }).join('');
  if(weekTOC.innerHTML===links)return;
  weekTOC.innerHTML=links;
  const active=weekTOC.querySelector('[aria-current]');
  if(weekTOC.clientWidth&& (active.offsetLeft<weekTOC.scrollLeft || active.offsetLeft+active.offsetWidth>weekTOC.scrollLeft+weekTOC.clientWidth)){
    weekTOC.scrollLeft=active.offsetLeft;
  }
}
const gallerySidebar=document.getElementById('gallery-sidebar');
const sidebarToggle=document.getElementById('gallery-sidebar-toggle');
const projectBar=document.getElementById('gallery-project-bar');
const projectNavigation=document.getElementById('gallery-project-navigation');

function showSidebar(open) {
  gallerySidebar.hidden=!open;
  sidebarToggle.setAttribute('aria-expanded',String(open));
  if(open) weekTOC.querySelector('[aria-current]')?.scrollIntoView({block:'nearest',inline:'nearest'});
}
try {
  if(localStorage.getItem('programming-gallery-sidebar')==='closed')showSidebar(false);
} catch {}
sidebarToggle.addEventListener('click',()=>{
  const open=gallerySidebar.hidden;
  showSidebar(open);
  try { localStorage.setItem('programming-gallery-sidebar',open?'open':'closed'); } catch {}
});

function updateProjectNavigation(record) {
  projectBar.hidden=!record;
  projectNavigation.replaceChildren();
  if(!record)return;
  const entries=weekEntries(record.week);
  const index=entries.indexOf(record);
  const item=(entry, direction, label, key)=>{
    const arrow=document.createElement(entry?'a':'span');
    arrow.className='gallery-icon-button';
    arrow.textContent=direction==='previous'?'←':'→';
    if(entry){
      arrow.href='gallery.html?week='+record.week+'&id='+entry.id;
      arrow.dataset.galleryDirection=direction;
      arrow.setAttribute('aria-label',label+' / '+projectNames(entry).japanese);
      arrow.setAttribute('aria-keyshortcuts',key);
      arrow.title=label;
    }else{
      arrow.setAttribute('aria-hidden','true');
    }
    return arrow;
  };
  const count=document.createElement('span');
  count.className='gallery-project-position';
  count.textContent=(index+1)+' / '+entries.length;
  projectNavigation.append(item(entries[index-1],'previous','前の作品 · Previous project','ArrowLeft'),
    count,item(entries[index+1],'next','次の作品 · Next project','ArrowRight'));
}
window.addEventListener('keydown',event=>{
  if(event.defaultPrevented||event.altKey||event.ctrlKey||event.metaKey||event.shiftKey||
     event.target.closest?.('input,textarea,select,pre,[contenteditable]')||
     window.getSelection()?.isCollapsed===false)return;
  const direction={ArrowLeft:'previous',ArrowRight:'next'}[event.key];
  if(!direction)return;
  const link=projectNavigation.querySelector('[data-gallery-direction="'+direction+'"]');
  if(link){event.preventDefault();link.click();}
});

function agendaThumbnail(week) {
  const number=String(week).padStart(2,'0');
  const query=new URLSearchParams({open:number});
  if(new URLSearchParams(location.search).has('p'))query.set('p','');
  const link=document.createElement('a');
  link.className='gallery-agenda-return';
  link.href='agenda.html?'+query+'#week-'+number;
  link.innerHTML='<span class="gallery-agenda-tile" aria-hidden="true">'+number+'</span>'+
    '<span><span class="sr-only">Week '+number+' · </span><span class="lang-ja">授業予定へ</span>'+
    '<span class="lang-en">Back to agenda</span></span>';
  return link;
}

function thumbnail(record) {
  if(record.script_preview)return '<pre>'+esc(record.script_preview)+'</pre>';
  if(record.has_python&&record.has_notebook===false)return '<span class="gallery-python-placeholder">&gt;_</span>';
  const source=record.thumbnail_code||joined(record.notebook?.cells.find(cell=>cell.cell_type==='code')?.source);
  if(source)return '<pre>'+esc(source.split('\n').slice(0,8).join('\n'))+'</pre>';
  return '<span class="gallery-file-placeholder">'+(record.has_notebook===false?'…':'.ipynb')+'</span>';
}
async function renderGallery() {
  const render=++galleryRender;
  const query=new URLSearchParams(location.search),id=query.get('id');
  const record=galleryRecords.find(s=>s.id===id||s.submission_ids?.includes(id));
  const requested=Number(query.get('week'));
  const week=record?.week||(Number.isInteger(requested)&&requested>=1&&requested<=14?requested:Math.max(1,...galleryRecords.map(s=>s.week)));
  fillWeekTOC(week);
  galleryHost.replaceChildren();
  const back=document.getElementById('gallery-back');
  updateProjectNavigation(record);
  back.href='gallery.html?week='+week;
  back.textContent='← '+weekLabel(week);
  if(record){
    const variantID=query.get('variant')||(id!==record.id?id:null);
    const variant=record.variants?.find(version=>version.id===variantID);
    const view=variant?{...record,...variant,notebook:undefined,replay:undefined}:record;
    const heading=document.createElement('header');heading.className='gallery-notebook-title gallery-heading-with-return';
    const names=projectNames(record);
    const copy=document.createElement('div');
    copy.innerHTML='<h1>'+nameHeading(names)+'</h1>';
    copy.insertAdjacentHTML('beforeend',groupLabel(record));
    const versions=versionLinks(record,view);if(versions)copy.append(versions);
    if(record.featured)copy.insertAdjacentHTML('afterbegin',featuredBadge);
    heading.append(copy,agendaThumbnail(week));
    const loading=document.createElement('p');loading.setAttribute('role','status');
    loading.innerHTML='<span class="lang-ja">Notebookを読み込み中…</span><span class="lang-en">Loading notebook…</span>';
    document.title=names.japanese+' · Student work';
    if(view.has_python&&view.has_notebook===false){
      galleryHost.append(heading,GalleryPython.preview(view));
      return;
    }
    galleryHost.append(heading,notebookDownload(view),loading);
    try{
      await loadNotebook(view);
      if(render!==galleryRender)return;
      view.replay ||= {cells:[]};view.attachments ||= [];
      if(view.notebook)loading.replaceWith(renderNotebook(view));
      else loading.remove();
    }catch{
      if(render!==galleryRender)return;
      loading.innerHTML='<span class="lang-ja">Notebookを読み込めませんでした。ページを再読み込みしてください。</span><span class="lang-en">Unable to load the notebook. Please reload this page.</span>';
    }
    return;
  }
  if(id){
    query.delete('id');query.delete('variant');query.set('week',week);
    history.replaceState(null,'','gallery.html?'+query);
    document.getElementById('gallery-status').textContent='この作品は現在公開されていません。';
  }
  document.title=assignmentTitle(week,document.documentElement.dataset.language)+' · Student work';
  const entries=weekEntries(week);
  const title=document.createElement('header');
  title.className='gallery-assignment gallery-heading-with-return';
  title.innerHTML='<div><p class="gallery-kicker"><span>'+weekLabel(week)+'</span><span class="lang-ja">'+entries.length+'作品</span><span class="lang-en">'+entries.length+' projects</span></p>'+
    '<h1><span class="lang-ja">'+esc(assignmentTitle(week,'ja'))+'</span><span class="lang-en">'+esc(assignmentTitle(week,'en'))+'</span></h1></div>';
  title.append(agendaThumbnail(week));
  const grid=document.createElement('div');grid.className='gallery-grid';
  entries.forEach(record=>{
    const card=document.createElement('a');card.className='gallery-card'+(record.featured?' gallery-card--featured':'');card.href='gallery.html?week='+week+'&id='+record.id;
    card.innerHTML='<div class="gallery-thumb" aria-hidden="true"></div><h2>'+nameHeading(projectNames(record))+'</h2>';
    const thumb=card.querySelector('.gallery-thumb');
    if(/^submissions\/thumbnails\/[a-f0-9]{20}\.(png|jpg)$/.test(record.thumbnail_path||'')){
      const image=document.createElement('img');image.src=record.thumbnail_path;image.loading='lazy';image.alt='';thumb.append(image);
    }else{
      // Only escaped text is rendered in thumbnails.
      if(record.script_preview||(record.has_python&&record.has_notebook===false))thumb.classList.add('gallery-python-thumb');
      else if(!record.thumbnail_code)thumb.classList.add('gallery-empty-thumb');
      thumb.innerHTML=thumbnail(record);
    }
    if(record.has_python&&record.has_notebook===false)GalleryPython.bindThumbnail(card,thumb,record);
    if(record.featured)thumb.insertAdjacentHTML('afterend',featuredBadge);
    grid.append(card);
  });galleryHost.append(title,grid);
  if(!entries.length){const empty=document.createElement('p');empty.innerHTML='<span class="lang-ja">この週の公開作品はまだありません。</span><span class="lang-en">No projects have been published for this week yet.</span>';galleryHost.append(empty);}
}
async function updateGallery() {
  updateFeatured();
  try {
    const url='submissions/gallery.json?t='+Date.now();
    // Recheck small headers, not multi-megabyte notebook images, every ten seconds.
    if(galleryTag){const probe=await fetch(url,{method:'HEAD',cache:'no-store'});if(probe.ok&&(probe.headers.get('etag')||probe.headers.get('last-modified'))===galleryTag)return;}
    const response=await fetch(url,{cache:'no-store'});
    if(!response.ok)throw new Error('Gallery unavailable');
    const data=await response.json();
    galleryTag=response.headers.get('etag')||response.headers.get('last-modified')||'';
    if(data.updated!==galleryVersion){galleryVersion=data.updated;notebookLoads.clear();galleryRecords=data.submissions;applyFeatured();renderGallery();}
  } catch(error){if(!galleryVersion)document.getElementById('gallery-status').textContent='作品を読み込めませんでした。しばらくしてから再度お試しください。';}
}
updateGallery();
loadWeeks().then(weeks=>{galleryWeeks=weeks;if(galleryVersion)renderGallery();}).catch(()=>{});
setInterval(()=>{if(!document.hidden)updateGallery();},10000);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)updateGallery();});
