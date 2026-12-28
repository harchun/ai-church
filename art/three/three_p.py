# three.js r128（MIT）加上減少繪圖指令的修改，輸出 church/a/three.js
import re,subprocess
s=open('node_modules/three/build/three.js',encoding='utf8').read()
def r(a,b,n=1):
    global s
    c=s.count(a)
    assert c>=1 and (n==0 or c==n),(c,a[:80])
    s=s.replace(a,b)
# 1 實例化的物件：頂點設定有存起來，不必每次重設
r("""			if (object.isInstancedMesh === true) {
				updateBuffers = true;
			}

			if (index !== null) {""","""			if (object.isInstancedMesh === true) {
				if (!vaoAvailable) updateBuffers = true;else if (currentState.im !== object.instanceMatrix || currentState.ic !== object.instanceColor) {
					currentState.im = object.instanceMatrix;
					currentState.ic = object.instanceColor;
					updateBuffers = true;
				}
			}

			if (index !== null) {""")
# 2 已經綁好的貼圖不再切換貼圖槽
r("""		function bindTexture(webglType, webglTexture) {
			if (currentTextureSlot === null) {""","""		function isBound(webglSlot, webglType, webglTexture) {
			const b = currentBoundTextures[webglSlot];
			return b !== undefined && b.type === webglType && b.texture === webglTexture;
		}

		function bindTexture(webglType, webglTexture) {
			if (currentTextureSlot === null) {""")
r("""			activeTexture: activeTexture,
			bindTexture: bindTexture,""","""			activeTexture: activeTexture,
			isBound: isBound,
			bindTexture: bindTexture,""")
for t,q in (('TEXTURE_2D','__webglTexture'),('TEXTURE_CUBE_MAP','__webglTexture')):
    a="""			state.activeTexture(_gl.TEXTURE0 + slot);
			state.bindTexture(_gl.%s, textureProperties.%s);
		}"""%(t,q)
    print(t,s.count(a))
    s=s.replace(a,"""			if (state.isBound(_gl.TEXTURE0 + slot, _gl.%s, textureProperties.%s)) return;
			state.activeTexture(_gl.TEXTURE0 + slot);
			state.bindTexture(_gl.%s, textureProperties.%s);
		}"""%(t,q,t,q))
# 3 上傳設定值沒變就不再送；骨架貼圖只換內容
s=s.replace("_gl.pixelStorei(","psI(")
r("""		function setTexture2D(texture, slot) {
			const textureProperties = properties.get(texture);""","""		function setTexture2D(texture, slot) {
			const textureProperties = properties.get(texture);

			if (texture.isDataTexture === true && texture.bones === true && textureProperties.__ok === true) {
				if (textureProperties.__version !== texture.version) {
					state.activeTexture(_gl.TEXTURE0 + slot);
					state.bindTexture(_gl.TEXTURE_2D, textureProperties.__webglTexture);
					psI(_gl.UNPACK_FLIP_Y_WEBGL, false);
					psI(_gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
					psI(_gl.UNPACK_ALIGNMENT, 4);

					_gl.texSubImage2D(_gl.TEXTURE_2D, 0, 0, 0, texture.image.width, texture.image.height, _gl.RGBA, _gl.FLOAT, texture.image.data);

					textureProperties.__version = texture.version;
					return;
				}
			}
""")
r("							const boneTexture = new DataTexture(boneMatrices, size, size, RGBAFormat, FloatType);","							const boneTexture = new DataTexture(boneMatrices, size, size, RGBAFormat, FloatType);\n							boneTexture.bones = true;")
r("""					uploadTexture(textureProperties, texture, slot);
					return;
				}
			}
""","""					uploadTexture(textureProperties, texture, slot);
					if (texture.bones === true) textureProperties.__ok = true;
					return;
				}
			}
""")
# pixelStorei 快取：每個 WebGLRenderer 只有一個 context
r("	function WebGLTextures(_gl, extensions, state, properties, capabilities, utils, info) {","	const psM = new Map();\n	let psG = null;\n\n	function psI(k, v) {\n		if (typeof v === 'boolean') v = v ? 1 : 0;\n		if (psM.get(k) === v) return;\n		psM.set(k, v);\n		psG.pixelStorei(k, v);\n	}\n\n	function WebGLTextures(_gl, extensions, state, properties, capabilities, utils, info) {\n		psG = _gl;")
# 4 貼圖陣列的槽位沒變就不送
r("""		const units = allocTexUnits(textures, n);
		gl.uniform1iv(this.addr, units);
""","""		const units = allocTexUnits(textures, n);
		const cache = this.cache;

		if (cache !== undefined) {
			if (!arraysEqual(cache, units)) {
				gl.uniform1iv(this.addr, units);
				copyArray(cache, units);
			}
		} else gl.uniform1iv(this.addr, units);
""",2)
# 5 依著色器分組再畫（原版這裡讀錯欄位，等於沒分組），近的先畫
r("program: materialProperties.program || defaultProgram,","program: materialProperties.currentProgram || defaultProgram,")
r("renderItem.program = materialProperties.program || defaultProgram;","renderItem.program = materialProperties.currentProgram || defaultProgram;")
r('''		} else if (a.program !== b.program) {
			return a.program.id - b.program.id;''','''		} else if (a.program !== b.program) {
			return a.program.sr - b.program.sr || a.program.id - b.program.id;
		} else if (a.object.isInstancedMesh !== b.object.isInstancedMesh) {
			return a.object.isInstancedMesh === true ? 1 : -1;''')
r('''			if (opaque.length > 1) opaque.sort(customOpaqueSort || painterSortStable);''','''			if (opaque.length > 1) {
				sortFrame++;

				for (let i = 0; i < opaque.length; i++) {
					const p = opaque[i].program, z = opaque[i].z;

					if (p.sf !== sortFrame) {
						p.sf = sortFrame;
						p.sr = z;
					} else if (z < p.sr) p.sr = z;
				}

				for (let i = 0; i < opaque.length; i++) {
					const p = opaque[i].program;

					if (p.sf === sortFrame) {
						p.sf = -1;
						p.sr = Math.round(Math.log2(Math.max(2, p.sr + 2)) * 1.5);
					}
				}

				opaque.sort(customOpaqueSort || painterSortStable);
			}''')
r("	function WebGLRenderList(properties) {","	let sortFrame = 0;\n\n	function WebGLRenderList(properties) {")
r('''					if (!object.frustumCulled || _frustum.intersectsObject(object)) {
						if (sortObjects) {
							_vector3.setFromMatrixPosition(object.matrixWorld).applyMatrix4(_projScreenMatrix);
						}

						const geometry = objects.update(object);
						const material = object.material;
''','''					if (!object.frustumCulled || _frustum.intersectsObject(object)) {
						const geometry = objects.update(object);
						const material = object.material;

						if (sortObjects) {
							if (material.transparent !== true && geometry.boundingSphere !== null) {
								if (object.frustumCulled) {
									_sph.copy(geometry.boundingSphere).applyMatrix4(object.matrixWorld);

									const e = camera.matrixWorld.elements, c = _sph.center, dx = c.x - e[12], dy = c.y - e[13], dz = c.z - e[14];
									_vector3.z = Math.max(0, Math.sqrt(dx * dx + dy * dy + dz * dz) - _sph.radius);
								} else _vector3.z = 0;
							} else _vector3.setFromMatrixPosition(object.matrixWorld).applyMatrix4(_projScreenMatrix);
						}
''')
r("		function projectObject(object, camera, groupOrder, sortObjects) {","		const _sph = new Sphere();\n\n		function projectObject(object, camera, groupOrder, sortObjects) {")
# 6 同一材質輪流用在一般物件與實例化物件：兩份設定直接對調，不重新查找
r("""				} else if (object.isInstancedMesh && materialProperties.instancing === false) {
					needsProgramChange = true;
				} else if (!object.isInstancedMesh && materialProperties.instancing === true) {
					needsProgramChange = true;
				} else if""","""				} else if (materialProperties.instancing !== undefined && (object.isInstancedMesh === true) !== (materialProperties.instancing === true)) {
					const tw = materialProperties.twin, cur = {
						p: materialProperties.currentProgram, u: materialProperties.uniformsList, i: materialProperties.instancing, l: materialProperties.lightsStateVersion,
						e: materialProperties.envMap, f: materialProperties.fog, o: materialProperties.outputEncoding, v: materialProperties.vertexAlphas, m: material.version, q: materialProperties.uniforms
					};

					if (tw !== undefined && tw.i === (object.isInstancedMesh === true) && tw.m === material.version && tw.l === lights.state.version && tw.e === envMap && (!material.fog || tw.f === fog) && tw.o === encoding && tw.v === vertexAlphas && tw.q === materialProperties.uniforms) {
						materialProperties.currentProgram = tw.p;
						materialProperties.uniformsList = tw.u;
						materialProperties.instancing = tw.i;
					} else needsProgramChange = true;

					materialProperties.twin = cur;
				} else if""")
open('three_dev.js','w',encoding='utf8').write(s)
hd=s[:s.index('*/')+2]
subprocess.run(['node_modules/.bin/esbuild','three_dev.js','--minify','--target=es2020','--legal-comments=none','--outfile=/tmp/three.min.js','--log-level=error'],check=True)
m=open('/tmp/three.min.js',encoding='utf8').read()
open('../church/a/three.js','w',encoding='utf8').write('/* three.js r128, MIT License, Copyright 2010-2021 Three.js Authors. Modified: fewer redundant GL calls. */\n'+m)
print(len(m),hd[:80])
