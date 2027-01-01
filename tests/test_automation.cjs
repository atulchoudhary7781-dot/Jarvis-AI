/* Exercise the same intent parser shipped to browsers; no real browser or network. */
const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const text=fs.readFileSync('hologram/ui/index.html','utf8');
const code=text.split('/* PILOT GRAMMAR:')[1].split('/* PILOT END */')[0];
const p=vm.runInNewContext('(()=>{/* PILOT GRAMMAR:'+code+';return Pilot;})()',{URL});
for(const [cmd,host,path,param,term] of [
 ['search google for space news','www.google.com','/search','q','space news'],
 ['search github for python','github.com','/search','q','python'],
 ['search wikipedia for India','en.wikipedia.org','/w/index.php','search','india'],
 ['search youtube for music','www.youtube.com','/results','search_query','music'],
 ['search maps for Delhi','www.google.com','/maps/search/','query','delhi'],
]){const a=p.action(cmd);assert.equal(a.kind,'web');let u=new URL(a.url);assert.equal(u.hostname,host);assert.equal(u.pathname,path);assert.equal(u.searchParams.get(param),term)}
for(const [cmd,host] of [['open google docs','docs.google.com'],['open google sheets','docs.google.com'],['open google meet','meet.google.com']])assert.equal(new URL(p.action(cmd).url).hostname,host);
assert.equal(p.action('search google for https://evil.example').kind,'unknown');
assert.equal(p.action('do not open google docs').kind,'cancel');
console.log('PASS: bounded destinations, explicit search, safe input and cancellation');
