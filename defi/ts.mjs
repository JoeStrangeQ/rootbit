import fs from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const {generate}=await import(pathToFileURL(resolve(process.argv[2],"node_modules/@typesol/cli/dist/compiler/index.js")));
for(const p of process.argv.slice(3)) fs.writeFileSync(p+".c",generate(resolve(p)).c);
