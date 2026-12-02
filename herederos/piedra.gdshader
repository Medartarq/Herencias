shader_type spatial;
render_mode specular_disabled;

uniform vec4 tono : source_color = vec4(0.65, 0.58, 0.49, 1.0);
varying vec3 superficie;

float grano(vec3 p) {
	return fract(sin(dot(p, vec3(17.1, 63.7, 39.5))) * 31919.1);
}

void vertex() {
	superficie = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 p = superficie;
	float veta = sin(p.x * 8.0 + p.z * 6.0 + sin(p.z * 11.0) * 1.4) * 0.035;
	float moteado = (grano(floor(p * 42.0)) - 0.5) * 0.07;
	ALBEDO = tono.rgb * (0.96 + veta + moteado);
	ROUGHNESS = 0.96;
}
