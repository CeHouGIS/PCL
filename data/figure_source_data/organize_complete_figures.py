from pathlib import Path
import csv,json,math,zipfile,subprocess,os,collections,bisect,shutil,hashlib
from xml.sax.saxutils import escape
INPUT=Path(__file__).resolve().parent
B=Path(os.environ.get('PCL_ROOT',str(INPUT.parent.parent if (INPUT/'source_tables').exists() else INPUT.parent)))
O=Path(os.environ.get('PCL_OUTPUT',str(B/'exports/Previous_figures_complete')));O.mkdir(parents=True,exist_ok=True)
R=INPUT/'source_tables' if (INPUT/'source_tables').exists() else B/'data/results'
CODE=INPUT/'plotting_code' if (INPUT/'plotting_code').exists() else B/'code'
checks=[];index=[]
def read(path):
 with open(R/path,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def table(rows):return [list(rows[0])]+[list(r.values()) for r in rows] if rows else [['status'],['No available rows']]
def col(j):
 s=''
 while j:j,a=divmod(j-1,26);s=chr(65+a)+s
 return s
def workbook(path,sheets):
 ns='http://schemas.openxmlformats.org/spreadsheetml/2006/main';rel='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'+''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(1,len(sheets)+1))+'</Types>')
  z.writestr('_rels/.rels',f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="{rel}/officeDocument" Target="xl/workbook.xml"/></Relationships>')
  z.writestr('xl/workbook.xml',f'<workbook xmlns="{ns}" xmlns:r="{rel}"><sheets>'+''.join(f'<sheet name="{escape(n)}" sheetId="{i}" r:id="rId{i}"/>' for i,n in enumerate(sheets,1))+'</sheets></workbook>')
  z.writestr('xl/_rels/workbook.xml.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(f'<Relationship Id="rId{i}" Type="{rel}/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1,len(sheets)+1))+'</Relationships>')
  for i,(name,rows) in enumerate(sheets.items(),1):
   with z.open(f'xl/worksheets/sheet{i}.xml','w') as f:
    f.write(f'<worksheet xmlns="{ns}"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><sheetData>'.encode())
    for rn,row in enumerate(rows,1):
     cells=[]
     for cn,v in enumerate(row,1):
      v=str(v);coord=f'{col(cn)}{rn}';num=False
      if not v:continue
      if rn>1:
       try:num=math.isfinite(float(v))
       except ValueError:pass
      cells.append(f'<c r="{coord}"><v>{v}</v></c>' if num else f'<c r="{coord}" t="inlineStr"><is><t xml:space="preserve">{escape(v)}</t></is></c>')
     f.write((f'<row r="{rn}">'+''.join(cells)+'</row>').encode())
    f.write(f'</sheetData><autoFilter ref="A1:{col(len(rows[0]))}{len(rows)}"/></worksheet>'.encode())
 # Verify XML cell values and row count, not just ZIP integrity.
 import xml.etree.ElementTree as E
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  for i,(name,rows) in enumerate(sheets.items(),1):
   n=0
   with z.open(f'xl/worksheets/sheet{i}.xml') as f:
    for _,r in E.iterparse(f,events=['end']):
     if r.tag!=f'{{{ns}}}row':continue
     actual={c.attrib['r']:''.join(c.itertext()) for c in r}
     expected={f'{col(j)}{n+1}':str(v) for j,v in enumerate(rows[n],1) if str(v)}
     assert actual==expected,(path,name,n);n+=1;r.clear()
   assert n==len(rows)
 checks.append({'file':path.name,'sheets':{n:len(r)-1 for n,r in sheets.items()},'readback':'pass'})
def export(stem,title,sheets,note,script,status='绘图明细完整'):
 folder=O/stem;folder.mkdir(exist_ok=True)
 about=[['项目','说明'],['原图',stem],['内容',title],['状态',status],['来源脚本',script],['说明',note],['数据来源','GitHub 已恢复结果表；非 Fig1.xlsx 数据；未重新拟合模型；K1000文化置换检验按原函数重算。']]
 sheets={'说明':about,**sheets}
 workbook(folder/(stem+'.xlsx'),sheets)
 for name,rows in sheets.items():
  with open(folder/(name+'.csv'),'w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
 index.append({'figure':stem,'title':title,'status':status,'workbook':stem+'/'+stem+'.xlsx','note':note})
ci=read('cultural_validation/city_pair_ci.csv');mapping=read('cultural_validation/city_country_mapping.csv');mp={r['city']:r for r in mapping}
assert len(ci)==25155 and len(mp)==130
lookup={(r['k'],tuple(sorted((r['city_1'],r['city_2'])))):r for r in ci};assert len(lookup)==len(ci)
analysis=read('cultural_validation/analysis_dataset_all_pairs.csv')
cult={k:[r for r in analysis if r['k']==k and r['same_country']=='0' and all(r[c] not in ('','nan') for c in ('ci_symmetric','cultdist','dist'))] for k in ('200','500','1000')}
validation=json.loads((R/'cultural_validation/validation_results.json').read_text())
def flatten(x,prefix=''):
 out=[]
 if isinstance(x,dict):
  for k,v in x.items():out+=flatten(v,prefix+'.'+k if prefix else k)
 else:out.append([prefix,json.dumps(x,ensure_ascii=False)])
 return out
export('ci_vs_cultural_distance_nature','文化距离与 CI（三个 K）',{**{p:table(cult[k]) for p,k in zip('abc',cult)},'原统计结果':[['key','value']]+flatten(validation)},'a=K200，b=K500，c=K1000。严格沿用跨国城市对与缺失值筛选；cultdist 为横轴，ci_symmetric 为纵轴。含范围外样本，绘图时沿用脚本坐标范围。','code/cultural_validation/plot_nature_style.py')
export('ci_vs_cultural_distance_nature_k1000','文化距离与 CI（K1000）',{'a':table(cult['1000'])},'与三 K 图的 c 表使用同一批绘图样本。双侧 Spearman 国家标签置换 P 值已按原函数重算，见顶层文化检验结果.csv。','code/k1000_validation_figures/plot_k1000_validation.py')
pairs=read('morphology_concordance_validation/moco_morphology_similarity_pairs.csv');morph={}
for k in cult:
 morph[k]=[{**r,'k':k,'ci_symmetric':lookup[(k,tuple(sorted((r['city_1'],r['city_2']))))]['ci_symmetric']} for r in pairs]
 assert len(morph[k])==8385
mstats=read('morphology_concordance_validation/morphology_concordance_results.csv')
export('morphology_similarity_vs_ci','形态相似性与 CI（三个 K）',{**{p:table(morph[k]) for p,k in zip('abc',cult)},'分组统计':table(read('morphology_concordance_validation/morphology_similarity_quintiles.csv')),'检验结果':table(mstats)},'a=K200，b=K500，c=K1000；primary_similarity_quintile 为原始五分位组，ci_symmetric 为纵轴。保留全部 MoCo 相似度字段，未重新分组。箱须为5/95百分位规则。','code/morphology_concordance_validation/plot_morphology_concordance.py')
geo=[];breaks=[1000,2500,5000,7500,10000,15000];labels=['<1000','1000–2500','2500–5000','5000–7500','7500–10000','10000–15000','>=15000']
for r in ci:
 if r['k']!='1000':continue
 a,b=mp[r['city_1']],mp[r['city_2']];la,lb=map(math.radians,(float(a['latitude']),float(b['latitude'])));dl=math.radians(float(a['longitude'])-float(b['longitude']))
 h=math.sin((la-lb)/2)**2+math.cos(la)*math.cos(lb)*math.sin(dl/2)**2;d=2*6371.0088*math.asin(math.sqrt(min(1,max(0,h))));g=bisect.bisect_right(breaks,d)
 geo.append({**r,'distance_km':repr(d),'distance_group':g+1,'distance_label_km':labels[g],'same_country':int(a['iso3']==b['iso3'])})
# Cross-check reconstructed distances against independent saved morphology pair table.
md={tuple(sorted((r['city_1'],r['city_2']))):float(r['distance_km']) for r in pairs}
err=max(abs(float(r['distance_km'])-md[tuple(sorted((r['city_1'],r['city_2'])))]) for r in geo);assert err<1e-7
checks.append({'geographic_distance_max_abs_difference_km':err})
def quant(v,q):
 i=(len(v)-1)*q;l=int(i);return v[l]+(v[min(l+1,len(v)-1)]-v[l])*(i-l)
def boxes(rows,group):
 groups=collections.defaultdict(list)
 for r in rows:groups[r[group]].append(float(r['ci_symmetric']))
 result=[]
 for g,v in sorted(groups.items()):
  v.sort();lo=quant(v,.05);hi=quant(v,.95);q1=quant(v,.25);q3=quant(v,.75)
  lw=min(x for x in v if x>=lo);uw=max(x for x in v if x<=hi)
  result.append({'group':g,'n':len(v),'median':quant(v,.5),'q1':q1,'q3':q3,'p05':lo,'p95':hi,'lower_whisker':min(lw,q1),'upper_whisker':max(uw,q3)})
 return result
export('ci_vs_geographic_distance_nature','地理距离分组与 CI（K1000）',{'a':table(geo),'a_箱线统计':table(boxes(geo,'distance_group')),'检验结果':table(read('geographic_baseline_validation/geographic_baseline_results.csv'))},'按原脚本从城市经纬度以半径6371.0088km计算大圆距离，分为7组；不是文化分析中的 CEPII 国家距离。箱须取5/95百分位以内最外侧观测值。','code/geographic_baseline_validation/plot_geographic_baseline.py')
activation=read('global_ci_activation/city_ci_activation_summary.csv');acc=collections.defaultdict(list)
for r in ci:
 for city in (r['city_1'],r['city_2']):acc[(r['k'],city)].append(float(r['ci_symmetric']))
byk=[{'k':k,'city':c,'n_partners':len(v),'mean_ci':sum(v)/len(v)} for (k,c),v in sorted(acc.items())];assert all(r['n_partners']==129 for r in byk)
for r in activation:
 val=sum(sum(acc[(k,r['city'])])/129 for k in cult)/3;assert abs(val-float(r['mean_ci_activation']))<1e-12
export('global_ci_activation_map','全球城市 CI 地图',{'a':table(activation),'各K城市均值':table(byk)},'a 为原图的130个城市点及经纬度，mean_ci_activation 为跨三个 K 的平均对称 CI；已从城市对数据复核。底图边界文件未包含。','code/global_ci_activation/plot_global_ci_activation.py')
fe=[r for r in read('dyadic_dependence_validation/shared_city_fixed_effects_results.csv') if r['k']=='1000' and r['model'] in ('source_city','target_city','source_and_target_city')]
control=[r for r in read('dyadic_dependence_validation/city_label_permutation_regression_results.csv') if r['k']=='1000' and r['predictor']=='historical_connection']
diag=read('dyadic_dependence_validation/dependence_diagnostics_results.csv')
# Recover historical pair labels using the exact original matching rules.
import pandas as pd, importlib.util
from openpyxl import load_workbook

def module_at(name,path):
 spec=importlib.util.spec_from_file_location(name,str(path));module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
hist=INPUT/'input_workbooks/historical_city_connection_layers_138x138.xlsx'
if not hist.exists():hist=B/'data/raw/historical_city_connection_layers_138x138.xlsx'
matcher=module_at('historical_match',CODE/'direct_tie_layer_validation/calculate_direct_tie_correlation.py')
cl=pd.read_excel(hist,sheet_name='City List');normalized={matcher.normalize(c):c for c in mp}
hmap={r.city:matcher.ALIASES.get(r.city,normalized.get(matcher.normalize(r.city))) for r in cl.itertuples()};hmap={a:b for a,b in hmap.items() if b}
assert len(hmap)==130 and len(set(hmap.values()))==130
rev={b:a for a,b in hmap.items()};countries={hmap[r.city]:r.country for r in cl.itertuples() if r.city in hmap}
historical={k:[] for k in cult}
dm=pd.read_excel(hist,sheet_name='Direct Tie Matrix',index_col=0);sm=pd.read_excel(hist,sheet_name='Shared Regime Matrix',index_col=0)
for r in ci:
 a,b=rev[r['city_1']],rev[r['city_2']]
 assert int(dm.loc[a,b])==int(dm.loc[b,a]) and int(sm.loc[a,b])==int(sm.loc[b,a])
 historical[r['k']].append({**r,'historical_city_1':a,'historical_city_2':b,'country_1':countries[r['city_1']],'country_2':countries[r['city_2']],'same_country':int(countries[r['city_1']]==countries[r['city_2']]),'direct_tie':int(dm.loc[a,b]),'shared_regime':int(sm.loc[a,b])})
direct=read('direct_tie_layer_validation/direct_tie_correlation_results.csv');regime=read('shared_regime_validation/shared_regime_correlation_results.csv')
for field,stats in [('direct_tie',direct),('shared_regime',regime)]:
 for r in stats:
  records=historical[r['k']];pos=[float(t['ci_symmetric']) for t in records if t[field]];neg=[float(t['ci_symmetric']) for t in records if not t[field]]
  assert len(pos)==int(r['n_'+field+'_pairs']);assert abs(sum(pos)/len(pos)-float(r['mean_ci_'+field]))<1e-12;assert abs(sum(neg)/len(neg)-float(r['mean_ci_no_'+field]))<1e-12
  checks.append({'k':r['k'],'group':field,'n_positive':len(pos),'means_match_original':True})
for stem,title,stats,field,script in [('direct_tie_vs_ci','直接历史联系与 CI',direct,'direct_tie','direct_tie_layer_validation/plot_direct_tie.py'),('shared_regime_vs_ci','共同历史政权与 CI',regime,'shared_regime','shared_regime_validation/plot_shared_regime.py')]:
 export(stem,title,{**{p:table(historical[k]) for p,k in zip('abc',cult)},**{p+'_箱线统计':table(boxes(historical[k],field)) for p,k in zip('abc',cult)},'检验结果':table(stats)},'a=K200，b=K500，c=K1000；'+field+'为原图0/1分组，ci_symmetric为纵轴。城市对样本数和两组均值与原保存结果核对通过。','code/'+script)
# Fix the diagnostic country grouping from the historical workbook, not ISO codes.
hlookup={tuple(sorted((r['city_1'],r['city_2']))):r for r in historical['1000']}
dyad=[]
for r in geo:
 h=hlookup[tuple(sorted((r['city_1'],r['city_2'])))];dyad.append({**r,'same_country_iso':r['same_country'],'same_country':h['same_country'],'country_1':h['country_1'],'country_2':h['country_2'],'direct_tie':h['direct_tie'],'shared_regime':h['shared_regime']})
row=next(r for r in diag if r['k']=='1000');assert sum(r['same_country'] for r in dyad)==int(row['n_same_country_pairs'])==182
for key,flag in [('mean_ci_same_country',1),('mean_ci_cross_country',0)]:
 v=[float(r['ci_symmetric']) for r in dyad if r['same_country']==flag];assert abs(sum(v)/len(v)-float(row[key]))<1e-12
index[:]=[r for r in index if r['figure']!='dyadic_dependence_diagnostics_k1000']
folder=O/'dyadic_dependence_diagnostics_k1000'
for f in folder.glob('*.csv'):f.unlink()
checks[:]=[r for r in checks if r.get('file')!='dyadic_dependence_diagnostics_k1000.xlsx' and 'same_country_mapping_pairs' not in r]
export('dyadic_dependence_diagnostics_k1000','城市对依赖性诊断',{'a':table(dyad),'a_箱线统计':table(boxes(dyad,'distance_group')),'b':table(dyad),'b_箱线统计':table(boxes(dyad,'same_country')),'c':table(fe),'d':table(control),'诊断统计':table(diag)},'a地理距离；b同国/跨国（历史工作簿国家名，182同国对）；c城市固定效应R²；d控制变量后的历史联系系数。a/b为观测明细，c/d为绘图柱高及已保存检验结果。same_country_iso仅作为差异审计辅助列。','code/dyadic_dependence_validation/plot_dyadic_dependence_validation.py')
# Reconstruct five interaction layers on a copy, preserving the original download.
inputs=O/'input_workbooks';inputs.mkdir(exist_ok=True);shutil.copy2(hist,inputs/hist.name)
builder=module_at('five_type_builder',CODE/'five_type_interaction_validation/build_five_type_layers.py');builder.WORKBOOK=inputs/'historical_five_type_derived.xlsx';shutil.copy2(hist,builder.WORKBOOK);builder.main()
pt=pd.read_excel(builder.WORKBOOK,sheet_name='Interaction Pairs').fillna('');five=[]
for r in pt.to_dict('records'):
 a,b=hmap.get(r['city_a']),hmap.get(r['city_b'])
 if a is None or b is None:continue
 five.append({**r,'city_1':a,'city_2':b,'k':'1000','ci_symmetric':lookup[('1000',tuple(sorted((a,b))))]['ci_symmetric']})
fstats=read('five_type_interaction_validation/five_type_ci_summary.csv')
for r in fstats:
 v=sorted(float(x['ci_symmetric']) for x in five if x['category_code']==r['category_code']);assert len(v)==int(r['n_city_pairs'])
 for key,value in [('mean_ci',sum(v)/len(v)),('median_ci',quant(v,.5)),('q25_ci',quant(v,.25)),('q75_ci',quant(v,.75))]:assert abs(value-float(r[key]))<1e-12,(r['category_code'],key)
 checks.append({'category':r['category_code'],'n':len(v),'mean_median_quartiles_match':True})
export('five_interaction_types_vs_ci','五类历史互动与 CI',{'a':table(five),'a_箱线统计':table(boxes(five,'category_code')),'原分组统计':table(fstats)},'K1000；按照原build_five_type_layers.py从源证据重建；一对城市可出现在多个类别。保留证据、城市对和CI；五组样本数、均值、中位数、四分位数全部与旧结果匹配。','code/five_type_interaction_validation/plot_five_type_ci.py')
export('combined_validation_k1000','两分图组合（K1000）',{'a':table(historical['1000']),'a_箱线统计':table(boxes(historical['1000'],'direct_tie')),'b':table(morph['1000']),'b_箱线统计':table(boxes(morph['1000'],'primary_similarity_quintile')),'a_检验结果':table([r for r in direct if r['k']=='1000']),'b_检验结果':table([r for r in mstats if r['k']=='1000'])},'a=直接历史联系（direct_tie分组），b=形态相似性（primary_similarity_quintile分组）。','code/k1000_validation_figures/plot_k1000_validation.py')
export('combined_cultural_direct_morphology_k1000','三分图组合（K1000）',{'a':table(cult['1000']),'b':table(historical['1000']),'b_箱线统计':table(boxes(historical['1000'],'direct_tie')),'c':table(morph['1000']),'c_箱线统计':table(boxes(morph['1000'],'primary_similarity_quintile'))},'a=文化距离，b=直接历史联系，c=形态相似性。全部面板明细完整；双侧文化置换检验见文化检验结果.csv。','code/k1000_validation_figures/plot_k1000_validation.py')
# The script also defines a four-panel figure, so supply its source data separately.
export('combined_external_validation_k1000','四分图组合（脚本定义，原成图未跟踪）',{'a':table(cult['1000']),'b':table(historical['1000']),'c':table(historical['1000']),'d':table(morph['1000'])},'a文化距离，b直接历史联系，c共同历史政权，d形态相似性。此四分图由现有脚本定义，当前Git未跟踪对应原图；不冒充已找回成图。','code/k1000_validation_figures/plot_k1000_validation.py')
# Recompute the exact two-sided country-label Spearman annotation used by K1000.
import ast,numpy as np
from scipy import stats
source=ast.parse((CODE/'k1000_validation_figures/plot_k1000_validation.py').read_text())
node=next(n for n in source.body if isinstance(n,ast.FunctionDef) and n.name=='cultural_spearman_permutation')
env={'np':np,'stats':stats};exec(compile(ast.Module(body=[node],type_ignores=[]),'original_permutation_function','exec'),env)
cf=pd.DataFrame(cult['1000']);cf['cultdist']=pd.to_numeric(cf['cultdist']);cf['ci_symmetric']=pd.to_numeric(cf['ci_symmetric'])
rho,pvalue=env['cultural_spearman_permutation'](cf)
with open(O/'文化检验结果.csv','w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([['k','n_pairs','spearman_rho','two_sided_country_label_permutation_p','attempted_permutations','seed'],[1000,len(cf),rho,pvalue,9999,20260803]])
checks.append({'cultural_k1000_spearman_rho':rho,'country_permutation_p_two_sided':pvalue})
# Preserve a unified pair audit table across all K values.
allhistorical=[r for k in cult for r in historical[k]]
with open(O/'historical_city_pair_data_all_K.csv','w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(table(allhistorical))
with open(O/'historical_city_mapping.csv','w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([['historical_city','ci_city','historical_country']]+[[a,b,countries[b]] for a,b in hmap.items()])

# Restore original PNG/PDF figures from git blobs and include them beside their data.
restored=0
for record in index:
 stem=record['figure']
 for suffix in ('.png','.pdf'):
  candidates=list((B/'images').glob('*/'+stem+suffix)) if (B/'images').exists() else []
  candidates.append(INPUT/stem/(stem+suffix))
  for p in candidates:
   if p.is_file():shutil.copy2(p,O/stem/p.name);restored+=1;break
workbook(O/'00_图与数据索引.xlsx',{'图表索引':table(index)})
with open(O/'00_图与数据索引.csv','w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(table(index))
# Retain source tables and scripts with provenance, enabling trace-back independent of this workspace.
raw=O/'source_tables';raw.mkdir(exist_ok=True)
for p in R.glob('*/*'):
 if p.is_file() and p.suffix in ('.csv','.json'):
  dest=raw/p.parent.name/p.name;dest.parent.mkdir(exist_ok=True);shutil.copy2(p,dest)
shutil.copytree(CODE,O/'plotting_code',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
shutil.copy2(__file__,O/Path(__file__).name)
(O/'检查结果.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
(O/'说明.txt').write_text('历史绘图源数据完整包\n\nFig1.xlsx仅作为格式参照，本包没有使用Fig1的数据。包含11张已保存旧图及脚本定义的额外四分图，全部面板绘图数据已补齐。每张图一个Excel，a/b/c/d对应原面板，并附CSV、统计表。PNG/PDF为Git恢复的原图副本，不是本次重绘。\n\n历史工作簿原件保存在input_workbooks；五类互动在副本上按原规则生成。直接联系1848对，共同政权1880对；五类互动样本数1814、13、23、1809、43；诊断同国182对。样本数及组均值/四分位数均与原结果核对。历史工作簿国家分类与ISO分类不同，诊断图严格使用原工作簿。\n\n箱线图沿用5/95百分位箱须。source_tables保留原结果表，plotting_code保留绘图代码。c/d回归柱图提供原柱高与检验结果，不代表本次重新拟合底层模型。K1000文化双侧国家标签置换检验已按原函数、seed=20260803、9999次重算，见文化检验结果.csv；不同版本图的检验定义请勿混用。\n\n重跑：安装openpyxl numpy pandas scipy，设置PCL_ROOT为原PCL项目路径，PCL_OUTPUT为新输出目录，运行organize_complete_figures.py。在发布包内优先读取自带source_tables和plotting_code。\n',encoding='utf-8')
manifest=[]
for p in sorted(O.rglob('*')):
 if p.is_file():manifest.append({'file':str(p.relative_to(O)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(O/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
with zipfile.ZipFile(O.with_suffix('.zip'),'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(O.rglob('*')):
  if p.is_file():z.write(p,str(p.relative_to(O.parent)))
print(json.dumps({'figures':len(index),'restored_images':restored,'zip_mb':O.with_suffix('.zip').stat().st_size/1024**2,'cultural_counts':{k:len(v) for k,v in cult.items()},'checks':len(checks)},ensure_ascii=False))
