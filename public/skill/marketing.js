const content=document.querySelector('#content'),toc=document.querySelector('#toc'),search=document.querySelector('#search');
function element(tag,text){const el=document.createElement(tag);el.textContent=text;return el}
fetch('marketing-data.json').then(r=>{if(!r.ok)throw Error('Không tải được dữ liệu');return r.json()}).then(data=>{
 content.replaceChildren();let section=null,list=null,sectionCount=0;
 for(const item of data){
  if(item.style==='Heading 1')continue;
  if(item.style==='Heading 2'||!section){section=element('section','');section.id='chu-de-'+(++sectionCount);content.append(section);const h=element('h2',item.text);section.append(h);const a=element('a',item.text);a.href='#'+section.id;toc.append(a);list=null}
  else if(item.style==='Heading 3'){section.append(element('h3',item.text));list=null}
  else if(item.style==='List Paragraph'){if(!list){list=document.createElement('ul');section.append(list)}const li=element('li',item.text);list.append(li);for(const link of item.links){const a=element('a',link.label||'Nguồn gốc');a.href=link.url;a.target='_blank';a.rel='noopener noreferrer';a.className='source-link';li.append(a)}}
  else{section.append(element('p',item.text));list=null}
 }
 const sections=[...content.querySelectorAll('section')];const count=element('p','');count.className='result-count';content.prepend(count);
 function filter(){const q=search.value.trim().toLocaleLowerCase('vi');let matches=0;for(const section of sections){const visible=!q||section.textContent.toLocaleLowerCase('vi').includes(q);section.classList.toggle('hidden',!visible);if(visible)matches++}count.textContent=q?`${matches} mục có nội dung phù hợp`:''}
 search.addEventListener('input',filter);
}).catch(()=>{content.textContent='Không thể tải thư viện. Hãy tải lại trang.'});
