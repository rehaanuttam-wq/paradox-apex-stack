#version 120

// Infinity Mega World Cinematic — final pass fragment shader.
// Filmic (ACES-approximation) tonemapping, exposure, contrast, saturation,
// a subtle warm grade and a soft vignette. Purely a color pass: geometry,
// lighting and gameplay visuals are untouched.

#define EXPOSURE 1.05           // [0.80 0.85 0.90 0.95 1.00 1.05 1.10 1.15 1.20 1.30 1.40]
#define SATURATION 1.12         // [0.80 0.90 1.00 1.06 1.12 1.20 1.30 1.40 1.50]
#define CONTRAST 1.06           // [0.90 0.95 1.00 1.03 1.06 1.10 1.15 1.20]
#define VIGNETTE_STRENGTH 0.22  // [0.00 0.10 0.22 0.30 0.40 0.50]
#define FILM_WARMTH 0.04        // [0.00 0.02 0.04 0.06 0.08 0.10]

uniform sampler2D gcolor;

varying vec2 texcoord;

// Narkowicz ACES approximation: cheap, stable filmic curve.
vec3 acesTonemap(vec3 x) {
    const float a = 2.51;
    const float b = 0.03;
    const float c = 2.43;
    const float d = 0.59;
    const float e = 0.14;
    return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
}

void main() {
    vec3 color = texture2D(gcolor, texcoord).rgb;

    // Exposure + filmic curve.
    color = acesTonemap(color * EXPOSURE);

    // Contrast around mid-gray.
    color = (color - 0.5) * CONTRAST + 0.5;

    // Saturation.
    float luma = dot(color, vec3(0.2126, 0.7152, 0.0722));
    color = mix(vec3(luma), color, SATURATION);

    // Gentle warm film grade.
    color.r += FILM_WARMTH * 0.5;
    color.b -= FILM_WARMTH * 0.5;

    // Soft vignette.
    vec2 fromCenter = texcoord - vec2(0.5);
    float vignette = 1.0 - VIGNETTE_STRENGTH * dot(fromCenter, fromCenter) * 2.0;
    color *= vignette;

    gl_FragColor = vec4(clamp(color, 0.0, 1.0), 1.0);
}
