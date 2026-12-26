// node svg.js <jobs.json>  -  [{src,dst,size,color?}] ; follows git's text-file symlinks
const fs=require('fs'),path=require('path'),{Resvg}=require(process.env.SVGMOD+'/node_modules/@resvg/resvg-js')
const read=f=>{for(let i=0;i<8;i++){const t=fs.readFileSync(f,'utf8');if(t.includes('<svg'))return t;f=path.resolve(path.dirname(f),t.trim())}throw Error('link loop '+f)}
let ok=0
for(const j of JSON.parse(fs.readFileSync(process.argv[2],'utf8'))){
  try{let s=read(j.src);if(j.color)s=s.replace('<svg ',`<svg fill="${j.color}" `)
    fs.mkdirSync(path.dirname(j.dst),{recursive:true});fs.writeFileSync(j.dst,new Resvg(s,{fitTo:{mode:'width',value:j.size}}).render().asPng());ok++}
  catch(e){console.log('MISSING',j.src,String(e).slice(0,120))}}
console.log('rendered',ok)
