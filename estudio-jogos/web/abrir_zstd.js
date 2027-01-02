// Abre uma fila de blocos zstd: entra [tamanho, bloco]..., sai [tamanho, bloco aberto]... Uso: node abrir_zstd.js < fila > aberta
const fs = require('fs'), z = require('zlib');
const fila = fs.readFileSync(0), saida = [];
for (let i = 0; i < fila.length;) {
  const n = fila.readUInt32LE(i), aberto = z.zstdDecompressSync(fila.subarray(i + 4, i + 4 + n)), cabeca = Buffer.alloc(4);
  cabeca.writeUInt32LE(aberto.length);
  saida.push(cabeca, aberto);
  i += 4 + n;
}
let resto = Buffer.concat(saida);
while (resto.length) resto = resto.subarray(fs.writeSync(1, resto));
