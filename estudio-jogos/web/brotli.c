/* Descompressor Brotli da página (web/brotli.wasm): entra aos pedaços e sai aos pedaços. O navegador só traz gzip em todo lado.
 * Refazer, com a fonte de github.com/google/brotli (v1.1.0, MIT) em $B e `pip install ziglang`:
 *   python3 -m ziglang cc -target wasm32-wasi -mexec-model=reactor -O2 -flto -fvisibility=hidden -fno-stack-protector -DNDEBUG \
 *     -mbulk-memory -I $B/c/include brotli.c $B/c/common/?*.c $B/c/dec/?*.c \
 *     -Wl,--strip-all -Wl,--export-dynamic -Wl,-z,stack-size=262144 -o brotli.wasm */
#include <stddef.h>
#include <stdint.h>
#include <brotli/decode.h>
#define FORA __attribute__((visibility("default")))

/* Memória própria: a da biblioteca pedia 33 MB para a janela de 16. Cada arquivo começa do princípio; o que se solta
 * volta a servir se foi o último a ser pedido ou se alguém pede o mesmo tamanho. */
extern uint8_t __heap_base;
typedef struct Bloco { size_t n; struct Bloco *outro; uint64_t sobra; } Bloco;
static uint8_t *fim;
static Bloco *soltos;
void *malloc(size_t n) {
  n = (n + 15) & ~(size_t)15;
  for (Bloco **p = &soltos; *p; p = &(*p)->outro)
    if ((*p)->n >= n && (*p)->n <= n * 2) { Bloco *b = *p; *p = b->outro; return b + 1; }
  Bloco *b = (Bloco *)fim;
  size_t ate = (size_t)fim + sizeof(Bloco) + n, tem = __builtin_wasm_memory_size(0) << 16;
  if (ate > tem && __builtin_wasm_memory_grow(0, (ate - tem + 65535) >> 16) == (size_t)-1) return 0;
  b->n = n;
  fim = (uint8_t *)ate;
  return b + 1;
}
void free(void *p) {
  if (!p) return;
  Bloco *b = (Bloco *)p - 1;
  if ((uint8_t *)p + b->n == fim) { fim = (uint8_t *)b; return; }
  b->outro = soltos;
  soltos = b;
}

static uint8_t mesa[65536];  /* onde a página põe a entrada */
static BrotliDecoderState *s;
static const uint8_t *entra, *saiu;
static size_t falta;

FORA uint8_t *lugar(void) { return mesa; }

/* Um arquivo novo: a memória do anterior volta a servir. */
FORA int comecar(void) {
  fim = (uint8_t *)(((uintptr_t)&__heap_base + 15) & ~(uintptr_t)15);
  soltos = 0;
  s = BrotliDecoderCreateInstance(0, 0, 0);
  /* a janela toda de uma vez: a crescer aos poucos gastava o dobro da memória */
  return s && BrotliDecoderSetParameter(s, BROTLI_DECODER_PARAM_DISABLE_RING_BUFFER_REALLOCATION, 1);
}

FORA void dar(const uint8_t *p, size_t n) { entra = p; falta = n; }
FORA const uint8_t *onde(void) { return saiu; }

/* > 0: saíram tantos bytes em `onde()`; 0: quer mais entrada; -1: estragado; -2: acabou. */
FORA int andar(void) {
  for (;;) {
    size_t n = 0, zero = 0;
    saiu = BrotliDecoderTakeOutput(s, &n);
    if (n) return (int)n;
    BrotliDecoderResult r = BrotliDecoderDecompressStream(s, &falta, &entra, &zero, 0, 0);
    if (r == BROTLI_DECODER_RESULT_ERROR) return -1;
    if (BrotliDecoderHasMoreOutput(s)) continue;
    if (r == BROTLI_DECODER_RESULT_SUCCESS) return -2;
    return 0;
  }
}
