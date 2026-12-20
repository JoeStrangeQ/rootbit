import {defineConfig} from 'astro/config'
export default defineConfig({
  site:'https://rootbit.org', output:'static', compressHTML:false,
  build:{format:'file',inlineStylesheets:'always'},
  vite:{build:{assetsInlineLimit:0}}
})
