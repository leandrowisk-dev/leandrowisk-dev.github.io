// Comprime um arquivo em Brotli, no máximo. Uso: node apertar.js <arquivo> <saída>
const fs = require('fs'), z = require('zlib'), c = z.constants;
const [de, para] = process.argv.slice(2), dados = fs.readFileSync(de);
fs.writeFileSync(para, z.brotliCompressSync(dados, { params: {
  [c.BROTLI_PARAM_QUALITY]: 11, [c.BROTLI_PARAM_LGWIN]: 24, [c.BROTLI_PARAM_SIZE_HINT]: dados.length } }));
