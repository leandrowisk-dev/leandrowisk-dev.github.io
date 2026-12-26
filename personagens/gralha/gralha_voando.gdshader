shader_type spatial;
// Gralha a voar. INSTANCE_CUSTOM: x = atraso da batida (0 a 7), y = tom (0.9 a 1.1), z = 1 bate sem planar (levantar voo), 0 bate e plana.
// Precisa de use_colors ligado e de cada instância com cor branca: a marca da asa vem em COLOR.a.
render_mode cull_disabled;                       // asas e cauda são folhas de duas faces

uniform sampler2D cor : source_color, filter_linear_mipmap;
varying float tom;

void vertex() {
    float m = COLOR.a;
    float t = TIME * 4.0 + INSTANCE_CUSTOM.x;    // 4 batidas por segundo
    float c = mod(t, 7.0);                       // 3 batidas e um segundo a planar
    float forca = 1.0 - smoothstep(2.2, 3.0, c) + smoothstep(6.6, 7.0, c);
    forca = max(forca, INSTANCE_CUSTOM.z);
    float h = m * (0.22 * forca * sin(6.28318 * t - 0.9 * m) - 0.04);   // ponta de -0,18 a +0,26 m
    VERTEX.x -= sign(VERTEX.x) * h * h / max(0.83 * m, 0.001);          // a asa roda, não estica
    VERTEX.y += h;
    tom = INSTANCE_CUSTOM.y;
}

void fragment() {
    ALBEDO = texture(cor, UV).rgb * tom * (FRONT_FACING ? 1.0 : 0.7);   // por baixo da asa, mais escuro
    ROUGHNESS = 0.85;
    SPECULAR = 0.15;                             // com o valor normal (0,5) o céu fá-la cinzenta
}
