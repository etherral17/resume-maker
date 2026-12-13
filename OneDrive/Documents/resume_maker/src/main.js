const starter = {
  personal: { name: "", title: "", email: "", phone: "", location: "", linkedin: "", website: "" },
  summary: "",
  skills: "",
  experience: [{ company: "", title: "", dates: "", bullets: "" }],
  projects: [{ name: "", description: "", technologies: "" }],
  education: [{ school: "", degree: "", dates: "" }],
  job: "",
};
let data;
try {
  const saved = localStorage.getItem("resume-studio-v1");
  data = saved ? { ...structuredClone(starter), ...JSON.parse(saved) } : structuredClone(starter);
  if (!data.personal || !Array.isArray(data.experience) || !Array.isArray(data.projects) || !Array.isArray(data.education)) throw new Error("Invalid saved resume");
} catch {
  data = structuredClone(starter);
  localStorage.removeItem("resume-studio-v1");
}
let active = "Basics";
let showLatex = false;
const esc = (s = "") => String(s).replace(/[&<>"']/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" })[c]);
const words = s => (s.trim().match(/\S+/g) || []).length;
const lines = s => s.split(/\n|;/).map(x => x.trim()).filter(Boolean);
const latex = s => String(s || "").replace(/[\\&%$#_{}~^]/g,c=>({"\\":"\\textbackslash{}","&":"\\&","%":"\\%","$":"\\$","#":"\\#","_":"\\_","{":"\\{","}":"\\}","~":"\\textasciitilde{}","^":"\\textasciicircum{}"}[c]));
function resumeText(){ return [data.personal.name,data.personal.title,data.personal.email,data.personal.phone,data.personal.location,data.summary,data.skills,...data.experience.flatMap(x=>[x.title,x.company,x.bullets]),...data.projects.flatMap(x=>[x.name,x.description,x.technologies]),...data.education.flatMap(x=>[x.school,x.degree])].join(" ").toLowerCase(); }
function analysis(){
  const p=data.personal, full=resumeText(), jd=[...new Set((data.job.toLowerCase().match(/[a-z][a-z0-9+#./-]{2,}/g)||[]).filter(w=>!new Set(["the","and","for","with","from","you","our","are","will","this","that","have","years","experience","ability","work","your","team","role","using","who","which"]).has(w)))];
  const matched=jd.filter(w=>full.includes(w)), missing=jd.filter(w=>!full.includes(w));
  const checks=[!!p.name,!!p.email,!!p.phone,!!p.title,words(data.summary)>=25&&words(data.summary)<=75,lines(data.skills).length>=3,data.experience.some(x=>x.company&&lines(x.bullets).length>=2),data.experience.some(x=>/\d/.test(x.bullets)),data.education.some(x=>x.school&&x.degree),!/[|•◆■]/.test(full)];
  const score=Math.round(checks.filter(Boolean).length/checks.length*100);
  const summaryWords=words(data.summary), bulletIssues=data.experience.flatMap((x,i)=>lines(x.bullets).map((b,j)=>({b,i,j}))).filter(x=>words(x.b)<10||words(x.b)>32||!/[0-9%$]/.test(x.b));
  return {score,checks,matched,missing,summaryWords,bulletIssues};
}
function makeLatex(){
  const p=data.personal, a=[];
  a.push("\\documentclass[10pt]{article}","\\usepackage[margin=0.65in]{geometry}","\\usepackage[T1]{fontenc}","\\usepackage{enumitem}","\\usepackage[hidelinks]{hyperref}","\\setlist[itemize]{noitemsep,topsep=2pt,leftmargin=16pt}","\\pagestyle{empty}","\\begin{document}",`{\\LARGE\\textbf{${latex(p.name||"Your Name")}}}\\\\`,`${latex(p.title)}\\\\`);
  const contact=[p.email,p.phone,p.location,p.linkedin,p.website].filter(Boolean).map(latex); if(contact.length)a.push(contact.join(" $\\cdot$ ")+"\\\\");
  if(data.summary.trim())a.push("\\section*{Professional Summary}",latex(data.summary));
  if(lines(data.skills).length)a.push("\\section*{Skills}",latex(lines(data.skills).join(" \\textbar{} ")));
  if(data.experience.some(x=>x.company||x.title)){a.push("\\section*{Experience}"); for(const x of data.experience){if(!x.company&&!x.title)continue;a.push(`\\noindent\\textbf{${latex(x.title)}} \\hfill ${latex(x.dates)}\\\\`,`${latex(x.company)}\\\\`);const bs=lines(x.bullets);if(bs.length)a.push("\\begin{itemize}",...bs.map(b=>`\\item ${latex(b)}`),"\\end{itemize}");}}
  if(data.projects.some(x=>x.name||x.description)){a.push("\\section*{Projects}");for(const x of data.projects){if(!x.name&&!x.description)continue;a.push(`\\noindent\\textbf{${latex(x.name)}}: ${latex(x.description)}\\\\`,x.technologies?`\\textit{${latex(x.technologies)}}\\\\`:"");}}
  if(data.education.some(x=>x.school||x.degree)){a.push("\\section*{Education}");for(const x of data.education)if(x.school||x.degree)a.push(`\\noindent\\textbf{${latex(x.degree)}} \\hfill ${latex(x.dates)}\\\\`,`${latex(x.school)}\\\\`);}
  a.push("\\end{document}");return a.filter(Boolean).join("\n");
}
function input(label,path,value,placeholder="",type="text"){return `<label class="field"><span>${label}</span><input type="${type}" data-path="${path}" value="${esc(value)}" placeholder="${esc(placeholder)}"></label>`}
function textarea(label,path,value,placeholder="",hint=""){return `<label class="field"><span>${label}${hint?` <small>${hint}</small>`:""}</span><textarea data-path="${path}" placeholder="${esc(placeholder)}">${esc(value)}</textarea></label>`}
function rowFields(title,items,fields,section){return `<div class="repeat-list">${items.map((item,i)=>`<article class="repeat-card"><div class="repeat-head"><b>${title} ${String(i+1).padStart(2,"0")}</b><button class="icon-button" data-remove="${section}" data-index="${i}" aria-label="Remove ${title}">×</button></div><div class="form-grid">${fields(item,i)}</div></article>`).join("")}<button class="add-button" data-add="${section}">＋ Add ${title.toLowerCase()}</button></div>`}
function importEditor(){
  return `<div class="import-panel"><div class="form-grid"><label class="field"><span>Upload one or more resumes</span><input id="resume-files" type="file" accept=".txt,.pdf,.docx,.md,.json" multiple></label><label class="field"><span>Or paste resume text</span><textarea id="resume-paste" placeholder="Paste resume content here…"></textarea></label></div><label class="field checkbox-field"><input id="include-current" type="checkbox" checked> <span>Include the resume currently open in the editor</span></label><div class="form-grid two"><button class="button button-dark" id="extract-resumes">Extract & select best</button><span id="extract-status" class="required-note"></span></div><div id="extract-results"></div></div>`;
}
function editor(){
 if(active=== "Import")return importEditor();
 if(active==="Basics")return `<div class="form-grid two">${input("Full name","personal.name",data.personal.name,"e.g. Jordan Lee")}${input("Target role","personal.title",data.personal.title,"e.g. Product Designer")}${input("Email","personal.email",data.personal.email,"you@example.com","email")}${input("Phone","personal.phone",data.personal.phone,"+1 555 0100")}${input("Location","personal.location",data.personal.location,"City, Country")}${input("LinkedIn","personal.linkedin",data.personal.linkedin,"linkedin.com/in/...")}${input("Portfolio / website","personal.website",data.personal.website,"yourportfolio.com")}</div>${textarea("Professional summary","summary",data.summary,"A concise 2–3 sentence overview of your experience and strengths.","Target 25–75 words")}${textarea("Skills","skills",data.skills,"Python, SQL, Stakeholder management…","Separate skills with commas or new lines")}`;
 if(active==="Experience")return rowFields("Experience",data.experience,(x,i)=>`${input("Job title",`experience.${i}.title`,x.title,"Senior Engineer")}${input("Company",`experience.${i}.company`,x.company,"Company name")}${input("Dates",`experience.${i}.dates`,x.dates,"Jan 2022 – Present")}${textarea("Impact bullets",`experience.${i}.bullets`,x.bullets,"Led a migration that reduced processing time by 35%…","One bullet per line · aim for 10–32 words and include real outcomes")}` ,"experience");
 if(active==="Projects")return rowFields("Project",data.projects,(x,i)=>`${input("Project name",`projects.${i}.name`,x.name,"Project name")}${input("Tools / technologies",`projects.${i}.technologies`,x.technologies,"Python, AWS, SQL")}${textarea("What you built and why it mattered",`projects.${i}.description`,x.description,"Built … for …, resulting in …")}`,"projects");
 if(active==="Education")return rowFields("Education",data.education,(x,i)=>`${input("Institution",`education.${i}.school`,x.school,"University or institution")}${input("Degree / field",`education.${i}.degree`,x.degree,"B.S. Computer Science")}${input("Dates",`education.${i}.dates`,x.dates,"2018 – 2022")}`,"education");
 const jd=analysis();
 return `${textarea("Job description","job",data.job,"Paste the job description to see keyword coverage.","Matching stays on this device")}${data.job.trim()?`<div class="match-results"><div class="match-result"><div class="match-result-number">${jd.matched.length}<small> / ${jd.matched.length+jd.missing.length}</small></div><div><b>Relevant terms found</b><p>${jd.matched.length+jd.missing.length?Math.round(jd.matched.length/(jd.matched.length+jd.missing.length)*100):0}% keyword coverage · heuristic only</p></div></div><div class="keyword-groups"><div><b>Present in your resume</b><div class="chips">${jd.matched.length?jd.matched.slice(0,30).map(x=>`<span class="chip">${esc(x)}</span>`).join(""):"<span class=\"empty-note\">No clear matches yet</span>"}</div></div><div><b>Consider adding where accurate</b><div class="chips">${jd.missing.length?jd.missing.slice(0,30).map(x=>`<span class="chip missing">${esc(x)}</span>`).join(""):"<span class=\"empty-note\">No missing terms detected</span>"}</div></div></div><p class="match-disclaimer">Keyword overlap is a drafting aid, not an ATS score. Add only skills and experience you can support.</p></div>`:""}`;
}
function render(){
 const a=analysis(), nav=["Import","Basics","Experience","Projects","Education","Job match"];
 document.querySelector("#app").innerHTML=`<div class="app-shell"><header class="topbar"><a class="brand" href="#"><span class="brand-mark">R</span><span>resume<span class="brand-light">studio</span></span></a><div class="top-actions"><span class="save-state"><i></i> Saved on this device</span><button class="button button-dark" id="download-pdf">Download PDF <span>↗</span></button><button class="button button-quiet" id="download-tex">Download .tex</button><button class="button button-quiet" id="export-json">Export JSON</button></div></header><main><section class="intro"><div><div class="eyebrow"><span></span> YOUR NEXT CHAPTER STARTS HERE</div><h1>A resume that gets<br><em>you in the room.</em></h1><p>Clear, focused, and ready for the first screen. Add your experience; we’ll help you shape it.</p></div><div class="intro-aside"><div class="step-count">01 <span>— 04</span></div><div class="step-caption">BUILD YOUR STORY<br><b>One section at a time</b></div></div></section><div class="workspace"><section class="editor-panel"><div class="panel-top"><div><div class="eyebrow muted">RESUME WORKSPACE</div><h2>Build your resume</h2></div><button class="text-button" id="clear-resume">Start fresh ↗</button></div><nav class="tabs">${nav.map((n,i)=>`<button class="tab ${active===n?"active":""}" data-tab="${n}"><span class="tab-index">0${i+1}</span>${n}</button>`).join("")}</nav><div class="editor-content"><div class="section-heading"><div><div class="eyebrow muted">SECTION 0${nav.indexOf(active)+1}</div><h3>${active}</h3></div><span class="required-note">Fields marked with * are recommended</span></div>${editor()}</div></section><aside class="insights"><div class="score-card"><div class="score-heading"><span>ATS READINESS</span><span class="info-dot" title="A transparent heuristic checklist, not a score from any ATS vendor">i</span></div><div class="score-row"><div class="score-number">${a.score}<small>/100</small></div><div class="score-copy"><b>${a.score>=90?"Strong foundation":a.score>=70?"Taking shape":"Room to improve"}</b><span>Resume quality estimate</span></div></div><div class="score-meter"><span style="width:${a.score}%"></span></div><p class="score-foot">${a.score>=90?"All core checks are looking good.":`${a.checks.filter(Boolean).length} of ${a.checks.length} resume basics covered.`}</p></div><div class="insight-card"><div class="card-heading"><div><span class="eyebrow muted">LIVE REVIEW</span><h3>Make every word count</h3></div><span class="spark">✳</span></div><div class="review-row ${a.summaryWords>=25&&a.summaryWords<=75?"good":""}"><span class="review-icon">${a.summaryWords>=25&&a.summaryWords<=75?"✓":"·"}</span><div><b>Summary length</b><p>${a.summaryWords} words · recommended 25–75</p></div></div><div class="review-row ${a.bulletIssues.length===0?"good":""}"><span class="review-icon">${a.bulletIssues.length===0?"✓":"·"}</span><div><b>Experience bullets</b><p>${a.bulletIssues.length?`${a.bulletIssues.length} need a quick review`:"Good length and outcomes"}</p></div></div><div class="review-row ${data.personal.email?"good":""}"><span class="review-icon">${data.personal.email?"✓":"·"}</span><div><b>Contact details</b><p>${data.personal.email?"Email included":"Add an email address"}</p></div></div></div><div class="tip-card"><span class="tip-icon">✳</span><div><b>A note on ATS scores</b><p>Every employer uses different screening tools. This checklist checks common resume practices; no score can guarantee an interview.</p></div></div></aside></div><section class="match-strip"><div><span class="eyebrow muted">TAILOR WITH INTENTION</span><b>Match your resume to a role</b><span>Paste a job description in Job match to find relevant keywords.</span></div><button class="button button-light" data-tab="Job match">Check job match <span>→</span></button></section><footer><span>Built for real stories and honest results.</span><span>LaTeX · ATS-conscious · Yours to keep</span></footer></main></div>`;
}
function setPath(path,value){const parts=path.split(".");let obj=data;for(let i=0;i<parts.length-1;i++)obj=obj[parts[i]];obj[parts.at(-1)]=value;localStorage.setItem("resume-studio-v1",JSON.stringify(data));}
document.addEventListener("input",e=>{const el=e.target;if(!el.dataset.path)return;setPath(el.dataset.path,el.value);const pos=el.selectionStart;render();const next=document.querySelector(`[data-path="${CSS.escape(el.dataset.path)}"]`);if(next){next.focus();next.setSelectionRange(pos,pos)}});
document.addEventListener("click",async e=>{
 const tab=e.target.closest("[data-tab]");if(tab){active=tab.dataset.tab;render();return}
 const add=e.target.closest("[data-add]");if(add){data[add.dataset.add].push(add.dataset.add==="experience"?{company:"",title:"",dates:"",bullets:""}:add.dataset.add==="projects"?{name:"",description:"",technologies:""}:{school:"",degree:"",dates:""});localStorage.setItem("resume-studio-v1",JSON.stringify(data));render();return}
 const remove=e.target.closest("[data-remove]");if(remove){data[remove.dataset.remove].splice(+remove.dataset.index,1);if(!data[remove.dataset.remove].length)data[remove.dataset.remove].push(remove.dataset.remove==="experience"?{company:"",title:"",dates:"",bullets:""}:remove.dataset.remove==="projects"?{name:"",description:"",technologies:""}:{school:"",degree:"",dates:""});localStorage.setItem("resume-studio-v1",JSON.stringify(data));render();return}
 if(e.target.closest("#download-tex")){const blob=new Blob([makeLatex()],{type:"text/plain"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download=`${(data.personal.name||"resume").trim().replace(/\s+/g,"-").toLowerCase()}.tex`;a.click();URL.revokeObjectURL(url);return}
 if(e.target.closest("#export-json")){const blob=new Blob([JSON.stringify(data,null,2)],{type:"application/json"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="resume-data.json";a.click();URL.revokeObjectURL(url);return}
 if(e.target.closest("#clear-resume")){data=structuredClone(starter);localStorage.setItem("resume-studio-v1",JSON.stringify(data));active="Basics";render()}
 if(e.target.closest("#download-pdf")){await downloadPdf();return}
 if(e.target.closest("#extract-resumes")){const button=e.target.closest("#extract-resumes"),status=document.querySelector("#extract-status"),results=document.querySelector("#extract-results");button.disabled=true;status.textContent="Extracting resume data…";try{const form=new FormData();const files=document.querySelector("#resume-files")?.files||[];for(const file of files)form.append("files",file);form.append("text",document.querySelector("#resume-paste")?.value||"");form.append("include_current",document.querySelector("#include-current")?.checked?"true":"false");form.append("current_resume",JSON.stringify(canonicalResume()));const response=await fetch("/api/extract",{method:"POST",body:form});if(!response.ok)throw new Error(await response.text());const extracted=await response.json();const candidates=extracted.candidates||{};const entries=Object.entries(candidates);if(!entries.length)throw new Error("No resume data was found.");results.innerHTML=`<div class="match-results"><b>Extraction candidates</b><div class="keyword-groups">${entries.map(([key,resume])=>`<article class="repeat-card"><div class="repeat-head"><b>${esc(key)}</b><button class="button button-light candidate-apply" data-candidate="${esc(key)}">Apply</button></div><pre style="white-space:pre-wrap;font-size:9px;max-height:180px;overflow:auto">${esc(JSON.stringify(resume,null,2))}</pre></article>`).join("")}</div></div>`;window.__resumeCandidates=candidates;status.textContent=`Extracted ${entries.length} candidate${entries.length===1?"":"s"}.`;}catch(error){status.textContent=`Extraction failed: ${error.message}`;}finally{button.disabled=false}return}
 const candidate=e.target.closest(".candidate-apply");if(candidate){const resume=window.__resumeCandidates?.[candidate.dataset.candidate];if(resume){data=simpleResume(resume);localStorage.setItem("resume-studio-v1",JSON.stringify(data));active="Basics";render()}}
});
render();
function canonicalResume(){
  const p=data.personal;
  const skillItems=lines(data.skills);
  const splitDates=value=>{const m=String(value||"").match(/^(.*?)\s*(?:[-–—]|to)\s*(.*)$/i);return m?{start:m[1].trim(),end:m[2].trim()}: {start:String(value||""),end:""};};
  return {
    personal:{name:p.name||"",title:p.title||"",email:p.email||"",phone:p.phone||"",location:p.location||"",website:p.website||"",linkedin:p.linkedin||"",github:""},
    summary:data.summary||"",
    skills:skillItems.length?[{category:"Skills",items:skillItems}]:[],
    experience:data.experience.map(x=>{const dates=splitDates(x.dates);return {company:x.company||"",title:x.title||"",location:"",start:dates.start,end:dates.end||"Present",bullets:lines(x.bullets).map(text=>({text,technologies:[]}))};}),
    education:data.education.map(x=>({institution:x.school||"",degree:x.degree||"",field:"",start:"",end:x.dates||""})),
    projects:data.projects.map(x=>({name:x.name||"",description:x.description||"",technologies:lines(x.technologies)})),
    certifications:[],languages:[]
  };
}
function simpleResume(resume){
  const p=resume.personal||{};
  const skillText=(resume.skills||[]).flatMap(g=>Array.isArray(g.items)?g.items:[String(g||"")]).join("\n");
  return {
    personal:{name:p.name||"",title:p.title||"",email:p.email||"",phone:p.phone||"",location:p.location||"",linkedin:p.linkedin||"",website:p.website||""},
    summary:resume.summary||"",
    skills:skillText,
    experience:(resume.experience||[]).map(x=>({company:x.company||"",title:x.title||"",dates:[x.start,x.end].filter(Boolean).join(" – "),bullets:(x.bullets||[]).map(b=>typeof b==="string"?b:b.text||"").join("\n") })),
    projects:(resume.projects||[]).map(x=>({name:x.name||"",description:x.description||"",technologies:(x.technologies||[]).join(", ")})),
    education:(resume.education||[]).map(x=>({school:x.institution||"",degree:[x.degree,x.field].filter(Boolean).join(", "),dates:[x.start,x.end].filter(Boolean).join(" – ")})),
    job:data.job||""
  };
}
async function downloadPdf(){
  const button=document.querySelector("#download-pdf");
  if(button){button.disabled=true;button.textContent="Creating PDF…"}
  try{
    const response=await fetch("/api/pdf",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({resume:canonicalResume(),template:"ATS Classic"})});
    if(!response.ok)throw new Error(await response.text());
    const blob=await response.blob();
    const url=URL.createObjectURL(blob);
    const a=document.createElement("a");a.href=url;a.download=`${(data.personal.name||"resume").trim().replace(/\s+/g,"-").toLowerCase()}.pdf`;a.click();URL.revokeObjectURL(url);
  }catch(error){alert(`PDF export failed: ${error.message}`)}finally{if(button){button.disabled=false;button.innerHTML="Download PDF <span>↗</span>"}}
}
