import http from 'node:http';import fs from 'node:fs';
const h=fs.readFileSync(process.argv[2],'utf8').replace('</main>','</main><img src="/slow" alt="" width=1 height=1>');
http.createServer((q,r)=>{if(q.url==='/slow')setTimeout(()=>{r.writeHead(204);r.end()},6000);else if(q.url==='/'){r.setHeader('content-type','text/html');r.end(h)}else{r.writeHead(404);r.end()}}).listen(8731,'127.0.0.1');
