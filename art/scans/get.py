import subprocess,os,hashlib,sys
W={'textures-ground-and-terrain-3':['leafy_grass'],'textures-ground-and-terrain':['dirt_floor'],'textures-ground-and-terrain-5':['sand_01'],
'textures-stone-2':['marble_01','large_grey_tiles'],'textures-stone-3':['rock_face_03','rock_boulder_dry'],'textures-stone-4':['roof_slates_03','stone_tile_wall'],'textures-wood-3':['weathered_brown_planks'],'textures-wood-4':['wood_table_001'],'textures-wood':['bark_brown_02'],
'models-decor-and-art':['gothic_statue'],'models-lighting':['Chandelier_03','brass_candleholders'],'models-architecture':['large_castle_door','stone_fire_pit'],
'models-nature':['fern_02','dandelion_01'],'models-nature-2':['flower_gazania','island_tree_01','island_tree_02','grass_medium_01'],'models-nature-3':['periwinkle_plant','namaqualand_boulder_03'],'models-nature-5':['tree_small_02','rock_07','rock_moss_set_01']}
if not os.path.isdir('p_textures-wood'): os.symlink('r_wood','p_textures-wood')
ok=bad=0
for r,ns in W.items():
    man=subprocess.run(['git','-C','p_'+r,'show','HEAD:MANIFEST.tsv'],capture_output=True,text=True).stdout.splitlines()[1:]
    todo=[]
    for l in man:
        p,b,sha,md,src=l.split('\t')[:5]; n=p.split('/')[0]
        if n in ns and '/1k/' in p and (not r.startswith('textures') or any(k in p for k in('_diff_','_nor_gl_','_rough_'))): todo.append((p,sha,src))
    # one batched fetch per repo
    subprocess.run(['git','-C','p_'+r,'checkout','HEAD','--']+[t[0] for t in todo],check=True,capture_output=True)
    for p,sha,src in todo:
        h=hashlib.sha256(open(f'p_{r}/{p}','rb').read()).hexdigest()
        if h==sha and src.startswith('https://dl.polyhaven.org/'): ok+=1
        else: bad+=1;print('BAD',p,src)
print(ok,'verified',bad,'bad')
