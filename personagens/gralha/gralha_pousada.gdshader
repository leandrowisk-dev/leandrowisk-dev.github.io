shader_type spatial;
// Gralha pousada. INSTANCE_CUSTOM: x = atraso da bicada (0 a 1.6 s), y = tom (0.9 a 1.1), z = 1 em alerta (parada, pescoço esticado), 0 a bicar.
// Precisa de use_colors ligado e de cada instância com cor branca: a marca do pescoço vem em COLOR.a.
render_mode cull_disabled;                       // asas e cauda são folhas de duas faces

uniform sampler2D cor : source_color, filter_linear_mipmap;
varying float tom;

vec2 inclina(vec2 p, vec2 eixo, float a) {       // p = (z, y); positivo = para a frente e para baixo
    p -= eixo;
    return eixo + vec2(p.x * cos(a) + p.y * sin(a), p.y * cos(a) - p.x * sin(a));
}

void vertex() {
    float m = COLOR.a;
    float s = mod(TIME + INSTANCE_CUSTOM.x, 1.6);  // duas bicadas e pausa
    float b = smoothstep(0.15, 0.28, s) - smoothstep(0.34, 0.51, s) + smoothstep(0.58, 0.71, s) - smoothstep(0.77, 0.94, s);
    b = mix(b, -0.3, INSTANCE_CUSTOM.z);           // 0 em pé, 1 com o bico no chão, -0,3 em alerta
    float k = max(smoothstep(0.055, 0.105, VERTEX.y), step(VERTEX.z, -0.07));   // 0 só nas pernas
    vec2 p = inclina(VERTEX.zy, vec2(0.040, 0.180), 0.908 * b * m);             // pescoço, 52 graus
    p = inclina(p, vec2(-0.010, 0.112), 0.576 * b * k);                         // corpo, 33 graus
    VERTEX.zy = p;
    tom = INSTANCE_CUSTOM.y;
}

void fragment() {
    ALBEDO = texture(cor, UV).rgb * tom * (FRONT_FACING ? 1.0 : 0.7);
    ROUGHNESS = 0.85;
    SPECULAR = 0.15;                             // com o valor normal (0,5) o céu fá-la cinzenta
}
