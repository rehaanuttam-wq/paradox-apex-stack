#version 120

// Infinity Mega World Cinematic — final pass vertex shader.
// Passes the fullscreen quad through unchanged.

varying vec2 texcoord;

void main() {
    gl_Position = ftransform();
    texcoord = (gl_TextureMatrix[0] * gl_MultiTexCoord0).xy;
}
