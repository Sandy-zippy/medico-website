const http=require('http'),fs=require('fs'),path=require('path');const R=process.argv[2];
const T={html:'text/html; charset=utf-8',css:'text/css',js:'text/javascript',mjs:'text/javascript',json:'application/json',svg:'image/svg+xml',png:'image/png',jpg:'image/jpeg',webp:'image/webp',avif:'image/avif',mp4:'video/mp4',webm:'video/webm',woff2:'font/woff2',glb:'model/gltf-binary',wasm:'application/wasm',xml:'text/xml',txt:'text/plain',ico:'image/x-icon'};
http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);let f=path.join(R,u);if(!f.startsWith(R)){r.writeHead(403);return r.end()}
try{if(fs.statSync(f).isDirectory()){if(!u.endsWith('/')){r.writeHead(301,{location:u+'/'});return r.end()}f+='index.html'}var s=fs.statSync(f)}catch(e){r.writeHead(404,{'content-type':'text/html'});return fs.createReadStream(R+'/404.html').pipe(r)}
const h={'content-type':T[f.split('.').pop()]||'application/octet-stream','accept-ranges':'bytes'};const m=/bytes=(\d*)-(\d*)/.exec(q.headers.range||'');
if(m){let a=m[1]?+m[1]:s.size-+m[2],e=m[1]&&m[2]?Math.min(+m[2],s.size-1):s.size-1;r.writeHead(206,{...h,'content-range':`bytes ${a}-${e}/${s.size}`,'content-length':e-a+1});fs.createReadStream(f,{start:a,end:e}).pipe(r)}
else if(f.endsWith('.html')&&process.env.INJ){const b=fs.readFileSync(f,'utf8').replace('<head>','<head><script>'+fs.readFileSync(__dirname+'/inj.js','utf8')+'</script>');r.writeHead(200,{'content-type':T.html});r.end(b)}
else{r.writeHead(200,{...h,'content-length':s.size});fs.createReadStream(f).pipe(r)}}).listen(+process.env.PORT||8123)
