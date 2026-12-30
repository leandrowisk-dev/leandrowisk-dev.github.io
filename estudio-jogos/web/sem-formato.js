// A Godot dá por certo que toda a placa WebGL 2 lê ETC2. Num navegador que não o ofereça, a imagem comprimida ficava preta.
// Aqui ela é aberta antes de chegar à placa: gasta a memória que gastava sem compressão, mas vê-se. Só corre se o formato faltar.
// Lê o que o Basis ETC1S escreve: blocos ETC1 (individual e diferencial) e EAC; os modos T, H e plano do ETC2 não aparecem lá.
(() => {
  const RGB = 0x9274, RGBA = 0x9278, RG = 0x9272;
  const COR = [[2, 8], [5, 17], [9, 29], [13, 42], [18, 60], [24, 80], [33, 106], [47, 183]];
  const EAC = ['-3 -6 -9 -15 2 5 8 14', '-3 -7 -10 -13 2 6 9 12', '-2 -5 -8 -13 1 4 7 12', '-2 -4 -6 -13 1 3 5 12', '-3 -6 -8 -12 2 5 7 11', '-3 -7 -9 -11 2 6 8 10', '-4 -7 -8 -11 3 6 7 10', '-3 -5 -8 -11 2 4 7 10',
    '-2 -6 -8 -10 1 5 7 9', '-2 -5 -8 -10 1 4 7 9', '-2 -4 -8 -10 1 3 7 9', '-2 -5 -7 -10 1 4 6 9', '-3 -4 -7 -10 2 3 6 9', '-1 -2 -3 -10 0 1 2 9', '-4 -6 -8 -9 3 5 7 8', '-3 -5 -7 -9 2 4 6 8'].map(l => l.split(' ').map(Number));
  const novo = new Uint8ClampedArray(64);

  function cor(d, p) { // 16 pontos RGBA em `novo`
    const dif = d[p + 3] & 2, vira = d[p + 3] & 1, a = [], b = [];
    for (let c = 0; c < 3; c++) {
      const v = d[p + c];
      if (dif) { const um = v >> 3, dois = um + ((v & 7) << 29 >> 29); a.push(um << 3 | um >> 2); b.push(dois << 3 | dois >> 2); }
      else { a.push((v >> 4) * 17); b.push((v & 15) * 17); }
    }
    const altos = d[p + 4] << 8 | d[p + 5], baixos = d[p + 6] << 8 | d[p + 7];
    for (let i = 0; i < 16; i++) {
      const x = i >> 2, y = i & 3, segundo = (vira ? y : x) > 1, m = COR[segundo ? d[p + 3] >> 2 & 7 : d[p + 3] >> 5][baixos >> i & 1];
      for (let c = 0; c < 3; c++) novo[(y * 4 + x) * 4 + c] = (segundo ? b : a)[c] + (altos >> i & 1 ? -m : m);
      novo[(y * 4 + x) * 4 + 3] = 255;
    }
  }

  function um(d, p, canal, onze) { // um canal EAC; `onze` = o de 11 bits, dos relevos
    const base = d[p], vezes = d[p + 1] >> 4, t = EAC[d[p + 1] & 15];
    for (let i = 0; i < 16; i++) {
      const bit = 45 - i * 3, byte = p + 7 - (bit >> 3), q = (d[byte] | (byte > p + 2 ? d[byte - 1] << 8 : 0)) >> (bit & 7) & 7;
      const v = onze ? (base * 8 + 4 + t[q] * (vezes * 8 || 1)) / 8 : base + t[q] * vezes;
      novo[((i & 3) * 4 + (i >> 2)) * 4 + canal] = v;
    }
  }

  function abrir(f, l, a, d) {
    const n = f === RG ? 2 : 4, sai = new Uint8Array(l * a * n);
    let p = 0;
    for (let y = 0; y < a; y += 4) for (let x = 0; x < l; x += 4) {
      if (f === RG) { um(d, p, 0, true); um(d, p + 8, 1, true); p += 16; }
      else if (f === RGBA) { cor(d, p + 8); um(d, p, 3, false); p += 16; }
      else { cor(d, p); p += 8; }
      for (let j = 0; j < 4 && y + j < a; j++) for (let i = 0; i < 4 && x + i < l; i++)
        for (let c = 0; c < n; c++) sai[((y + j) * l + x + i) * n + c] = novo[(j * 4 + i) * 4 + c];
    }
    return sai;
  }

  const P = globalThis.WebGL2RenderingContext?.prototype;
  if (P) {
    const real = P.compressedTexImage2D;
    P.compressedTexImage2D = function (alvo, nivel, f, l, a, borda, d, de = 0, quanto = 0) {
      this.temEtc ??= !!this.getExtension('WEBGL_compressed_texture_etc');
      if (this.temEtc || ![RGB, RGBA, RG].includes(f) || typeof d === 'number') return real.apply(this, arguments);
      const abertos = abrir(f, l, a, new Uint8Array(d.buffer, d.byteOffset + de, quanto || d.byteLength - de));
      this.pixelStorei(this.UNPACK_ALIGNMENT, 1);
      this.texImage2D(alvo, nivel, f === RG ? this.RG8 : this.RGBA8, l, a, borda, f === RG ? this.RG : this.RGBA, this.UNSIGNED_BYTE, abertos);
      this.pixelStorei(this.UNPACK_ALIGNMENT, 4);
    };
  }
  if (typeof module !== 'undefined') module.exports = { abrir, RGB, RGBA, RG };
})();
