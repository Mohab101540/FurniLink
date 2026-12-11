import json,os,sys,urllib.request,concurrent.futures as cf
B='D:/Projects/FurniLink/assets-src/ph'
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'asset-client'}),timeout=60).read()
def save(u,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True); d=get(u); open(p,'wb').write(d)
jobs=[]
P=['modern_arm_chair_01','mid_century_lounge_chair','modern_coffee_table_01','modern_wooden_cabinet','side_table_01','wooden_display_shelves_01']
R=['potted_plant_01','potted_plant_02','potted_plant_04','pachira_aquatica_01','ceramic_vase_01','ceramic_vase_02','ceramic_vase_03','ceramic_vase_04','modern_ceiling_lamp_01','hanging_picture_frame_01','hanging_picture_frame_02','hanging_picture_frame_03','decorative_book_set_01','book_encyclopedia_set_01','wooden_bowl_01','throw_pillows_01','desk_lamp_arm_01','dining_chair_02']
for m,res in [(p,'2k') for p in P]+[(p,'1k') for p in R]:
    try: g=json.loads(get(f'https://api.polyhaven.com/files/{m}'))['gltf'][res]['gltf']
    except Exception as e: print('miss',m,e); continue
    jobs.append((g['url'],f'{B}/models/{m}/{m}.gltf'))
    for k,v in g['include'].items(): jobs.append((v['url'],f'{B}/models/{m}/{k}'))
T=['oak_veneer_01','white_oak_veneer','walnut_veneer','wool_boucle','rough_linen','herringbone_parquet','laminate_floor_02','plank_flooring_04','beige_wall_001','painted_plaster_wall','clay_plaster','white_plaster_02','concrete_wall_008']
for t in T:
    try: f=json.loads(get(f'https://api.polyhaven.com/files/{t}'))
    except Exception as e: print('miss',t,e); continue
    for k,n in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')):
        kk=[x for x in f if x.lower()==k.lower()]
        if kk: jobs.append((f[kk[0]]['2k']['jpg']['url'],f'{B}/tex/{t}/{n}.jpg'))
        else: print('no',t,k,list(f))
h=json.loads(get('https://api.polyhaven.com/files/suburban_garden'))['hdri']['2k']['hdr']['url']; jobs.append((h,f'{B}/garden.hdr'))
h=json.loads(get('https://api.polyhaven.com/files/studio_small_09'))['hdri']['1k']['hdr']['url']; jobs.append((h,f'{B}/studio.hdr'))
with cf.ThreadPoolExecutor(8) as ex:
    for f in [ex.submit(save,*j) for j in jobs]:
        try: f.result()
        except Exception as e: print('ERR',e)
print(len(jobs),'files')